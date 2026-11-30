"""Baseline lexicale française documentée, avec indices et abstention."""

import re

VERSION = "fr-lexical-1"

SOURCES = {
    "teacher": r"\b(?:professeur\w*|enseignant\w*|ma[iî]tresse)\b",
    "friend": r"\b(?:ami(?:e)?s?|cop(?:ain|ine)s?)\b",
    "family": r"\b(?:m[èe]re|p[èe]re|s[œo]ur|fr[èe]re|parents|famille)\b",
    "library": r"\b(?:biblioth[èe]que|biblioth[ée]caire|m[ée]diath[èe]que)\b",
    "bookshop": r"\b(?:librairie|libraire)\b",
    "influencer": r"\b(?:influenceu(?:r|se)s?|cr[ée]at(?:eur|rice)s?(?: de contenu)?)\b",
    "booktok": r"\bbook[\s-]?tok\b",
    "booktube": r"\bbook[\s-]?tube\b",
    "bookstagram": r"\bbookstagram\b",
    "critic": r"\b(?:critique litt[ée]raire|chronique litt[ée]raire)\b",
    "algorithm": r"\b(?:algorithme|recommandation automatique|sugg[ée]r[ée] par l.application)\b",
    "personal": r"\b(?:par hasard|par moi.m[êe]me|de moi.m[êe]me)\b",
    "social_other": r"\b(?:r[ée]seaux sociaux|tiktok|youtube|instagram)\b",
}
SOURCE_CONTEXT = re.compile(
    r"d[ée]couv|r[ée]v[ée]l|conseill|recommand|a parl[ée]|regard[ée]|"
    r"commenc[ée]|trouv[ée]|(?:fais|fait|accorde)\s+confiance|rep[ée]r",
    re.I,
)
NEGATED_SOURCE = re.compile(r"\bn(?:e\s+|')(?:(?![.!?;,]).){0,65}\b(?:pas|jamais|ni)\b", re.I)
CLAUSES = re.compile(r"[^.!?;\n]+")

FACTOR_RULES = {
    "expertise": {
        "negative": r"\b(?:ne\s+conna[iî]t\s+pas|aucune\s+expertise|manque\s+d'expertise|n'y\s+conna[iî]t\s+rien)\b",
        "positive": r"\b(?:conna[iî]t\s+(?:tr[èe]s\s+bien|parfaitement)[^.!?;,]{0,70}|poss[èe]de beaucoup d'exp[ée]rience|analyses[^.!?;,]{0,35}approfondies)\b",
        "uncertain": r"\b(?:expertise|exp[ée]rience litt[ée]raire|comp[ée]tence)\b",
    },
    "affinity": {
        "negative": r"\b(?:ne\s+partage\s+pas\s+mes\s+go[ûu]ts|nos\s+go[ûu]ts\s+sont\s+diff[ée]rents)\b",
        "positive": r"\b(?:partage(?:nt)?\s+(?:exactement\s+)?mes\s+go[ûu]ts(?:\s+litt[ée]raires)?|(?:m[êe]mes\s+go[ûu]ts|m[êe]mes\s+romans)\s+(?:litt[ée]raires|que\s+moi)?|correspond(?:ent)?\s+(?:toujours\s+)?[àa]\s+mes\s+pr[ée]f[ée]rences)\b",
        "uncertain": r"\b(?:affinit[ée] litt[ée]raire)\b",
    },
    "popularity": {
        "negative": r"\b(?:trop\s+populaires?|trop\s+m[ée]diatis[ée]s?)\b",
        "positive": r"\b(?:(?:d[ée]couvert|commenc[ée]|lu)[^.!?;]{0,65}parce\s+qu')[^.!?;]{0,35}\b(?:viral|virale|populaire)\b",
        "uncertain": r"\b(?:devenu(?:e)?\s+vira(?:l|le)|viral(?:e)?|populaires?|popularit[ée]|tout le monde parle|beaucoup de lecteurs recommandent)\b",
    },
    "authenticity": {
        "negative": r"\b(?:manque de sinc[ée]rit[ée]|avis malhonn[êe]te|avis peu sinc[èe]re)\b",
        "positive": r"\b(?:donne (?:toujours )?des avis sinc[èe]res|parle aussi des d[ée]fauts(?: des livres)?|ne recommande pas uniquement les ouvrages sponsoris[ée]s|avis semble honn[êe]te(?: et argument[ée])?|avis honn[êe]te)\b",
        "uncertain": r"\b(?:authenticit[ée]|sinc[ée]rit[ée])\b",
    },
}

TRUST_RULES = {
    "negative": r"\b(?:ne\s+(?:(?:lui|leur)\s+)?(?:fais|fait)\s+(?:vraiment\s+)?pas\s+confiance|(?:fais|fait)\s+pas\s+confiance|(?:me|se)\s+m[ée]fie|je\s+doute\s+de\s+son\s+avis)\b",
    "positive": r"\b(?:(?:fais|fait)\s+confiance|accorde\s+ma\s+confiance)\b",
}
BOOK_RULES = {
    "negative": r"\b(?:d[ée]test[ée]|n'ai pas aim[ée])\s+(?:le livre|ce livre|le roman|ce roman)\b",
    "positive": r"\b(?:ador[ée]|aim[ée])\s+(?:le livre|ce livre|le roman|ce roman)\b",
}


def evidence(text: str, start: int, end: int) -> dict:
    return {"start": start, "end": end, "text": text[start:end]}


def signals(original: str, text: str, rules: dict[str, str]) -> list[dict]:
    findings = []
    occupied: list[tuple[int, int]] = []
    for polarity, pattern in rules.items():
        for match in re.finditer(pattern, text, re.I):
            start, end = match.span()
            if any(start < right and left < end for left, right in occupied):
                continue
            findings.append({"polarity": polarity, **evidence(original, start, end)})
            occupied.append((start, end))
    return sorted(findings, key=lambda row: row["start"])


def polarity(findings: list[dict], default: str) -> str:
    present = {row["polarity"] for row in findings} - {"uncertain"}
    if len(present) > 1:
        return "mixed"
    return next(iter(present), "uncertain" if findings else default)


def discover_sources(original: str, text: str) -> list[dict]:
    found = {}
    for clause in CLAUSES.finditer(text):
        if not SOURCE_CONTEXT.search(clause[0]) or NEGATED_SOURCE.search(clause[0]):
            continue
        for code, pattern in SOURCES.items():
            if code in found:
                continue
            hit = re.search(pattern, clause[0], re.I)
            if hit:
                found[code] = {
                    "code": code,
                    **evidence(original, clause.start() + hit.start(), clause.start() + hit.end()),
                }
    return sorted(found.values(), key=lambda row: row["start"])


def analyze(text: str, language: str) -> dict:
    supported = language == "fr"
    result = {
        "version": VERSION,
        "status": "heuristic_unvalidated" if supported else "unsupported_language",
        "sources": [],
        "factors": [],
        "expressed_trust": "undetermined",
        "trust_evidence": [],
        "book_sentiment": "undetermined",
        "book_evidence": [],
    }
    if not supported:
        return result

    # The replacements preserve offsets into the stored commentary.
    searchable = text.replace("’", "'").replace("‘", "'")
    result["sources"] = discover_sources(text, searchable)
    for code, rules in FACTOR_RULES.items():
        hits = signals(text, searchable, rules)
        if hits:
            result["factors"].append(
                {
                    "code": code,
                    "polarity": polarity(hits, "uncertain"),
                    "evidence": hits,
                }
            )
    trust = signals(text, searchable, TRUST_RULES)
    book = signals(text, searchable, BOOK_RULES)
    result["expressed_trust"] = polarity(trust, "undetermined")
    result["trust_evidence"] = trust
    result["book_sentiment"] = polarity(book, "undetermined")
    result["book_evidence"] = book
    return result
