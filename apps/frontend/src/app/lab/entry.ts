import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Api } from '../api';
import { LabPage } from './lab';
import { LabPreview } from './preview';

@Component({
  imports: [RouterLink, LabPage, LabPreview],
  template: `
    @if (api.sessionLoading()) {
      <p role="status">Vérification de la session…</p>
    } @else if (api.user()?.role === 'researcher') {
      <lt-lab-workspace />
    } @else {
      <header class="page-intro">
        <h1>Laboratoire de recherche littéraire</h1>
        <p>Étudiez les sources de découverte et les facteurs de confiance exprimés dans les recommandations de livres.</p>
      </header>
      @if (api.overview()?.mode === 'demo') { <lt-lab-preview /> }
      <section class="section panel">
        <h2>Travailler sur une étude</h2>
        <p class="field-help">Le rôle chercheur permet de préparer une étude, de recueillir des réponses par invitation, de comparer deux annotations et d’exporter un rapport PDF.</p>
        @if (api.user()?.role === 'admin') {
          <p class="field-help">Dans Administration, choisissez le compte qui travaillera sur l’étude et attribuez-lui le rôle Chercheur.</p>
          <a class="button primary" routerLink="/admin">Gérer les accès chercheurs</a>
        } @else if (api.user()) {
          <p class="notice">Pour créer une étude, demandez le rôle Chercheur à l’administrateur de l’instance.</p>
        } @else {
          <a class="button primary" routerLink="/connexion">Connexion chercheur</a>
        }
      </section>
    }
  `,
})
export class LabEntry {
  readonly api = inject(Api);
}
