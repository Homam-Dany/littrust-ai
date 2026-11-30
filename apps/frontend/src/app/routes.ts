import { Routes } from '@angular/router';
import { AboutPage } from './about';
import { AccountPage } from './account';
import { AdminPage } from './admin';
import { requireAdmin, requireSession } from './auth-navigation';
import { LabEntry } from './lab/entry';
import { SurveyPage } from './lab/survey-page';
import { BookPageView, CatalogPage } from './catalog';
import { HomePage } from './home';
import { ReaderPage } from './reader';
import { ResearchPage } from './research';

export const routes: Routes = [
  { path: '', component: HomePage, title: 'Accueil · LitTrust AI' },
  { path: 'catalogue', component: CatalogPage, title: 'Catalogue · LitTrust AI' },
  { path: 'catalogue/:id', component: BookPageView, title: 'Fiche de lecture · LitTrust AI' },
  { path: 'connexion', component: AccountPage, title: 'Connexion · LitTrust AI' },
  {
    path: 'inscription', component: AccountPage, title: 'Inscription · LitTrust AI',
    data: { action: 'register' },
  },
  {
    path: 'lecteur', component: ReaderPage, title: 'Espace lecteur · LitTrust AI',
    canActivate: [requireSession],
  },
  {
    path: 'admin', component: AdminPage, title: 'Administration · LitTrust AI',
    canActivate: [requireAdmin],
  },
  { path: 'laboratoire', component: LabEntry, title: 'Laboratoire de recherche · LitTrust AI' },
  { path: 'questionnaire', component: SurveyPage, title: 'Questionnaire de recherche · LitTrust AI' },
  { path: 'recherche', component: ResearchPage, title: 'Imports bibliographiques · LitTrust AI' },
  { path: 'projet', component: AboutPage, title: 'Le projet · LitTrust AI' },
  { path: '**', redirectTo: '' },
];
