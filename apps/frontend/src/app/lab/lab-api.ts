import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import {
  AnnotationInput, Batch, Cohort, CorpusKind, Layer, Manifest, Observation, ObservationPage,
  Questionnaire, Revision, Study, StudyInput, Summary,
} from './models';

const LAB = '/api/v1/lab';
const STUDIES = LAB + '/studies';

export type PreviewSample = 'library' | 'affinity' | 'distrust';

export interface PreviewResult {
  text: string;
  publication_platform: string;
  analysis: NonNullable<Observation['analysis']>;
}

@Injectable({ providedIn: 'root' })
export class LabApi {
  private readonly http = inject(HttpClient);

  preview(sample: PreviewSample) {
    return this.http.get<PreviewResult>(LAB + '/example', { params: { sample } });
  }

  list() {
    return this.http.get<Study[]>(STUDIES);
  }

  create(data: StudyInput) {
    return this.http.post<Study>(STUDIES, data);
  }

  update(id: string, data: StudyInput) {
    return this.http.put<Study>(STUDIES + '/' + id, data);
  }

  batches(id: string) {
    return this.http.get<Batch[]>(STUDIES + '/' + id + '/batches');
  }

  importCorpus(id: string, file: File, kind: CorpusKind, provenance: string, rightsRef: string, version: string) {
    const values: Record<string, string> = {
      kind, provenance, rights_ref: rightsRef, approved: 'true',
    };
    if (version) values['questionnaire_version'] = version;
    return this.http.post<Batch>(STUDIES + '/' + id + '/corpus', file, {
      params: new HttpParams({ fromObject: values }),
      headers: { 'Content-Type': file.name.toLowerCase().endsWith('.json') ? 'application/json' : 'text/csv' },
    });
  }

  questionnaire(id: string, title: string, questions: string) {
    return this.http.post<Questionnaire>(STUDIES + '/' + id + '/questionnaires', { title, questions });
  }

  observations(id: string, cohort: Cohort, offset: number) {
    return this.http.get<ObservationPage>(STUDIES + '/' + id + '/observations', {
      params: { cohort, offset, limit: 25 },
    });
  }

  analyze(id: string) {
    return this.http.post<Manifest>(STUDIES + '/' + id + '/analysis', {});
  }

  annotate(study: string, item: string, data: AnnotationInput) {
    return this.http.put<Observation>(STUDIES + '/' + study + '/observations/' + item + '/annotation', data);
  }

  revisions(study: string, item: string) {
    return this.http.get<Revision[]>(STUDIES + '/' + study + '/observations/' + item + '/revisions');
  }

  summary(id: string, layer: Layer, cohort: Cohort) {
    return this.http.get<Summary>(STUDIES + '/' + id + '/summary', { params: { layer, cohort } });
  }

  download(id: string, layer: Layer, cohort: Cohort, format: 'csv' | 'json', include: boolean) {
    return this.http.post(STUDIES + '/' + id + '/export', {
      include_observations: include, confirm_private: include,
    }, { params: { layer, cohort, format }, responseType: 'blob' });
  }
}
