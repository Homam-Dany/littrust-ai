import { Component, input } from '@angular/core';

const paths = {
  mark: 'M12 6.5C9 4 5.5 4 2.5 5v13c3-1 6.5-1 9.5 1.5C15 17 18.5 17 21.5 18V5c-3-1-6.5-1-9.5 1.5Zm0 0v13',
  home: 'm3 10 9-7 9 7v10H3zm6 10v-6h6v6',
  books: 'M3 4h4v16H3zm7 0h4v16h-4zm7 1 3-1 4 15-3 1z',
  shield: 'M12 22s7-3 7-11V5l-7-3-7 3v6c0 8 7 11 7 11Zm-3-11 2 2 4-4',
  user: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z',
  chart: 'M3 3v18h18M8 15v2m5-6v6m5-10v10',
  info: 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 11v6m0-10v.1',
  search: 'M16 16l5 5m-3-10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Z',
  moon: 'M20.3 15.5A8.7 8.7 0 0 1 8.5 3.7a9 9 0 1 0 11.8 11.8Z',
  sun: 'M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19m0-14-1.4 1.4M6.4 17.6 5 19',
  arrow: 'M3 12h17m-6-6 6 6-6 6',
  back: 'M21 12H4m6-6-6 6 6 6',
  layers: 'm12 3 9 5-9 5-9-5Zm-9 9 9 5 9-5m-18 4 9 5 9-5',
  globe: 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM2 12h20M12 2c6 5 6 15 0 20-6-5-6-15 0-20Z',
} as const;

@Component({
  selector: 'lt-icon',
  template: '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path [attr.d]="paths[name()]" /></svg>',
})
export class Icon {
  readonly paths = paths;
  readonly name = input.required<keyof typeof paths>();
}
