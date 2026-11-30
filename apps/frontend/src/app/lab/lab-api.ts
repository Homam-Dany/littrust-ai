import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import {
  AnnotationInput, Batch, Cohort, CorpusKind, Layer, Manifest, Observation, ObservationPage,
  CollectionStatus, Comparison, Questionnaire, ReportFormat, Revision, SharedStudy,
  Study, StudyInput, Summary, SurveyInstrument, SurveyResponse,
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

  study(id: string) {
    return this.http.get<Study>(STUDIES + '/' + id);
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

  questionnaire(id: string, title: string, questions: string, format: NonNullable<Questionnaire['format']>) {
    return this.http.post<Questionnaire>(STUDIES + '/' + id + '/questionnaires', { title, questions, format });
  }

  freeze(id: string, version: number) {
    return this.http.post<Study>(STUDIES + '/' + id + '/protocol/freeze', { questionnaire_version: version });
  }

  collection(id: string) {
    return this.http.get<CollectionStatus>(STUDIES + '/' + id + '/collection');
  }

  changeCollection(id: string, action: 'open' | 'close', reference: string, approved: boolean) {
    return this.http.put<CollectionStatus>(STUDIES + '/' + id + '/collection', {
      action, approval_reference: reference, approved,
    });
  }

  invitation(id: string) {
    return this.http.post<{ token: string; expires_at: number }>(STUDIES + '/' + id + '/collection/invitations', {});
  }

  survey(token: string) {
    return this.http.get<SurveyInstrument>(LAB + '/questionnaire', { headers: { 'X-LitTrust-Invitation': token } });
  }

  submitSurvey(token: string, data: SurveyResponse) {
    return this.http.post(LAB + '/questionnaire', data, { headers: { 'X-LitTrust-Invitation': token } });
  }

  shared() {
    return this.http.get<SharedStudy[]>(LAB + '/shared');
  }

  sharedObservations(id: string, offset: number) {
    return this.http.get<ObservationPage>(LAB + '/shared/' + id + '/observations', { params: { offset } });
  }

  secondAnnotation(id: string, observation: string, data: AnnotationInput) {
    return this.http.put<Observation>(LAB + '/shared/' + id + '/observations/' + observation, data);
  }

  assignReviewer(id: string, email: string) {
    return this.http.put(STUDIES + '/' + id + '/reviewer', { email });
  }

  revokeReviewer(id: string) {
    return this.http.delete(STUDIES + '/' + id + '/reviewer');
  }

  comparison(id: string, offset: number) {
    return this.http.get<Comparison>(STUDIES + '/' + id + '/comparison', { params: { offset } });
  }

  observation(id: string, observation: string) {
    return this.http.get<Observation>(STUDIES + '/' + id + '/observations/' + observation);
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

  download(id: string, layer: Layer, cohort: Cohort, format: ReportFormat, include: boolean) {
    return this.http.post(STUDIES + '/' + id + '/export', {
      include_observations: include, confirm_private: include,
    }, { params: { layer, cohort, format }, responseType: 'blob' });
  }
}
