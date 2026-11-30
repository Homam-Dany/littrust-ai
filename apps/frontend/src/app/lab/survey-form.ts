import { Component, input, output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { SOURCES, SurveyInstrument, SurveyResponse } from './models';

@Component({
  selector: 'lt-survey-form',
  imports: [FormsModule],
  templateUrl: './survey-form.html',
})
export class SurveyForm {
  readonly instrument = input.required<SurveyInstrument>();
  readonly preview = input(false);
  readonly busy = input(false);
  readonly submitted = output<SurveyResponse>();
  readonly previewNotice = output<void>();
  readonly sources = Object.entries(SOURCES).filter(([code]) => code !== 'unknown');
  readonly ratings = [
    ['declared_trust', 'Confiance accordée à cette recommandation avant la lecture'],
    ['expertise_rating', 'Expertise littéraire perçue de la personne qui recommande'],
    ['affinity_rating', 'Proximité entre ses goûts et les vôtres'],
    ['popularity_rating', 'Popularité perçue de la recommandation'],
    ['authenticity_rating', 'Sincérité perçue de la personne qui recommande'],
  ] as const;
  readonly levels = [1, 2, 3, 4, 5];
  readonly ages = [
    ['18-20', '18 à 20 ans'], ['21-25', '21 à 25 ans'], ['26-34', '26 à 34 ans'],
    ['35+', '35 ans ou plus'], ['unknown', 'Je préfère ne pas répondre'],
  ];
  readonly languages = [['fr', 'Français'], ['ar', 'Arabe'], ['ary', 'Darija'], ['en', 'Anglais'], ['unknown', 'Autre']];
  consent = false;
  draft: SurveyResponse = {
    text: '', book_title: '', language: 'fr', age_band: 'unknown', reported_source: null,
    consulted_sources: [], declared_trust: null, expertise_rating: null, affinity_rating: null,
    popularity_rating: null, authenticity_rating: null, consent: true,
  };
  followUp: (string | null)[] = [null, null, null];

  submit() {
    if (this.preview()) {
      this.previewNotice.emit();
      return;
    }
    if (this.consent && this.draft.text.trim()) {
      this.submitted.emit({
        ...this.draft,
        consulted_sources: this.followUp.filter((source): source is string => source !== null),
      });
    }
  }
}
