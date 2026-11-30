import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { Api, describeError } from '../api';
import { Icon } from '../icon';
import { LabApi } from './lab-api';
import { LabAnnotation } from './annotation';
import { LabResults } from './results';
import {
  AnnotationInput, Batch, Cohort, CorpusKind, Layer, Observation, ObservationPage, Revision,
  Study, StudyInput, Summary,
} from './models';

const INITIAL: StudyInput = {
  title: '', question: '', population: '', hypotheses: '', period_start: null, period_end: null,
};

const INSTRUMENT = `0. Lire la notice, demander l’accord volontaire et expliquer le retrait. En cas de refus, ne recueillir aucune réponse.
1. Tranche d’âge déclarée · 18–20, 21–25, 26–34, 35+, préfère ne pas répondre.
2. Sur les 30 derniers jours, à quelle fréquence avez-vous lu ? Quels genres lisez-vous le plus ?
3. Pensez à une recommandation précise. Quel livre, quelle source, quel type de recommandant et quel canal ? Où avez-vous éventuellement publié votre réponse ?
4. Pour cette recommandation, évaluez séparément la compétence perçue, la proximité de goûts, la visibilité sociale et la sincérité perçue. Échelle 1 très faible à 5 très forte, ou sans réponse.
5. Quel degré de confiance accordiez-vous à cette recommandation avant la lecture ? Même échelle, ou sans réponse.
6. Aviez-vous l’intention de lire le livre ? Avez-vous suivi la recommandation ? Si vous avez lu le livre, quelle a été votre satisfaction ?
7. Qu’est-ce qui a justifié votre décision ? Décrivez-le sans citer de nom, compte, adresse ou lien.`;

type Section = 'protocole' | 'corpus' | 'annotation' | 'questionnaire' | 'resultats';

@Component({
  selector: 'lt-lab-workspace',
  imports: [FormsModule, RouterLink, Icon, LabAnnotation, LabResults],
  templateUrl: './lab.html',
})
export class LabPage {
  readonly api = inject(Api);
  private readonly lab = inject(LabApi);
  readonly studies = signal<Study[] | null>(null);
  readonly active = signal<Study | null>(null);
  readonly batches = signal<Batch[]>([]);
  readonly currentBatch = signal<Batch | null>(null);
  readonly page = signal<ObservationPage | null>(null);
  readonly selected = signal<Observation | null>(null);
  readonly revisions = signal<Revision[]>([]);
  readonly summary = signal<Summary | null>(null);
  readonly section = signal<Section>('protocole');
  readonly error = signal('');
  readonly notice = signal('');
  readonly busy = signal(false);
  readonly sections: [Section, string][] = [
    ['protocole', 'Protocole'], ['corpus', 'Corpus'], ['annotation', 'Annotations'],
    ['questionnaire', 'Questionnaire'], ['resultats', 'Résultats et exports'],
  ];
  readonly batchKinds: Record<CorpusKind, string> = {
    synthetic: 'Cas synthétiques', authorized_comments: 'Commentaires autorisés', survey: 'Questionnaire',
  };

  createDraft = { ...INITIAL };
  protocolDraft = { ...INITIAL };
  file: File | null = null;
  kind: Exclude<CorpusKind, 'synthetic'> = 'authorized_comments';
  provenance = '';
  rightsRef = '';
  approved = false;
  questionnaireVersion = '';
  questionnaireTitle = 'Questionnaire pilote';
  questions = INSTRUMENT;
  offset = 0;
  cohort: Cohort = 'all';
  layer: Layer = 'human';
  privateExport = false;

  constructor() {
    void this.refreshList();
  }

  async refreshList() {
    await this.perform(async () => this.studies.set(await firstValueFrom(this.lab.list())));
  }

  open(study: Study) {
    this.active.set(study);
    this.protocolDraft = { ...study };
    this.section.set('protocole');
    this.batches.set([]);
    this.currentBatch.set(null);
    this.page.set(null);
    this.selected.set(null);
    this.summary.set(null);
    this.offset = 0;
    this.cohort = 'all';
    this.layer = 'human';
    this.file = null;
    this.provenance = '';
    this.rightsRef = '';
    this.approved = false;
    this.questionnaireVersion = '';
    this.kind = 'authorized_comments';
    this.privateExport = false;
    this.questionnaireTitle = 'Questionnaire pilote';
    this.questions = INSTRUMENT;
    this.notice.set('');
    this.error.set('');
  }

  closeStudy() {
    this.active.set(null);
    this.error.set('');
    this.notice.set('');
  }

  private clean(draft: StudyInput): StudyInput {
    return {
      title: draft.title.trim(), question: draft.question.trim(), population: draft.population.trim(),
      hypotheses: draft.hypotheses.trim(), period_start: draft.period_start || null,
      period_end: draft.period_end || null,
    };
  }

  async create() {
    await this.perform(async () => {
      const study = await firstValueFrom(this.lab.create(this.clean(this.createDraft)));
      this.studies.update(items => [study, ...(items ?? [])]);
      this.createDraft = { ...INITIAL };
      this.open(study);
      this.notice.set('Étude créée.');
    });
  }

  private setStudy(study: Study) {
    this.active.set(study);
    this.studies.update(items => items?.map(item => item.id === study.id ? study : item) ?? null);
  }

  async saveProtocol(study: Study) {
    await this.perform(async () => {
      this.setStudy(await firstValueFrom(this.lab.update(study.id, this.clean(this.protocolDraft))));
      this.notice.set('Protocole enregistré.');
    });
  }

  async selectSection(section: Section, study: Study) {
    this.section.set(section);
    this.notice.set('');
    this.error.set('');
    if (section === 'corpus') await this.perform(() => this.loadBatches(study));
    if (section === 'annotation') await this.reloadObservations(study, 0);
    if (section === 'resultats') await this.reloadSummary(study);
  }

  chooseFile(event: Event) {
    this.file = (event.target as HTMLInputElement).files?.[0] ?? null;
  }

  private async loadBatches(study: Study) {
    this.batches.set(await firstValueFrom(this.lab.batches(study.id)));
  }

  async submitImport(study: Study) {
    if (!this.file || !this.approved) return;
    const file = this.file;
    const mode = this.api.overview()?.mode;
    if (!mode) return;
    if (!/\.(csv|json)$/i.test(file.name) || file.size > 512 * 1024) {
      this.error.set('Choisissez un CSV ou un JSON de 512 Kio maximum.');
      return;
    }
    await this.perform(async () => {
      const kind = mode === 'demo' ? 'synthetic' : this.kind;
      const batch = await firstValueFrom(this.lab.importCorpus(
        study.id, file, kind, this.provenance, this.rightsRef, kind === 'survey' ? this.questionnaireVersion : '',
      ));
      this.currentBatch.set(batch);
      if (batch.quality.inserted) this.setStudy({ ...study, last_analysis: null });
      await this.loadBatches(study);
    });
  }

  async saveQuestionnaire(study: Study) {
    await this.perform(async () => {
      const version = await firstValueFrom(this.lab.questionnaire(study.id, this.questionnaireTitle, this.questions));
      this.setStudy({ ...study, questionnaires: [...study.questionnaires, version] });
      this.notice.set('Nouvelle version du questionnaire enregistrée.');
    });
  }

  async runAnalysis(study: Study) {
    await this.perform(async () => {
      const manifest = await firstValueFrom(this.lab.analyze(study.id));
      this.setStudy({ ...study, last_analysis: manifest });
      this.notice.set('Analyse lexicale terminée.');
      if (this.section() === 'annotation') await this.loadObservations(study, this.offset);
      if (this.section() === 'resultats') await this.loadSummary(study);
    });
  }

  private async loadObservations(study: Study, offset: number) {
    const page = await firstValueFrom(this.lab.observations(study.id, this.cohort, offset));
    this.page.set(page);
    this.offset = offset;
    this.selected.set(null);
    this.revisions.set([]);
  }

  async reloadObservations(study: Study, offset: number) {
    await this.perform(() => this.loadObservations(study, offset));
  }

  async chooseObservation(study: Study, observation: Observation) {
    this.selected.set(observation);
    this.revisions.set([]);
    await this.perform(async () => {
      this.revisions.set(await firstValueFrom(this.lab.revisions(study.id, observation.id)));
    });
  }

  async saveAnnotation(study: Study, item: Observation, data: AnnotationInput) {
    await this.perform(async () => {
      const updated = await firstValueFrom(this.lab.annotate(study.id, item.id, data));
      this.selected.set(updated);
      this.page.update(page => page ? {
        ...page, items: page.items.map(entry => entry.id === updated.id ? updated : entry),
      } : null);
      this.revisions.set(await firstValueFrom(this.lab.revisions(study.id, updated.id)));
      this.notice.set('Annotation enregistrée.');
    });
  }

  private async loadSummary(study: Study) {
    this.summary.set(await firstValueFrom(this.lab.summary(study.id, this.layer, this.cohort)));
  }

  async reloadSummary(study: Study) {
    await this.perform(() => this.loadSummary(study));
  }

  async export(study: Study, format: 'csv' | 'json', include = false) {
    if (include && !this.privateExport) return;
    await this.perform(async () => {
      const blob = await firstValueFrom(this.lab.download(study.id, this.layer, this.cohort, format, include));
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = include ? 'littrust-etude-privee.json' : 'littrust-agregats.' + format;
      link.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
  }

  private async perform(work: () => Promise<unknown>) {
    if (this.busy()) return;
    this.busy.set(true);
    this.error.set('');
    this.notice.set('');
    try {
      await work();
    } catch (error) {
      this.error.set(describeError(error));
    } finally {
      this.busy.set(false);
    }
  }
}
