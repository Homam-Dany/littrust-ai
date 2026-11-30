import { Component, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { RouterLink } from '@angular/router';
import { catchError, firstValueFrom, of } from 'rxjs';
import { Api, describeError } from './api';
import { BookCard } from './book-card';
import { Suggestion } from './models';

@Component({
  imports: [RouterLink, BookCard],
  template: `
    <div class="page-intro"><h1>Espace lecteur</h1><p>Enregistrez vos genres préférés pour retrouver les œuvres qui leur correspondent.</p></div>
    @if (api.sessionLoading()) { <p role="status">Vérification de la session…</p> }
    @else if (api.user(); as account) {
      <section class="panel">
        <h2>Préférences de lecture</h2>
        <p class="field-help">{{ account.email }}</p>
        @if (api.overview(); as overview) {
          @if (overview.genres.length) {
            <form (submit)="save($event)">
              <fieldset>
                <legend>Choisissez jusqu’à 12 genres</legend>
                <div class="chips">
                  @for (row of overview.genres; track row.genre) {
                    <label><input type="checkbox" [value]="row.genre" [checked]="preferences(account.genres).includes(row.genre)" (change)="toggle(row.genre, account.genres)" [disabled]="busy()">{{ row.genre }}</label>
                  }
                </div>
              </fieldset>
              <button type="submit" class="button primary" [disabled]="busy() || !draft() || (draft()?.length ?? 0) > 12">{{ busy() ? 'Enregistrement…' : 'Enregistrer mes préférences' }}</button>
            </form>
          } @else { <p>Le catalogue ne contient encore aucun genre.</p> }
        } @else { <p>Les genres ne sont pas disponibles actuellement.</p> }
        @if (saved()) { <p class="notice" role="status">Préférences enregistrées.</p> }
        @if (error()) { <p class="notice error" role="alert">{{ error() }}</p> }
      </section>
      <section class="section">
        <div class="section-heading"><h2>Suggestions de lecture</h2></div>
        @if (suggestions(); as items) {
          @if (items.length) {
            <div class="shelf">@for (item of items; track item.book.id) { <lt-book-card [book]="item.book" [reason]="item.matched_genre" /> }</div>
          } @else { <p class="empty">Aucun livre ne correspond à vos préférences enregistrées.</p> }
        }
      </section>
    } @else {
      <p class="notice">Connectez-vous pour accéder à vos préférences.</p>
      <a class="button primary" routerLink="/connexion">Connexion</a>
    }
  `,
})
export class ReaderPage {
  readonly api = inject(Api);
  readonly draft = signal<string[] | null>(null);
  readonly suggestions = signal<Suggestion[] | null>(null);
  readonly busy = signal(false);
  readonly error = signal('');
  readonly saved = signal(false);

  constructor() {
    this.api.suggestions().pipe(
      catchError((error: unknown) => {
        // An anonymous visitor is handled by the session state in the template.
        if (this.api.user()) this.error.set(describeError(error));
        return of(null);
      }),
      takeUntilDestroyed(),
    ).subscribe(items => this.suggestions.set(items));
  }

  preferences(saved: string[]) {
    return this.draft() ?? saved;
  }

  toggle(genre: string, saved: string[]) {
    const selected = this.preferences(saved);
    this.error.set('');
    this.saved.set(false);
    if (selected.includes(genre)) {
      this.draft.set(selected.filter(item => item !== genre));
    } else {
      if (selected.length >= 12) {
        this.error.set('Choisissez au plus 12 genres.');
      }
      this.draft.set([...selected, genre]);
    }
  }

  async save(event: Event) {
    event.preventDefault();
    const genres = this.draft();
    if (!genres || this.busy() || genres.length > 12) return;
    this.busy.set(true);
    this.error.set('');
    try {
      await this.api.savePreferences(genres);
      this.draft.set(null);
      this.saved.set(true);
      this.suggestions.set(await firstValueFrom(this.api.suggestions()));
    } catch (error) {
      this.error.set(describeError(error));
    } finally {
      this.busy.set(false);
    }
  }
}
