import { Component, input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Icon } from './icon';
import { Book } from './models';

@Component({
  selector: 'lt-book-card',
  imports: [RouterLink, Icon],
  template: `
    <a class="book-card" [routerLink]="['/catalogue', book().id]">
      <div class="book-cover" [attr.data-tone]="book().id % 4" aria-hidden="true">
        <div class="cover-border">
          <span>{{ book().author }}</span>
          <b>{{ book().title }}</b>
          <span class="ornament">✦</span>
        </div>
      </div>
      <div class="book-caption">
        <div class="book-meta"><span>{{ book().genre }}</span><span>{{ book().year }}</span></div>
        <h3>{{ book().title }}</h3>
        <p>{{ book().author }}</p>
        @if (reason()) { <span class="reason">Votre préférence · {{ reason() }}</span> }
        <span class="book-link" aria-hidden="true"><lt-icon name="arrow" /></span>
      </div>
    </a>
  `,
})
export class BookCard {
  readonly book = input.required<Book>();
  readonly reason = input('');
}
