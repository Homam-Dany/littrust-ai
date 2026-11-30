import { DatePipe } from '@angular/common';
import { Component, OnInit, computed, inject, input, output, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';
import { describeError } from '../api';
import { LabApi } from './lab-api';
import { CollectionStatus, Study, SurveyInstrument } from './models';
import { SurveyForm } from './survey-form';

@Component({
  selector: 'lt-lab-collection',
  imports: [DatePipe, FormsModule, SurveyForm],
  templateUrl: './collection.html',
})
export class LabCollection implements OnInit {
  private readonly lab = inject(LabApi);
  readonly study = input.required<Study>();
  readonly mode = input.required<'demo' | 'research'>();
  readonly frozen = output<Study>();
  readonly versions = computed(() => this.study().questionnaires.filter(item => item.format === 'discovery-v1'));
  readonly state = signal<CollectionStatus | null>(null);
  readonly preview = signal<SurveyInstrument | null>(null);
  readonly invitation = signal<{ url: string; expires: number } | null>(null);
  readonly busy = signal(false);
  readonly error = signal('');
  readonly notice = signal('');
  readonly statusLabels = { draft: 'Brouillon', open: 'Collecte ouverte', closed: 'Collecte clôturée' };
  version: number | null = null;
  approved = false;
  reference = '';
  closing = false;

  ngOnInit() {
    this.version = this.study().protocol?.questionnaire.version ?? this.versions().at(-1)?.version ?? null;
    void this.refresh();
  }

  showPreview() {
    if (this.preview()) {
      this.preview.set(null);
      return;
    }
    const questionnaire = this.study().protocol?.questionnaire ?? this.versions().find(item => item.version === this.version);
    if (questionnaire) this.preview.set({
      title: questionnaire.title, instructions: questionnaire.questions,
      version: questionnaire.version, mode: this.mode(), format: 'discovery-v1',
    });
  }

  async refresh() {
    await this.run(async () => this.state.set(await firstValueFrom(this.lab.collection(this.study().id))));
  }

  async freeze() {
    const version = this.version;
    if (version === null) return;
    await this.run(async () => {
      const updated = await firstValueFrom(this.lab.freeze(this.study().id, version));
      this.frozen.emit(updated);
      this.notice.set('Protocole figé.');
    });
  }

  async change(action: 'open' | 'close') {
    await this.run(async () => {
      this.state.set(await firstValueFrom(this.lab.changeCollection(this.study().id, action, this.reference, this.approved)));
      this.closing = false;
      if (action === 'close') this.invitation.set(null);
      this.notice.set(action === 'open' ? 'Collecte ouverte.' : 'Collecte clôturée.');
    });
  }

  async generate() {
    await this.run(async () => {
      const result = await firstValueFrom(this.lab.invitation(this.study().id));
      this.invitation.set({ url: location.origin + '/questionnaire#' + result.token, expires: result.expires_at * 1000 });
      this.notice.set('Lien individuel créé.');
      this.state.set(await firstValueFrom(this.lab.collection(this.study().id)));
    });
  }

  async copy(url: string) {
    try {
      await navigator.clipboard.writeText(url);
      this.notice.set('Lien copié.');
    } catch {
      this.notice.set('Sélectionnez le lien affiché et copiez-le.');
    }
  }

  private async run(work: () => Promise<void>) {
    if (this.busy()) return;
    this.busy.set(true);
    this.error.set('');
    this.notice.set('');
    try { await work(); }
    catch (error) { this.error.set(describeError(error)); }
    finally { this.busy.set(false); }
  }
}
