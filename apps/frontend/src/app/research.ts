import { DatePipe } from '@angular/common';
import { Component, effect, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { Api, describeError } from './api';
import { ImportReport } from './models';

@Component({
  imports: [DatePipe, FormsModule, RouterLink],
  templateUrl: './research.html',
})
export class ResearchPage {
  readonly api = inject(Api);
  readonly history = signal<ImportReport[]>([]);
  readonly report = signal<ImportReport | null>(null);
  readonly busy = signal(false);
  readonly error = signal('');
  readonly historyError = signal('');
  file: File | null = null;
  source = '';
  license = '';
  confirmed = false;

  constructor() {
    effect(() => {
      if (this.api.user()?.role === 'researcher') void this.loadHistory();
    });
  }

  chooseFile(event: Event) {
    this.file = (event.target as HTMLInputElement).files?.[0] ?? null;
  }

  async submit() {
    if (!this.file || !this.confirmed || this.busy()) return;
    this.error.set('');
    if (!this.file.name.toLowerCase().endsWith('.csv') || this.file.size > 512 * 1024) {
      this.error.set('Sélectionnez un fichier .csv de 512 Kio maximum.');
      return;
    }
    this.busy.set(true);
    this.report.set(null);
    try {
      const report = await firstValueFrom(this.api.import(this.file, this.source.trim(), this.license.trim()));
      this.report.set(report);
      await this.loadHistory();
      await this.api.loadOverview();
    } catch (error) {
      this.error.set(describeError(error));
    } finally {
      this.busy.set(false);
    }
  }

  private async loadHistory() {
    this.historyError.set('');
    try {
      this.history.set(await firstValueFrom(this.api.imports()));
    } catch (error) {
      this.historyError.set(describeError(error));
    }
  }
}
