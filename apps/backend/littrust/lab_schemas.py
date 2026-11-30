from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180)]
Paragraph = Annotated[str, StringConstraints(strip_whitespace=True, max_length=3000)]
AgeBand = Literal["18-20", "21-25", "26-34", "35+", "unknown"]
Language = Literal["fr", "en", "ar", "ary", "unknown"]
Kind = Literal["synthetic", "authorized_comments", "survey"]
Source = Literal[
    "teacher",
    "friend",
    "family",
    "library",
    "bookshop",
    "influencer",
    "booktok",
    "booktube",
    "bookstagram",
    "critic",
    "algorithm",
    "personal",
    "social_other",
]
Factor = Literal["expertise", "affinity", "popularity", "authenticity"]
Polarity = Literal["positive", "negative", "mixed", "uncertain"]
Trust = Literal["positive", "negative", "mixed", "undetermined"]
Likert = Annotated[int, Field(ge=1, le=5)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class StudyInput(Strict):
    title: Title
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)
    ]
    hypotheses: Paragraph = ""
    analysis_plan: Paragraph = ""
    population: Title
    period_start: date | None = None
    period_end: date | None = None

    @model_validator(mode="after")
    def ordered_period(self) -> "StudyInput":
        if self.period_start and self.period_end and self.period_end < self.period_start:
            raise ValueError("Période inversée.")
        return self


class QuestionnaireInput(Strict):
    title: Title
    format: Literal["manual", "discovery-v1"] = "manual"
    questions: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=6000)
    ]


class SourceLabel(Strict):
    code: Source
    quote: Annotated[str, StringConstraints(max_length=600)] = ""


class FactorLabel(Strict):
    code: Factor
    polarity: Polarity
    quote: Annotated[str, StringConstraints(max_length=600)] = ""


class AnnotationInput(Strict):
    sources: list[SourceLabel] = Field(default_factory=list, max_length=13)
    factors: list[FactorLabel] = Field(default_factory=list, max_length=4)
    expressed_trust: Trust = "undetermined"
    trust_quote: Annotated[str, StringConstraints(max_length=600)] = ""
    book_sentiment: Trust = "undetermined"
    note: Annotated[str, StringConstraints(max_length=600)] = ""
    expected_revision: int = Field(ge=0)

    @model_validator(mode="after")
    def one_label_per_code(self) -> "AnnotationInput":
        for labels in (self.sources, self.factors):
            if len({label.code for label in labels}) != len(labels):
                raise ValueError("Un seul label par catégorie.")
        return self


class ImportMetadata(Strict):
    kind: Kind
    provenance: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=250)
    ]
    rights_ref: Annotated[str, StringConstraints(strip_whitespace=True, max_length=250)] = ""
    questionnaire_version: int | None = Field(default=None, ge=1)
    approved: bool = False


class ObservationInput(Strict):
    text: Annotated[str, StringConstraints(min_length=1, max_length=3000)]
    language: Language = "unknown"
    publication_platform: Annotated[
        str, StringConstraints(strip_whitespace=True, max_length=100)
    ] = ""
    age_band: AgeBand = "unknown"
    participant_code: Annotated[str, StringConstraints(pattern=r"^(?:r-[0-9a-f]{8,32})?$")] = ""
    consent: Literal["yes", "no", "unknown"] = "unknown"
    observed_on: date | None = None
    book_title: Annotated[str, StringConstraints(strip_whitespace=True, max_length=180)] = ""
    reported_source: Source | None = None
    consulted_sources: list[Source] = Field(default_factory=list, max_length=3)
    declared_trust: Likert | None = None
    expertise_rating: Likert | None = None
    affinity_rating: Likert | None = None
    popularity_rating: Likert | None = None
    authenticity_rating: Likert | None = None


class ExportRequest(Strict):
    include_observations: bool = False
    confirm_private: bool = False
