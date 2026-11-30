import { Component, OnInit, inject, input, output, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';
import { describeError } from '../api';
import { LabApi } from './lab-api';
import { Comparison, DIRECTIONS, FACTORS, HumanAnnotation, SOURCES } from './models';

@Component({
  selector: 'lt-lab-team',
  imports: [FormsModule],
  templateUrl: './team.html',
})
export class LabTeam implements OnInit {
  private readonly lab = inject(LabApi);
  readonly studyId = input.required<string>();
  readonly review = output<string>();
  readonly result = signal<Comparison | null>(null);
  readonly busy = signal(false);
  readonly error = signal('');
  readonly notice = signal('');
  readonly factors = Object.entries(FACTORS);
  readonly sourceNames = SOURCES;
  readonly factorNames = FACTORS;
  readonly directions = DIRECTIONS;
  readonly differences: Record<string, string> = { ...FACTORS, sources: 'Sources', trust: 'Confiance exprimée' };
  email = '';
  offset = 0;

  ngOnInit() {
    void this.refresh(0);
  }

  async invite() {
    await this.run(async () => {
      await firstValueFrom(this.lab.assignReviewer(this.studyId(), this.email));
      this.email = '';
      this.notice.set('Étude partagée.');
      await this.load(0);
    });
  }

  async revoke() {
    await this.run(async () => {
      await firstValueFrom(this.lab.revokeReviewer(this.studyId()));
      this.notice.set('Accès retiré. Les annotations remises restent dans l’étude.');
      await this.load(0);
    });
  }

  async refresh(offset: number) {
    await this.run(() => this.load(offset));
  }

  private async load(offset: number) {
    this.result.set(await firstValueFrom(this.lab.comparison(this.studyId(), offset)));
    this.offset = offset;
  }

  sourceSummary(annotation: HumanAnnotation): string {
    return annotation.sources.map(item => this.sourceNames[item.code]).join(', ') || 'Indéterminées';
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
