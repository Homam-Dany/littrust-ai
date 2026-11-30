from collections import Counter
from statistics import median

from .lab_models import Observation
from .lab_nlp import FACTOR_RULES, SOURCES

YOUNG_BANDS = {"18-20", "21-25"}


def cohort_match(age_band: str, cohort: str) -> bool:
    match cohort:
        case "young":
            return age_band in YOUNG_BANDS
        case "unknown":
            return age_band == "unknown"
        case "other":
            return age_band not in YOUNG_BANDS | {"unknown"}
        case _:
            return True


def labels_for(row: Observation, layer: str) -> dict | None:
    if layer == "human":
        return row.annotation
    if layer == "lexical":
        if row.analysis and row.analysis["status"] == "heuristic_unvalidated":
            return row.analysis
        return None
    source = row.declared["reported_source"]
    return {
        "sources": [{"code": source}] if source else [],
        "factors": [],
        "expressed_trust": "undetermined",
    }


def distribution(rows: list[Observation], field: str) -> dict:
    counts = Counter(row.declared[field] for row in rows)
    measured = [row.declared[field] for row in rows if row.declared[field] is not None]
    return {
        "n": len(measured),
        "missing": counts[None],
        "median": median(measured) if measured else None,
        "counts": [counts[level] for level in range(1, 6)],
    }


def summarize(observations: list[Observation], layer: str, cohort: str) -> dict:
    rows = [row for row in observations if cohort_match(row.declared["age_band"], cohort)]
    source_counts: Counter = Counter()
    factor_counts: Counter = Counter()
    source_factors: Counter = Counter()
    expressed: Counter = Counter()
    selected = 0
    for row in rows:
        labels = labels_for(row, layer)
        if labels is None:
            continue
        selected += 1
        sources = {label["code"] for label in labels["sources"]} or {"unknown"}
        factors = {label["code"] for label in labels["factors"]}
        source_counts.update(sources)
        factor_counts.update(factors)
        expressed[labels["expressed_trust"]] += 1
        source_factors.update((source, factor) for source in sources for factor in factors)
    trajectories = Counter(
        (row.declared["reported_source"] or "unknown", *row.declared["consulted_sources"])
        for row in rows
        if row.declared.get("consulted_sources")
    )
    dates = [row.declared["observed_on"] for row in rows if row.declared["observed_on"]]
    return {
        "layer": layer,
        "cohort": cohort,
        "corpus_n": len(observations),
        "included_n": len(rows),
        "labeled_n": selected,
        "age_unknown_n": sum(row.declared["age_band"] == "unknown" for row in rows),
        "observed_from": min(dates, default=None),
        "observed_to": max(dates, default=None),
        "sources": dict(sorted(source_counts.items(), key=lambda item: (-item[1], item[0]))),
        "trajectories": [
            {"steps": steps, "count": count}
            for steps, count in sorted(trajectories.items(), key=lambda item: (-item[1], item[0]))
        ],
        "factors": {code: factor_counts[code] for code in FACTOR_RULES}
        if layer != "declared"
        else {},
        "expressed_trust": dict(expressed) if layer != "declared" else {},
        "source_factors": {
            source: {factor: source_factors[source, factor] for factor in FACTOR_RULES}
            for source in source_counts
        }
        if layer != "declared"
        else {},
        "declared_trust": distribution(rows, "declared_trust"),
        "declared_factors": {
            factor: distribution(rows, f"{factor}_rating") for factor in FACTOR_RULES
        },
    }


def agreement(rows: list[Observation]) -> dict:
    """Descriptive diagnostic on paired labels from this corpus."""
    pairs = [
        (row.annotation, row.analysis)
        for row in rows
        if row.annotation is not None
        and row.analysis
        and row.analysis["status"] == "heuristic_unvalidated"
    ]
    labels = []
    for field, codes in (("sources", SOURCES), ("factors", FACTOR_RULES)):
        for code in codes:
            truth_and_guess = [
                (
                    any(item["code"] == code for item in human[field]),
                    any(item["code"] == code for item in automatic[field]),
                )
                for human, automatic in pairs
            ]
            tp = sum(truth and guess for truth, guess in truth_and_guess)
            fp = sum(not truth and guess for truth, guess in truth_and_guess)
            fn = sum(truth and not guess for truth, guess in truth_and_guess)
            if tp + fp + fn:
                labels.append(
                    {
                        "family": field,
                        "code": code,
                        "tp": tp,
                        "fp": fp,
                        "fn": fn,
                        "f1": 2 * tp / (2 * tp + fp + fn),
                    }
                )
    return {"kind": "within_corpus_diagnostic", "paired_n": len(pairs), "labels": labels}
