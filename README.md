
# NeuroLex RAG

## Présentation du projet

NeuroLex RAG est une application locale de questions-réponses basée sur une architecture RAG (*Retrieval-Augmented Generation*).

Le projet porte sur la **santé mentale et le bien-être psychologique des sportifs**, notamment dans le contexte du sport de haut niveau.

Son objectif est de permettre à un utilisateur de poser des questions en langage naturel et d'obtenir des réponses construites à partir d'un corpus documentaire spécialisé, avec indication des sources utilisées.

Ce projet a été réalisé dans le cadre du Master 1 Informatique – Ingénierie des données de l'Université Paris 8.

## Objectifs

- Constituer un corpus documentaire sur la santé mentale et le sport.
- Extraire et nettoyer des documents de différents formats.
- Découper les textes en passages exploitables.
- Comparer plusieurs modèles d'embeddings et tailles de passages.
- Indexer les passages dans une base vectorielle.
- Développer une API REST de recherche et de génération de réponses.
- Proposer une interface web interactive.
- Visualiser les caractéristiques du corpus.
- Évaluer la recherche documentaire et tester l'application.

## 1. Corpus documentaire

Le corpus comprend **28 documents** portant notamment sur :

- La définition de la santé mentale.
- Les effets de l'activité physique sur le bien-être psychologique.
- Les troubles psychologiques chez les sportifs de haut niveau.
- La pression de la performance et les situations d'échec.
- Les blessures, la récupération et la prévention.
- Les recommandations d'organismes de santé et d'institutions sportives.

Les formats pris en charge sont :

| Format | Extension |
|---|---|
| Documents PDF | `.pdf` |
| Pages web enregistrées | `.html` |
| Documents Word | `.docx` |
| Fichiers texte | `.txt` |

Les documents originaux sont placés dans `data/raw/`.

## 2. Prétraitement des documents

Le traitement documentaire comprend :

1. L'extraction du contenu des fichiers.
2. Le nettoyage et la normalisation du texte.
3. La conservation des métadonnées disponibles.
4. L'enregistrement des documents traités au format JSON.

Les métadonnées permettent notamment de conserver le nom du document source et, lorsqu'elle est disponible, la page d'origine.

Les principaux fichiers utilisés sont :

- `src/parsers.py`
- `src/cleaning.py`
- `src/pipeline.py`

## 3. Découpage et embeddings

Les documents nettoyés sont divisés en passages, également appelés *chunks*.

Plusieurs configurations ont été expérimentées afin de comparer la qualité de la recherche documentaire.

Deux modèles d'embeddings multilingues ont été étudiés :

- `paraphrase-multilingual-MiniLM-L12-v2`
- `intfloat/multilingual-e5-small`

Des tailles de passages différentes ont également été comparées.

### Configuration retenue

| Paramètre | Valeur |
|---|---|
| Modèle | `intfloat/multilingual-e5-small` |
| Taille d'un passage | 150 mots |
| Chevauchement | 30 mots |
| Dimension des vecteurs | 384 |
| Nombre total de passages | 1 225 |

Le chevauchement permet de préserver une partie du contexte entre deux passages successifs.

Le modèle E5 utilise les préfixes `query:` pour les questions et `passage:` pour les documents.

### Résultats de l'évaluation de la recherche

Une évaluation documentaire a été réalisée sur dix questions de référence.

| Indicateur | Résultat |
|---|---|
| Hit@1 | 60 % |
| Hit@3 | 80 % |
| Hit@5 | 90 % |
| MRR | 0,71 |

Ces résultats concernent la capacité du modèle à retrouver les documents attendus. Ils ne mesurent pas directement l'exactitude des réponses générées par le LLM.

Les fichiers associés sont :

- `src/chunking.py`
- `src/embeddings.py`
- `data/embeddings/comparison_words.json`

## 4. Indexation vectorielle

Les passages sont stockés dans une base vectorielle locale **ChromaDB**.

Chaque passage est associé à un identifiant, un vecteur numérique, son texte et ses métadonnées documentaires.

Lorsqu'un utilisateur pose une question :

1. La question est transformée en vecteur.
2. ChromaDB recherche les passages les plus proches.
3. Les résultats sont classés selon leur similarité.
4. Les passages pertinents sont transmis au système de génération.

La configuration actuelle contient 1 225 passages indexés.

Fichier principal : `src/vector_store.py`.

## 5. Génération des réponses avec RAG

NeuroLex utilise un modèle de langage exécuté localement avec **Ollama**.

Modèle utilisé :

`qwen2.5:3b`

Le fonctionnement du RAG repose sur les étapes suivantes :

1. L'utilisateur pose une question.
2. Le modèle d'embeddings représente cette question sous forme vectorielle.
3. ChromaDB recherche les passages pertinents.
4. Un prompt rassemble la question et les passages retrouvés.
5. Le modèle de langage produit une réponse à partir de ce contexte.
6. L'application présente la réponse et les sources associées.

Le système prévoit également un mécanisme d'abstention lorsque les documents ne permettent pas de répondre suffisamment à une question.

Fichier principal : `src/rag.py`.

## 6. API REST

Une API REST locale est développée avec **FastAPI**.

Elle permet d'interagir avec les différentes fonctionnalités du projet.

### Endpoints disponibles

| Méthode | Endpoint | Fonction |
|---|---|---|
| GET | `/health` | Vérifier le service et le nombre de passages indexés |
| POST | `/index` | Indexer le corpus |
| POST | `/search` | Rechercher les passages pertinents |
| POST | `/chat` | Générer une réponse avec le RAG |

### Démarrer l'API

Depuis la racine du projet, avec l'environnement virtuel activé :

```bash
python -m uvicorn src.api:app --log-level info
```

L'API est accessible sur :

http://127.0.0.1:8000

La documentation interactive FastAPI est accessible sur :

http://127.0.0.1:8000/docs

### Exemple de recherche

```bash
curl -X POST http://127.0.0.1:8000/search \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Quels sont les bienfaits du sport sur la santé mentale ?",
    "k": 5
  }'
```

## 7. Interface utilisateur

L'interface web est développée avec **Streamlit**.

Elle propose :

- Une zone permettant de poser des questions.
- L'affichage des réponses générées.
- La consultation des passages et sources retrouvés.
- Un réglage du nombre de passages recherchés.
- Un historique temporaire des échanges.

### Démarrer Streamlit

```bash
python -m streamlit run app.py
```

L'application est généralement accessible sur :

http://localhost:8501

Une seconde page, intitulée **Analyse**, permet d'explorer les données du corpus.

## 8. Visualisation des données

La partie analytique utilise notamment **Pandas et Plotly**.

Trois visualisations sont proposées :

1. La répartition des documents selon leur format.
2. Les mots-clés les plus fréquents dans le corpus.
3. La distribution des longueurs des passages.

Ces visualisations permettent de mieux comprendre la composition du corpus et les résultats du prétraitement.

Fichiers :

- `src/analytics.py`
- `pages/1_Analyse.py`

## 9. Installation

### Prérequis

- Python et pip.
- Un environnement virtuel Python.
- Ollama installé localement.
- Les documents nécessaires au corpus.

La compatibilité de certaines bibliothèques doit être vérifiée selon la version de Python utilisée.

### Cloner le projet

```bash
git clone https://github.com/immiglitch/neurolex-rag.git
cd neurolex-rag
```

### Créer un environnement virtuel

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Installer les dépendances

```bash
python -m pip install -r requirements.txt
```

### Préparer Ollama

Télécharger le modèle local :

```bash
ollama pull qwen2.5:3b
```

Vérifier que le service Ollama est accessible, puis démarrer l'API et Streamlit dans deux terminaux distincts.

### Préparer l'index

Les documents originaux doivent être placés dans `data/raw/`.

L'API propose l'endpoint `/index` pour construire l'index vectoriel à partir des documents préparés.

Les fichiers générés, notamment les embeddings et la base ChromaDB, ne sont pas inclus dans le dépôt Git lorsqu'ils sont exclus par `.gitignore`.

Ils doivent donc être reconstruits dans un nouvel environnement.

## 10. Tests et évaluation

Des tests automatiques sont réalisés avec **pytest**.

### Tests unitaires

| Composant | Tests réussis |
|---|---|
| Nettoyage | 6/6 |
| RAG | 2/2 |
| Analyse | 1/1 |
| Total | 9/9 |

Commande pour exécuter les tests :

```bash
python -m pytest tests/ -v
```

### Questions de validation

Un ensemble de dix questions a été constitué afin de vérifier :

- La pertinence des documents retrouvés.
- La présence des sources attendues.
- La qualité des réponses.
- La cohérence entre les réponses et le corpus.

Fichiers :

- `data/validation_questions.json`
- `scripts/evaluate_rag.py`

Commande :

```bash
python -u scripts/evaluate_rag.py \
  --questions data/validation_questions.json
```

Les résultats sont enregistrés dans :

`data/evaluation_recette.csv`

### État de la validation de bout en bout

Les tests unitaires ont réussi, mais la dernière exécution de l'évaluation des dix questions a rencontré des erreurs HTTP 500 sur `/search`.

Le diagnostic a mis en évidence une erreur de type `TimeoutError` pendant l'import de la bibliothèque `transformers` dans l'environnement Python 3.14 utilisé lors des essais.

La qualité des réponses générées sur les dix questions reste donc à valider après résolution du problème.

## 11. Organisation du projet

```text
neurolex-rag/
├── app.py
├── pages/
│   └── 1_Analyse.py
├── src/
│   ├── parsers.py
│   ├── cleaning.py
│   ├── pipeline.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── rag.py
│   ├── api.py
│   └── analytics.py
├── scripts/
│   └── evaluate_rag.py
├── tests/
│   ├── test_cleaning.py
│   ├── test_analytics.py
│   └── test_rag.py
├── data/
│   ├── raw/
│   ├── processed/
│   ├── chunks/
│   ├── embeddings/
│   ├── chroma/
│   └── validation_questions.json
├── docs/
│   └── questions_validation_neurolex.md
├── requirements.txt
├── .gitignore
└── README.md
```

Les répertoires de données générées peuvent être absents après un clonage et nécessiter une exécution de la chaîne de traitement.

## 12. Limites et améliorations possibles

Plusieurs limites ont été identifiées :

- Le fonctionnement dépend des documents présents dans le corpus.
- Certains PDF peuvent produire des textes mal structurés lors de l'extraction.
- Les réponses générées peuvent être incomplètes ou incorrectes.
- Le fonctionnement local dépend des ressources disponibles sur la machine.
- Le chargement des bibliothèques de modèles peut être lent ou rencontrer des problèmes de compatibilité.
- La qualité des réponses doit être vérifiée par une évaluation humaine.

Améliorations envisageables :

- Stabiliser l'environnement Python et les dépendances.
- Finaliser l'évaluation des dix questions.
- Améliorer la sélection des passages pertinents.
- Ajouter des tests d'intégration pour les endpoints de l'API.
- Optimiser les performances du modèle local.
- Améliorer la présentation des références documentaires.

## 13. Conclusion

NeuroLex RAG met en application les principales étapes d'un système de recherche documentaire augmenté par génération :

**Collecte → Extraction → Nettoyage → Chunking → Embeddings → Indexation → Recherche → Génération → Visualisation → Évaluation**

Le projet permet d'expérimenter plusieurs méthodes de représentation des documents, de comparer leur pertinence et de construire une application locale utilisant des sources documentaires spécialisées.

Les résultats de recherche sont encourageants, même si la validation complète des réponses générées nécessite encore de résoudre le problème d'exécution rencontré dans l'environnement local.

---

**Projet universitaire — Master 1 Informatique, Université Paris 8**

**Dépôt GitHub :** https://github.com/immiglitch/neurolex-rag
