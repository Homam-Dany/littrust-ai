import { Component, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { catchError, of, switchMap, tap } from 'rxjs';
import { Api, describeError } from './api';
import { BookCard } from './book-card';
import { Icon } from './icon';
import { BookDetail, BookPage } from './models';

@Component({
  imports: [FormsModule, BookCard, Icon],
  template: `
    <div class="page-intro"><h1>Catalogue</h1><p>Recherchez une œuvre, un auteur ou un genre littéraire.</p></div>
    <form class="panel toolbar" (ngSubmit)="filter()">
      <label>Titre ou auteur<input name="q" type="search" maxlength="200" [(ngModel)]="query"></label>
      <label>Genre<select name="genre" [(ngModel)]="genre">
        <option value="">Tous les genres</option>
        @for (row of api.overview()?.genres ?? []; track row.genre) { <option [value]="row.genre">{{ row.genre }}</option> }
      </select></label>
      <button class="button primary" type="submit"><lt-icon name="search" />Rechercher</button>
    </form>
    @if (error()) { <p role="alert" class="notice error">{{ error() }}</p> }
    @else if (page(); as result) {
      <p class="result-count" aria-live="polite">{{ result.total }} {{ result.total === 1 ? 'livre' : 'livres' }}</p>
      <div class="shelf">@for (book of result.items; track book.id) { <lt-book-card [book]="book" /> }</div>
      @if (!result.items.length) { <p class="empty">Aucun livre pour cette recherche.</p> }
      @if (result.offset > 0 || result.offset + result.limit < result.total) {
        <nav class="pagination" aria-label="Pages du catalogue">
          <button class="button secondary" (click)="filter(result.offset - result.limit)" [disabled]="result.offset === 0">Précédent</button>
          <button class="button secondary" (click)="filter(result.offset + result.limit)" [disabled]="result.offset + result.limit >= result.total">Suivant</button>
        </nav>
      }
    } @else { <p role="status">Chargement du catalogue…</p> }
  `,
})
export class CatalogPage {
  readonly api = inject(Api);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  readonly page = signal<BookPage | null>(null);
  readonly error = signal('');
  query = '';
  genre = '';

  constructor() {
    this.route.queryParamMap.pipe(
      switchMap(params => {
        this.query = (params.get('q') ?? '').slice(0, 200);
        this.genre = (params.get('genre') ?? '').slice(0, 60);
        const raw = Number(params.get('offset') ?? 0);
        const offset = Number.isInteger(raw) && raw > 0 && raw <= 1_000_000 ? raw : 0;
        this.error.set('');
        this.page.set(null);
        return this.api.books(this.query, this.genre, offset).pipe(catchError((error: unknown) => {
          this.error.set(describeError(error));
          return of(null);
        }));
      }),
      takeUntilDestroyed(),
    ).subscribe(page => this.page.set(page));
  }

  filter(offset = 0) {
    void this.router.navigate([], { queryParams: {
      q: this.query.trim() || null, genre: this.genre || null, offset: offset > 0 ? offset : null,
    } });
  }
}

@Component({
  imports: [RouterLink, Icon],
  template: `
    <a class="text-link back" routerLink="/catalogue"><lt-icon name="back" /> Catalogue</a>
    @if (error()) { <p class="notice error" role="alert">{{ error() }}</p> }
    @else if (book(); as data) {
      <div class="detail panel">
        <div class="book-cover detail-cover" [attr.data-tone]="data.id % 4" aria-hidden="true">
          <div class="cover-border"><span>{{data.author}}</span><b>{{data.title}}</b><span class="ornament">✦</span></div>
        </div>
        <div>
          <span class="tag">{{ data.genre }}</span>
          <h1>{{ data.title }}</h1>
          <p class="author">{{ data.author }}</p>
          <p>{{ data.description || 'Résumé indisponible.' }}</p>
          <dl class="metadata"><dt>Année</dt><dd>{{ data.year }}</dd><dt>Langue</dt><dd>{{ data.language }}</dd><dt>Source</dt><dd>{{ data.source }}</dd><dt>Droits déclarés</dt><dd>{{ data.license }}</dd></dl>
          @if (data.url) { <a class="button primary" [href]="data.url" target="_blank" rel="noopener noreferrer">Consulter la source <lt-icon name="arrow" /></a> }
        </div>
      </div>
    } @else { <p role="status">Chargement de la fiche…</p> }
  `,
})
export class BookPageView {
  private readonly api = inject(Api);
  private readonly route = inject(ActivatedRoute);
  readonly book = signal<BookDetail | null>(null);
  readonly error = signal('');

  constructor() {
    this.route.paramMap.pipe(
      tap(() => { this.error.set(''); this.book.set(null); }),
      switchMap(params => this.api.book(params.get('id') ?? '').pipe(catchError((error: unknown) => {
        this.error.set(describeError(error));
        return of(null);
      }))),
      takeUntilDestroyed(),
    ).subscribe(book => this.book.set(book));
  }
}
