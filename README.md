# 📊 DataViz Explorer — Documentation

Application Streamlit interactive pour l'analyse et la visualisation automatique de données CSV/Excel.

---

## 🚀 Lancement rapide

### 1. Prérequis

- Python 3.10 ou supérieur
- pip (gestionnaire de paquets Python)

### 2. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 3. Lancement

```bash
streamlit run app.py
```

L'application s'ouvre automatiquement dans votre navigateur à l'adresse : `http://localhost:8501`

---

## 📁 Structure du projet

```
dataviz-explorer/
│
├── app.py                  # Application principale (unique fichier source)
├── requirements.txt        # Dépendances Python
├── README.md               # Ce fichier
│
├── sample_ventes.csv       # Dataset de test : ventes par produit/ville/date
└── sample_rh.csv           # Dataset de test : ressources humaines
```

---

## 🏗 Architecture du code (`app.py`)

Le fichier est organisé en sections clairement délimitées :

| Section | Rôle |
|---|---|
| **Configuration** | `st.set_page_config` — titre, layout, icône |
| **CSS** | `st.markdown(...)` — thème sombre, typographie, badges |
| **`load_data()`** | Chargement CSV/Excel + conversion auto des dates (cache Streamlit) |
| **`detect_variable_type()`** | Retourne `"quantitative"`, `"qualitative"` ou `"temporelle"` |
| **`build_type_table()`** | DataFrame récapitulatif des types + valeurs nulles |
| **`suggest_chart_type()`** | Logique de recommandation automatique du graphique |
| **`generate_chart_title()`** | Titre dynamique selon les variables et le graphique |
| **`build_chart()`** | Factory de figures Plotly (10 types de graphiques) |
| **`compute_statistics()`** | Stats descriptives (moyenne, médiane, min, max, écart-type) |
| **SIDEBAR** | Upload, infos dataset, sélecteurs, filtres |
| **ONGLET Visualisation** | Affichage du graphique principal |
| **ONGLET Aperçu** | 10 premières lignes + valeurs manquantes |
| **ONGLET Statistiques** | Stats par variable quantitative + describe global |
| **ONGLET Types** | Tableau et camembert des types détectés |

---

## 🗂 Datasets de test inclus

### `sample_ventes.csv`
- **50 lignes**, 7 colonnes
- Colonnes : `date` (temporelle), `produit`, `ville` (qualitatives), `ventes`, `quantite`, `prix_unitaire`, `satisfaction` (quantitatives)
- **Graphiques recommandés** : Ligne temporelle (date × ventes), Boxplot (ville × ventes), Nuage de points (prix × satisfaction)

### `sample_rh.csv`
- **50 lignes**, 11 colonnes
- Colonnes : `age`, `salaire`, `experience`, `note_perf`, `anciennete` (quantitatives), `departement`, `ville`, `genre`, `niveau_etude` (qualitatives)
- **Graphiques recommandés** : Nuage de points (experience × salaire), Boxplot (departement × salaire), Histogramme (age), Barres (departement)

---

## 📈 Logique de visualisation automatique

| Variables sélectionnées | Graphiques proposés |
|---|---|
| 1 variable **quantitative** | Histogramme, Boxplot, Violin |
| 1 variable **qualitative** | Barres, Camembert, Treemap |
| 1 variable **temporelle** | Ligne temporelle |
| Quant × Quant | Nuage de points, Ligne, Densité 2D |
| Qual × Quant | Boxplot, Violin, Barres groupées |
| Temporelle × Quant | Ligne temporelle, Aire |
| Qual × Qual | Barres groupées, Heatmap de comptage |

---

## 🔧 Améliorations possibles (version avancée)

1. **Export** — Bouton de téléchargement du dataset filtré en CSV + export du graphique en PNG/SVG
2. **Corrélations** — Matrice de corrélation interactive pour toutes les variables quantitatives
3. **Clustering** — Visualisation K-Means ou DBSCAN directement dans l'interface
4. **Multi-graphiques** — Dashboard avec plusieurs graphiques affichés simultanément
5. **Rapport PDF** — Génération automatique d'un rapport PDF avec tous les graphiques et stats
6. **Connexion base de données** — Support SQLite/PostgreSQL via `sqlalchemy`
7. **Carte géographique** — Détection des colonnes de latitude/longitude et affichage Plotly Mapbox
8. **Prévisions** — Intégration Prophet ou statsmodels pour les séries temporelles
9. **Annotations** — Permettre à l'utilisateur d'ajouter des annotations sur les graphiques
10. **Authentification** — Ajout d'un login simple via `streamlit-authenticator`
