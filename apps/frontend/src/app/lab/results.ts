import { Component, input } from '@angular/core';
import { FACTORS, LAYERS, SOURCES, Summary } from './models';

@Component({
  selector: 'lt-lab-results',
  templateUrl: './results.html',
})
export class LabResults {
  readonly result = input.required<Summary>();
  readonly layers = LAYERS;
  readonly sources = SOURCES;
  readonly factors = FACTORS;
  readonly entries = Object.entries;
  readonly factorList = Object.entries(FACTORS);
}
