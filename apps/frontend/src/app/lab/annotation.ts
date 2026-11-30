import { Component, effect, input, output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { AnnotationInput, DIRECTIONS, FACTORS, Observation, Polarity, Revision, SOURCES } from './models';

function annotationDraft(item: Observation): AnnotationInput {
  const existing = item.annotation;
  return {
    sources: existing?.sources.map(label => ({ ...label })) ?? [],
    factors: existing?.factors.map(label => ({ ...label })) ?? [],
    expressed_trust: existing?.expressed_trust ?? 'undetermined',
    trust_quote: existing?.trust_quote ?? '',
    book_sentiment: existing?.book_sentiment ?? 'undetermined',
    note: existing?.note ?? '',
    expected_revision: item.annotation_revision,
  };
}

@Component({
  selector: 'lt-lab-annotation',
  imports: [FormsModule],
  templateUrl: './annotation.html',
})
export class LabAnnotation {
  readonly observation = input.required<Observation>();
  readonly revisions = input.required<Revision[]>();
  readonly busy = input(false);
  readonly independent = input(false);
  readonly saved = output<AnnotationInput>();

  readonly sources = Object.entries(SOURCES).filter(([code]) => code !== 'unknown');
  readonly factors = Object.entries(FACTORS);
  readonly directions = DIRECTIONS;
  readonly sourceNames = SOURCES;
  readonly factorNames = FACTORS;
  draft: AnnotationInput | null = null;

  constructor() {
    effect(() => { this.draft = annotationDraft(this.observation()); });
  }

  applySuggestions() {
    const draft = this.draft;
    const analysis = this.observation().analysis;
    if (!draft || analysis?.status !== 'heuristic_unvalidated') return;
    draft.sources = analysis.sources.map(item => ({ code: item.code, quote: item.text }));
    draft.factors = analysis.factors.map(item => ({
      code: item.code, polarity: item.polarity, quote: item.evidence[0]?.text ?? '',
    }));
    draft.expressed_trust = analysis.expressed_trust;
    draft.trust_quote = analysis.trust_evidence[0]?.text ?? '';
    draft.book_sentiment = analysis.book_sentiment;
  }

  source(code: string) {
    return this.draft?.sources.find(label => label.code === code);
  }

  toggleSource(code: string, checked: boolean) {
    if (!this.draft) return;
    if (checked) this.draft.sources.push({ code, quote: '' });
    else this.draft.sources = this.draft.sources.filter(label => label.code !== code);
  }

  factor(code: string) {
    return this.draft?.factors.find(label => label.code === code);
  }

  chooseFactor(code: string, polarity: Polarity | '') {
    if (!this.draft) return;
    const previous = this.factor(code);
    this.draft.factors = this.draft.factors.filter(label => label.code !== code);
    if (polarity) this.draft.factors.push({ code, polarity, quote: previous?.quote ?? '' });
  }
}
