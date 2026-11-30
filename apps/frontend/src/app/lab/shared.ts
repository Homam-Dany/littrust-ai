import { Component, OnInit, inject, input, output, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { describeError } from '../api';
import { LabAnnotation } from './annotation';
import { LabApi } from './lab-api';
import { AnnotationInput, Observation, ObservationPage, SharedStudy } from './models';

@Component({
  selector: 'lt-lab-shared',
  imports: [LabAnnotation],
  template: `
    <section class="panel">
      <button type="button" class="button plain" (click)="closed.emit()">Retour aux études</button>
      <h2>{{ study().title }}</h2>
      <p class="field-help">Annotez chaque observation indépendamment. La remise de chaque annotation est définitive.</p>
      @if (error()) { <p class="notice error" role="alert">{{ error() }}</p> }
      @if (notice()) { <p class="notice" role="status">{{ notice() }}</p> }
      @if (page(); as batch) {
        <div class="lab-observations">
          @for (item of batch.items; track item.id) {
            <button type="button" class="button secondary" (click)="selected.set(item)"
              [attr.aria-pressed]="selected()?.id === item.id" [disabled]="busy()">
              {{ item.text.slice(0, 95) }}{{ item.text.length > 95 ? '…' : '' }}
              <small>{{ item.annotation_revision ? 'Remise' : 'À annoter' }}</small>
            </button>
          } @empty { <p class="empty">Aucune observation disponible.</p> }
        </div>
        @if (offset > 0 || offset + 25 < batch.total) {
          <div class="lab-actions lab-form">
            <button type="button" class="button secondary" [disabled]="busy() || offset === 0" (click)="load(offset - 25)">Précédentes</button>
            <button type="button" class="button secondary" [disabled]="busy() || offset + 25 >= batch.total" (click)="load(offset + 25)">Suivantes</button>
          </div>
        }
      } @else if (busy()) { <p role="status">Chargement des observations…</p> }
    </section>
    @if (selected(); as item) {
      <lt-lab-annotation [observation]="item" [independent]="true" [revisions]="[]" [busy]="busy()" (saved)="save(item, $event)" />
    }
  `,
})
export class LabShared implements OnInit {
  private readonly lab = inject(LabApi);
  readonly study = input.required<SharedStudy>();
  readonly closed = output<void>();
  readonly page = signal<ObservationPage | null>(null);
  readonly selected = signal<Observation | null>(null);
  readonly busy = signal(false);
  readonly error = signal('');
  readonly notice = signal('');
  offset = 0;

  ngOnInit() {
    void this.load(0);
  }

  async load(offset: number) {
    await this.run(async () => {
      this.page.set(await firstValueFrom(this.lab.sharedObservations(this.study().id, offset)));
      this.offset = offset;
      this.selected.set(null);
    });
  }

  async save(item: Observation, data: AnnotationInput) {
    await this.run(async () => {
      const updated = await firstValueFrom(this.lab.secondAnnotation(this.study().id, item.id, data));
      this.selected.set(updated);
      this.page.update(page => page && { ...page, items: page.items.map(entry => entry.id === item.id ? updated : entry) });
      this.notice.set('Annotation indépendante remise.');
    });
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
