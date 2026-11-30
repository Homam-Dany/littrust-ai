# Architecture

Angular en mode strict et SCSS. FastAPI expose le contrat OpenAPI versionné. SQLAlchemy assure la persistance et Alembic gère le schéma. La cible Compose utilise PostgreSQL. SQLite sert aux essais locaux rapides avec le même modèle relationnel.

```mermaid
flowchart LR
    Browser[Navigateur Angular] --> Gateway[Nginx]
    Gateway -->|/api/v1| API[FastAPI]
    API --> Auth[Sessions et permissions]
    API --> ETL[Validation, normalisation et contrôle de doublons]
    API --> Books[Catalogue et suggestions]
    Auth --> PG[(PostgreSQL)]
    ETL --> PG
    Books --> PG
    Corpus[Corpus autorisé à constituer] -.-> ML[Entraînement hors ligne prévu]
```

```mermaid
erDiagram
    ACCOUNT ||--o{ WEB_SESSION : ouvre
    ACCOUNT ||--o{ DATASET_IMPORT : cree
    DATASET_IMPORT ||--o{ BOOK : publie
    ACCOUNT {
        int id PK
        string email UK
        string role
        json genres
    }
    WEB_SESSION {
        string token_hash PK
        int account_id FK
        int expires_at
    }
    DATASET_IMPORT {
        string id PK
        int owner_id FK
        string digest
        json quality
    }
    BOOK {
        int id PK
        string identity UK
        string title
        string genre
        string import_id FK
    }
```

```mermaid
sequenceDiagram
    participant C as Chercheur
    participant A as API
    participant V as Validateur
    participant B as Base
    C->>A: CSV UTF-8, source et licence
    A->>A: Vérifier session, rôle et taille
    A->>V: Normaliser et valider toutes les lignes
    V-->>A: Lignes valides et rapport
    A->>B: Enregistrer rapport et, si accepté, livres dans une transaction
    A-->>C: Rapport de qualité
```

Le catalogue a vocation à être public. Le rapport d’import appartient à son auteur. La démonstration et la recherche utilisent des volumes ou des fichiers de base distincts, sans réemploi des données de démonstration. Le worker est prévu pour les opérations longues. Le flux traité ici plafonne à 512 Kio et 1 000 lignes.

## Cas d’utilisation

```mermaid
flowchart LR
  V[Visiteur] --> C[Rechercher et ouvrir une fiche]
  L[Lecteur connecté] --> C
  L --> P[Enregistrer ses genres et consulter les suggestions]
  R[Chercheur] --> I[Importer des métadonnées publiques]
  R --> Q[Consulter ses rapports de qualité]
  O[Exploitant local] --> CLI[Créer un compte privilégié via la CLI]
```

## Déploiement et frontières de confiance

```mermaid
flowchart LR
  B[Navigateur] -->|HTTP sur 127.0.0.1:8080| N
  subgraph Gateway[Réseau Compose gateway]
    N[Nginx et fichiers Angular] --> A[FastAPI]
  end
  subgraph Prive[Réseau Compose private]
    A --> PG[(PostgreSQL)]
  end
  PG --> V[(Volume par instance)]
  O[Opérateur local] -->|Compose exec| A
```

## Composants et modèle applicatif

```mermaid
classDiagram
  class Database {
    bind_mode(mode)
  }
  class Installation
  class Account
  class WebSession
  class DatasetImport
  class Book
  class QualityReport
  Database --> Installation
  Account "1" --> "0..*" WebSession
  Account "0..1" --> "0..*" DatasetImport
  DatasetImport "1" --> "0..*" Book
  DatasetImport --> QualityReport
```

## Chaîne expérimentale prévue

```mermaid
flowchart LR
  P[Corpus autorisé et consentement] --> A[Annotation pilote et adjudication]
  A --> V[Données versionnées et partitions groupées]
  V --> M[Apprentissage des baselines et modèles candidats]
  M --> E[Évaluation tenue à part, calibration et biais]
  E --> R[Artefacts, métriques et rapport reproductible]
```
