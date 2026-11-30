import { Component, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { RouterLink } from '@angular/router';
import { Api, describeError } from './api';
import { BookCard } from './book-card';
import { Icon } from './icon';
import { LabPreview } from './lab/preview';
import { Book } from './models';

@Component({
  imports: [RouterLink, BookCard, Icon, LabPreview],
  templateUrl: './home.html',
})
export class HomePage {
  readonly api = inject(Api);
  readonly books = signal<Book[] | null>(null);
  readonly error = signal('');

  constructor() {
    this.api.books('', '', 0, 4).pipe(takeUntilDestroyed()).subscribe({
      next: page => this.books.set(page.items),
      error: (error: unknown) => this.error.set(describeError(error)),
    });
  }
}
