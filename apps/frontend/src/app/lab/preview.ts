import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';
import { describeError } from '../api';
import { LabApi, PreviewResult, PreviewSample } from './lab-api';
import { DIRECTIONS, FACTORS, SOURCES } from './models';

@Component({
  selector: 'lt-lab-preview',
  imports: [FormsModule],
  templateUrl: './preview.html',
})
export class LabPreview {
  private readonly api = inject(LabApi);
  readonly result = signal<PreviewResult | null>(null);
  readonly loading = signal(false);
  readonly error = signal('');
  readonly sources = SOURCES;
  readonly factors = FACTORS;
  readonly directions = DIRECTIONS;
  sample: PreviewSample = 'library';

  constructor() {
    void this.run();
  }

  async run() {
    if (this.loading()) return;
    this.loading.set(true);
    this.error.set('');
    this.result.set(null);
    try {
      this.result.set(await firstValueFrom(this.api.preview(this.sample)));
    } catch (error) {
      this.error.set(describeError(error));
    } finally {
      this.loading.set(false);
    }
  }
}
