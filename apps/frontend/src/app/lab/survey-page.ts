import { Component, effect, inject, signal } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { describeError } from '../api';
import { LabApi } from './lab-api';
import { SurveyInstrument, SurveyResponse } from './models';
import { SurveyForm } from './survey-form';

@Component({
  imports: [RouterLink, SurveyForm],
  template: `
    <section class="panel survey-page">
      @if (sent()) {
        <h1>Réponse enregistrée</h1>
        <p role="status">Merci pour votre participation. Vous pouvez fermer cette page.</p>
        <a class="text-link" routerLink="/">Revenir à l’accueil</a>
      } @else {
        <h1>{{ instrument()?.title ?? 'Questionnaire de recherche' }}</h1>
        @if (error()) { <p class="notice error" role="alert">{{ error() }}</p> }
        @if (instrument(); as form) {
          <p class="field-help">Version {{ form.version }}</p>
          <lt-survey-form [instrument]="form" [busy]="busy()" (submitted)="submit($event)" />
        } @else if (busy()) {
          <p role="status">Vérification du lien…</p>
        }
      }
    </section>
  `,
})
export class SurveyPage {
  private readonly lab = inject(LabApi);
  private readonly token = toSignal(inject(ActivatedRoute).fragment);
  readonly instrument = signal<SurveyInstrument | null>(null);
  readonly error = signal('');
  readonly busy = signal(false);
  readonly sent = signal(false);

  constructor() {
    effect(() => { void this.load(this.token()); });
  }

  private async load(token: string | null | undefined) {
    this.error.set('');
    this.sent.set(false);
    this.instrument.set(null);
    this.busy.set(false);
    if (!token || !/^[0-9a-f]{64}$/.test(token)) {
      this.error.set('Ouvrez le lien complet qui vous a été remis pour participer.');
      return;
    }
    this.busy.set(true);
    try {
      const form = await firstValueFrom(this.lab.survey(token));
      if (this.token() === token) this.instrument.set(form);
    } catch (error) {
      if (this.token() === token) this.error.set(describeError(error));
    } finally {
      if (this.token() === token) this.busy.set(false);
    }
  }

  async submit(data: SurveyResponse) {
    const token = this.token();
    if (!token || this.busy()) return;
    this.busy.set(true);
    this.error.set('');
    try {
      await firstValueFrom(this.lab.submitSurvey(token, data));
      if (this.token() === token) this.sent.set(true);
    } catch (error) {
      if (this.token() === token) this.error.set(describeError(error));
    } finally {
      if (this.token() === token) this.busy.set(false);
    }
  }
}
