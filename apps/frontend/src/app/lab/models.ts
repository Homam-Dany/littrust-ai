export interface StudyInput {
  title: string;
  question: string;
  hypotheses: string;
  analysis_plan: string;
  population: string;
  period_start: string | null;
  period_end: string | null;
}

export interface Questionnaire {
  title: string;
  questions: string;
  version: number;
  format?: 'manual' | 'discovery-v1';
}

export interface Manifest {
  model: string;
  observations: number;
  supported: number;
  input_sha256: string;
  output_sha256: string;
}

export interface Study extends StudyInput {
  id: string;
  questionnaires: Questionnaire[];
  last_analysis: Manifest | null;
  protocol: FrozenProtocol | null;
}

export type CorpusKind = 'synthetic' | 'authorized_comments' | 'survey';
export type Cohort = 'all' | 'young' | 'unknown' | 'other';
export type Layer = 'human' | 'lexical' | 'declared';
export type Polarity = 'positive' | 'negative' | 'mixed' | 'uncertain';
export type Trust = 'positive' | 'negative' | 'mixed' | 'undetermined';

export interface Batch {
  id: string;
  number: number;
  sha256: string;
  kind: CorpusKind;
  provenance: string;
  rights_ref: string;
  questionnaire_version: number | null;
  quality: {
    status: 'accepted' | 'rejected';
    rows: number;
    inserted: number;
    duplicates: number;
    invalid: number;
    issues: { line: number; message: string }[];
  };
}

export interface Evidence {
  start: number;
  end: number;
  text: string;
}

export interface HumanAnnotation {
  sources: { code: string; quote: string }[];
  factors: { code: string; polarity: Polarity; quote: string }[];
  expressed_trust: Trust;
  trust_quote: string;
  book_sentiment: Trust;
  note: string;
}

export interface AnnotationInput extends HumanAnnotation {
  expected_revision: number;
}

export interface Revision {
  revision: number;
  created_at: number;
  annotation: HumanAnnotation;
}

export interface Observation {
  id: string;
  text: string;
  line: number;
  batch_id: string;
  declared: {
    language: string;
    publication_platform: string;
    age_band: string;
    observed_on: string | null;
    book_title: string;
    reported_source: string | null;
    consulted_sources?: string[] | null;
    declared_trust: number | null;
  };
  analysis: {
    version: string;
    status: 'heuristic_unvalidated' | 'unsupported_language';
    sources: (Evidence & { code: string })[];
    factors: { code: string; polarity: Polarity; evidence: Evidence[] }[];
    expressed_trust: Trust;
    trust_evidence: Evidence[];
    book_sentiment: Trust;
    book_evidence: Evidence[];
  } | null;
  annotation: HumanAnnotation | null;
  annotation_revision: number;
}

export interface ObservationPage {
  total: number;
  items: Observation[];
}

export interface Distribution {
  n: number;
  missing: number;
  median: number | null;
  counts: number[];
}

export interface Summary {
  layer: Layer;
  cohort: Cohort;
  corpus_n: number;
  included_n: number;
  labeled_n: number;
  age_unknown_n: number;
  observed_from: string | null;
  observed_to: string | null;
  sources: Record<string, number>;
  factors: Record<string, number>;
  expressed_trust: Record<string, number>;
  source_factors: Record<string, Record<string, number>>;
  trajectories: { steps: string[]; count: number }[];
  batches: { number: number; sha256: string; kind: CorpusKind }[];
  declared_trust: Distribution;
  declared_factors: Record<string, Distribution>;
  agreement: {
    paired_n: number;
    labels: { family: string; code: string; tp: number; fp: number; fn: number; f1: number }[];
  };
}

export interface FrozenProtocol extends StudyInput {
  questionnaire: Questionnaire;
  frozen_at: number;
  sha256: string;
}

export interface CollectionStatus {
  status: 'draft' | 'open' | 'closed';
  opened_at: number | null;
  closed_at: number | null;
  invitations: number;
  responses: number;
}

export interface SurveyInstrument {
  title: string;
  instructions: string;
  version: number;
  format: 'discovery-v1';
  mode: 'demo' | 'research';
}

export interface SurveyResponse {
  consent: true;
  text: string;
  book_title: string;
  language: string;
  age_band: string;
  reported_source: string | null;
  consulted_sources: string[];
  declared_trust: number | null;
  expertise_rating: number | null;
  affinity_rating: number | null;
  popularity_rating: number | null;
  authenticity_rating: number | null;
}

export interface SharedStudy {
  id: string;
  title: string;
}

export interface Comparison {
  reviewer: { email: string; active: boolean } | null;
  submitted_n: number;
  paired_n: number;
  factor_counts: Record<string, { comparable: number; agreed: number }>;
  items: {
    id: string;
    text: string;
    owner: HumanAnnotation;
    colleague: HumanAnnotation;
    differences: string[];
  }[];
}

export type ReportFormat = 'csv' | 'json' | 'pdf' | 'zip';

export const SOURCES: Record<string, string> = {
  teacher: 'Enseignement', friend: 'Amitié', family: 'Famille', library: 'Bibliothèque',
  bookshop: 'Librairie', influencer: 'Influence littéraire', booktok: 'BookTok',
  booktube: 'BookTube', bookstagram: 'Bookstagram', critic: 'Critique littéraire',
  algorithm: 'Recommandation algorithmique', personal: 'Découverte personnelle',
  social_other: 'Autre réseau social', unknown: 'Source indéterminée',
};

export const FACTORS: Record<string, string> = {
  expertise: 'Expertise', affinity: 'Affinité', popularity: 'Popularité', authenticity: 'Authenticité',
};

export const DIRECTIONS: Record<string, string> = {
  positive: 'Positive', negative: 'Négative', mixed: 'Mixte',
  uncertain: 'Incertaine', undetermined: 'Indéterminée',
};

export const LAYERS: Record<Layer, string> = {
  human: 'Annotations humaines', lexical: 'Indices lexicaux', declared: 'Sources déclarées',
};
