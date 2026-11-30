import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { Api, describeError } from './api';
import { Icon } from './icon';

@Component({
  selector: 'littrust-app',
  imports: [FormsModule, RouterOutlet, RouterLink, RouterLinkActive, Icon],
  templateUrl: './app.html',
})
export class App {
  readonly api = inject(Api);
  private readonly router = inject(Router);
  readonly dark = signal(localStorage.getItem('littrust-theme') === 'dark');
  readonly authError = signal('');
  readonly signingOut = signal(false);
  search = '';

  constructor() {
    document.documentElement.dataset['theme'] = this.dark() ? 'dark' : 'light';
    void this.api.loadSession();
    void this.api.loadOverview().catch(() => undefined);
  }

  toggleTheme() {
    const theme = this.dark() ? 'light' : 'dark';
    this.dark.set(theme === 'dark');
    document.documentElement.dataset['theme'] = theme;
    localStorage.setItem('littrust-theme', theme);
  }

  searchCatalog() {
    void this.router.navigate(['/catalogue'], { queryParams: { q: this.search.trim() || null } });
  }

  async logout() {
    this.signingOut.set(true);
    this.authError.set('');
    try {
      await this.api.logout();
      await this.router.navigate(['/']);
    } catch (error) {
      this.authError.set(describeError(error));
    } finally {
      this.signingOut.set(false);
    }
  }
}
