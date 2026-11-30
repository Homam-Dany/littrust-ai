import { Component } from '@angular/core';

@Component({
  template: `
    <div class="page-intro"><h1>Le projet LitTrust AI</h1><p>Observatoire intelligent de la recommandation littéraire</p></div>
    <article class="panel prose">
      <h2>Comment naît la confiance ?</h2>
      <p>Les jeunes lecteurs découvrent des ouvrages auprès de leurs proches, sur les réseaux sociaux, en librairie ou en bibliothèque. Le projet étudie les relations entre ces canaux, l’expertise perçue, l’affinité, la popularité, l’authenticité et la confiance exprimée.</p>
      <h2>Méthodologie</h2>
      <p>Le protocole prévoit un corpus autorisé, des déclarations recueillies auprès de volontaires et des annotations humaines. L’évaluation comparera des modèles sur des partitions séparées par participant et dans le temps.</p>
      <h2>État du projet</h2>
      <p>Le laboratoire permet d’importer un corpus privé, d’annoter des observations et de comparer des résultats descriptifs. L’analyse lexicale française fournit des indices à vérifier. La collecte humaine et la validation scientifique restent à réaliser.</p>
      <h2>Équipe</h2>
      <p>Homam Dany et Houssam El Hajioui · Encadrement par Pr. Sanae Dahman.</p>
      <p>Master Ingénierie des Données et Intelligence Artificielle · Faculté des Sciences et Techniques de Tanger · 2026–2027.</p>
      <h2 id="confidentialite">Confidentialité</h2>
      <p>Les comptes servent à conserver les préférences et à gérer l’accès aux imports. L’instance stocke l’adresse de connexion, une empreinte du mot de passe et les genres choisis. Le thème est enregistré dans le navigateur. Le laboratoire réserve les textes importés au chercheur propriétaire de l’étude. Les réponses de questionnaire sont importées après autorisation, dans une instance de recherche distincte.</p>
      <p>Pour une demande relative à votre compte, contactez l’équipe responsable de l’instance auprès de l’établissement.</p>
    </article>
  `,
})
export class AboutPage {}
