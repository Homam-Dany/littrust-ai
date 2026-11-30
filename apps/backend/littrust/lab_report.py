import csv
import io
import json
from datetime import UTC, datetime
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate

SOURCE_NAMES = {
    "teacher": "Enseignement",
    "friend": "Amitié",
    "family": "Famille",
    "library": "Bibliothèque",
    "bookshop": "Librairie",
    "influencer": "Influence littéraire",
    "booktok": "BookTok",
    "booktube": "BookTube",
    "bookstagram": "Bookstagram",
    "critic": "Critique littéraire",
    "algorithm": "Recommandation algorithmique",
    "personal": "Découverte personnelle",
    "social_other": "Autre réseau social",
    "unknown": "Source indéterminée",
}
FACTOR_NAMES = {
    "expertise": "Expertise",
    "affinity": "Affinité",
    "popularity": "Popularité",
    "authenticity": "Authenticité",
}
LAYER_NAMES = {
    "human": "Annotations humaines",
    "lexical": "Indices lexicaux",
    "declared": "Sources déclarées",
}
COHORT_NAMES = {
    "all": "Toutes",
    "young": "18–25 ans déclarés",
    "other": "Autres âges déclarés",
    "unknown": "Âge inconnu",
}
DICTIONARY = (
    ("mode", "demo / research", "Mode du jeu. En démo, les observations sont fictives."),
    ("layer", "human / lexical / declared", "Origine des étiquettes utilisées."),
    ("cohort", "all / young / other / unknown", "Sélection selon la tranche d’âge déclarée."),
    ("included_n", "entier", "Observations retenues par le filtre."),
    ("labeled_n", "entier", "Observations disponibles pour la méthode sélectionnée."),
    (
        "family, code",
        "catégorie, code",
        "Source, facteur, cooccurrence, trajet déclaré ou niveau ordinal.",
    ),
    ("count", "entier", "Effectif de la catégorie. Les catégories peuvent se recouvrir."),
    ("text", "texte", "Commentaire original, dans le fichier privé sur confirmation."),
    ("declared.reported_source", "code de source", "Source initiale déclarée."),
    (
        "declared.consulted_sources",
        "liste ordonnée de codes",
        "Canaux consultés après la découverte.",
    ),
    (
        "declared.publication_platform",
        "texte",
        "Plateforme sur laquelle le commentaire a été publié.",
    ),
    ("declared.declared_trust", "1–5 / null", "Confiance déclarée, d’aucune à très forte."),
    ("declared.*_rating", "1–5 / null", "Perception de chacune des quatre dimensions."),
    (
        "annotation.expressed_trust",
        "positive / negative / mixed / undetermined",
        "Confiance exprimée en texte et codée manuellement.",
    ),
    ("analysis", "objet / null", "Indices lexicaux exploratoires avec extraits et offsets."),
    ("questionnaire_version", "entier / null", "Version exacte de l’instrument associée au lot."),
)

INK = HexColor("#142739")
TEAL = HexColor("#146658")
TRACK = HexColor("#E3EEED")


def labelled_bars(counts: dict, names: dict, total: int) -> Drawing:
    height = 20 * len(counts) + 10
    drawing = Drawing(490, height)
    for index, (code, count) in enumerate(counts.items()):
        baseline = height - (index + 1) * 20
        label = names.get(code, code)
        drawing.add(String(0, baseline, label, fontSize=9, fillColor=INK))
        drawing.add(Rect(170, baseline - 1, 248, 10, fillColor=TRACK, strokeColor=None))
        if count and total:
            drawing.add(
                Rect(170, baseline - 1, 248 * count / total, 10, fillColor=TEAL, strokeColor=None)
            )
        drawing.add(String(427, baseline, f"{count}/{total}", fontSize=9, fillColor=INK))
    return drawing


def report_pdf(
    title: str,
    question: str,
    document: dict,
    collected_versions: list[int],
) -> bytes:
    metrics = document["summary"]
    styles = getSampleStyleSheet()
    styles["Title"].textColor = INK
    styles["Title"].alignment = 0
    styles["Heading2"].textColor = TEAL
    styles.add(ParagraphStyle("ReportBody", parent=styles["BodyText"], fontSize=10, leading=15))

    def body(value: str) -> Paragraph:
        return Paragraph(escape(value).replace("\n", "<br/>"), styles["ReportBody"])

    def heading(value: str) -> Paragraph:
        return Paragraph(value, styles["Heading2"])

    date = datetime.fromtimestamp(document["created_at"], UTC).date().isoformat()
    mode = (
        "Démonstration · cas fictifs"
        if document["mode"] == "demo"
        else "Recherche · rapport descriptif"
    )
    story = [
        body(f"LitTrust AI · {mode} · {date} UTC"),
        Paragraph(escape(title), styles["Title"]),
        body(question),
        heading("Périmètre de l’analyse"),
        body(
            f"Méthode · {LAYER_NAMES[metrics['layer']]}   |   Cohorte · {COHORT_NAMES[metrics['cohort']]}"
        ),
        body(
            f"Corpus total · {metrics['corpus_n']}   |   Sélection · {metrics['included_n']}   |   "
            f"Observations étiquetées · {metrics['labeled_n']}   |   Âge inconnu · {metrics['age_unknown_n']}"
        ),
        body(
            "Questionnaires associés à des observations sélectionnées · "
            + (", ".join(f"v{number}" for number in collected_versions) or "aucun")
        ),
    ]
    if metrics["sources"]:
        story.extend(
            [
                heading("Sources de découverte"),
                labelled_bars(metrics["sources"], SOURCE_NAMES, metrics["labeled_n"]),
            ]
        )
    if metrics["trajectories"]:
        paths = metrics["trajectories"]
        story.append(heading("Parcours déclarés les plus fréquents"))
        story.append(
            body(
                f"{sum(path['count'] for path in paths)} parcours avec au moins un canal consulté après la découverte."
            )
        )
        for path in paths[:5]:
            journey = " puis ".join(SOURCE_NAMES[step] for step in path["steps"])
            story.append(body(f"{journey} · {path['count']}"))
    if metrics["factors"] and metrics["labeled_n"]:
        story.extend(
            [
                heading("Facteurs exprimés dans les commentaires"),
                labelled_bars(metrics["factors"], FACTOR_NAMES, metrics["labeled_n"]),
            ]
        )
    trust = metrics["declared_trust"]
    story.append(heading("Confiance déclarée"))
    if trust["n"]:
        story.extend(
            [
                body(
                    f"Échelle ordinale 1–5 · médiane {trust['median']} · {trust['missing']} valeur(s) manquante(s)."
                ),
                labelled_bars(
                    {str(index): count for index, count in enumerate(trust["counts"], 1)},
                    {},
                    trust["n"],
                ),
            ]
        )
    else:
        story.append(body("Aucune réponse de confiance déclarée dans cette sélection."))
    story.extend(
        [
            heading("Méthode et interprétation"),
            body(
                "Les effectifs sont descriptifs. Une observation peut mentionner plusieurs catégories. "
                "La confiance déclarée est une mesure distincte de la confiance exprimée dans un commentaire. "
                "Les indices lexicaux sont exploratoires. Les effectifs ne mesurent aucun effet causal."
            ),
        ]
    )
    if document["analysis"]:
        story.append(body("Moteur lexical · " + document["analysis"]["model"]))
    if document.get("protocol"):
        story.append(body(f"Protocole figé · {document['protocol']['sha256']}"))

    def footer(canvas, doc) -> None:
        canvas.setFillColor(TEAL)
        canvas.line(44, 42, A4[0] - 44, 42)
        canvas.setFont("Helvetica", 8)
        canvas.drawString(44, 29, "LitTrust AI · Rapport d’étude")
        canvas.drawRightString(A4[0] - 44, 29, str(doc.page))

    buffer = io.BytesIO()
    SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=44,
        rightMargin=44,
        topMargin=44,
        bottomMargin=56,
        title=title,
        author="LitTrust AI",
    ).build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()


def report_archive(
    pdf: bytes, csv_text: str, document: dict, observations: list[dict] | None
) -> bytes:
    dictionary = io.StringIO(newline="")
    csv.writer(dictionary).writerows([("variable", "type", "description"), *DICTIONARY])
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("rapport.pdf", pdf)
        archive.writestr("agregats.csv", csv_text.encode("utf-8-sig"))
        archive.writestr("dictionnaire.csv", dictionary.getvalue().encode("utf-8-sig"))
        archive.writestr("manifeste.json", json.dumps(document, ensure_ascii=False, indent=2))
        if observations is not None:
            archive.writestr(
                "observations-privees.json", json.dumps(observations, ensure_ascii=False, indent=2)
            )
    return buffer.getvalue()
