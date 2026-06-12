"""
DataViz Explorer — Application Streamlit de visualisation de données
Auteur : généré via Claude (Anthropic)
Description : Application interactive d'analyse et visualisation de fichiers CSV/Excel
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import io

# ─────────────────────────────────────────────
# CONFIGURATION DE LA PAGE
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="DataViz Explorer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CSS PERSONNALISÉ — design moderne et épuré
# ─────────────────────────────────────────────

st.markdown("""
<style>
  /* Police et couleurs globales */
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap');

  html, body, [class*="css"] {
      font-family: 'Inter', sans-serif;
  }

  /* Fond principal */
  .stApp {
      background-color: #0f1117;
      color: #e8eaf0;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
      background-color: #161b27;
      border-right: 1px solid #252d3d;
  }
  [data-testid="stSidebar"] * {
      color: #c9cfe0 !important;
  }

  /* Titre principal */
  .main-title {
      font-family: 'Space Grotesk', sans-serif;
      font-size: 2.2rem;
      font-weight: 700;
      background: linear-gradient(135deg, #6c8ef7 0%, #a78bfa 60%, #f472b6 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
      margin-bottom: 0.2rem;
  }

  .main-subtitle {
      color: #6b7280;
      font-size: 0.95rem;
      margin-bottom: 1.5rem;
  }

  /* Cartes de métriques */
  .metric-card {
      background: linear-gradient(135deg, #1a2035 0%, #1e2640 100%);
      border: 1px solid #2a3350;
      border-radius: 12px;
      padding: 1.1rem 1.3rem;
      margin-bottom: 0.8rem;
  }

  .metric-label {
      font-size: 0.78rem;
      color: #6b7280;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      font-weight: 500;
  }

  .metric-value {
      font-size: 1.6rem;
      font-weight: 700;
      color: #a5b4fc;
      font-family: 'Space Grotesk', sans-serif;
  }

  /* Badge de type de variable */
  .badge-quant {
      background: #1e3a5f;
      color: #60a5fa;
      border: 1px solid #2563eb44;
      padding: 2px 9px;
      border-radius: 20px;
      font-size: 0.72rem;
      font-weight: 600;
  }
  .badge-qual {
      background: #1e3d2f;
      color: #34d399;
      border: 1px solid #10b98144;
      padding: 2px 9px;
      border-radius: 20px;
      font-size: 0.72rem;
      font-weight: 600;
  }
  .badge-temp {
      background: #3d2c1e;
      color: #fb923c;
      border: 1px solid #f9731644;
      padding: 2px 9px;
      border-radius: 20px;
      font-size: 0.72rem;
      font-weight: 600;
  }

  /* Section header */
  .section-header {
      font-family: 'Space Grotesk', sans-serif;
      font-size: 1.1rem;
      font-weight: 600;
      color: #c7d0e8;
      border-left: 3px solid #6c8ef7;
      padding-left: 0.7rem;
      margin: 1.2rem 0 0.8rem 0;
  }

  /* Tableau de données */
  .dataframe {
      background-color: #161b27 !important;
      color: #c9cfe0 !important;
  }

  /* Divider */
  hr {
      border-color: #252d3d;
      margin: 1.2rem 0;
  }

  /* Bouton upload zone */
  [data-testid="stFileUploader"] {
      border: 1.5px dashed #2a3a5a !important;
      border-radius: 10px !important;
      background: #131929 !important;
  }

  /* Selectbox & widgets */
  [data-testid="stSelectbox"] label,
  [data-testid="stMultiSelect"] label {
      font-size: 0.82rem !important;
      color: #8a95b0 !important;
      font-weight: 500 !important;
  }

  /* Alerte info */
  .stAlert {
      background: #1a2035 !important;
      border-color: #2a3a5a !important;
  }

  /* Chart title */
  .chart-title {
      font-family: 'Space Grotesk', sans-serif;
      font-size: 1.3rem;
      font-weight: 600;
      color: #dde2f0;
      margin-bottom: 0.3rem;
  }

  .chart-subtitle {
      font-size: 0.82rem;
      color: #6b7280;
      margin-bottom: 1rem;
  }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
#  FONCTIONS UTILITAIRES
# ═══════════════════════════════════════════════

@st.cache_data(show_spinner=False)
def load_data(file) -> pd.DataFrame:
    """
    Charge un fichier CSV ou Excel dans un DataFrame Pandas.
    Tente de convertir automatiquement les colonnes de type date.
    Retourne un DataFrame, ou lève une ValueError si le format est inconnu.
    """
    filename = file.name.lower()
    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(file, sep=None, engine="python")
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file)
        else:
            raise ValueError("Format non supporté. Veuillez importer un fichier .csv, .xlsx ou .xls.")
    except Exception as e:
        raise ValueError(f"Erreur de lecture du fichier : {e}")

    # Tentative de conversion automatique des colonnes datetime
    for col in df.columns:
        if df[col].dtype == object:
            try:
                converted = pd.to_datetime(df[col], infer_datetime_format=True, errors="raise")
                # N'accepte la conversion que si ≥80% des valeurs sont valides
                if converted.notna().mean() >= 0.8:
                    df[col] = converted
            except Exception:
                pass  # Ce n'est pas une date, on laisse tel quel

    return df


def detect_variable_type(series: pd.Series) -> str:
    """
    Détecte automatiquement le type d'une colonne :
    - 'temporelle'   → datetime
    - 'quantitative' → numérique (int / float)
    - 'qualitative'  → tout le reste (str, object, category)
    """
    if pd.api.types.is_datetime64_any_dtype(series):
        return "temporelle"
    if pd.api.types.is_numeric_dtype(series):
        return "quantitative"
    return "qualitative"


def build_type_table(df: pd.DataFrame) -> pd.DataFrame:
    """Construit le tableau récapitulatif des types détectés pour toutes les colonnes."""
    records = []
    for col in df.columns:
        vtype = detect_variable_type(df[col])
        null_count = int(df[col].isna().sum())
        records.append({
            "Colonne": col,
            "Type pandas": str(df[col].dtype),
            "Type détecté": vtype.capitalize(),
            "Valeurs nulles": null_count,
        })
    return pd.DataFrame(records)


def suggest_chart_type(x_col: str, y_col: str | None, df: pd.DataFrame) -> list[str]:
    """
    Propose automatiquement le(s) type(s) de graphique adapté(s)
    selon la nature des variables sélectionnées.
    """
    x_type = detect_variable_type(df[x_col])

    if y_col is None or y_col == "— Aucune —":
        # Une seule variable
        if x_type == "quantitative":
            return ["Histogramme", "Boxplot", "Violin"]
        if x_type == "qualitative":
            return ["Barres", "Camembert", "Treemap"]
        if x_type == "temporelle":
            return ["Ligne temporelle"]
        return ["Barres"]

    y_type = detect_variable_type(df[y_col])

    if x_type == "temporelle":
        return ["Ligne temporelle", "Aire"]
    if x_type == "quantitative" and y_type == "quantitative":
        return ["Nuage de points", "Ligne", "Densité 2D"]
    if x_type == "qualitative" and y_type == "quantitative":
        return ["Boxplot", "Violin", "Barres groupées"]
    if x_type == "quantitative" and y_type == "qualitative":
        return ["Boxplot", "Violin", "Barres groupées"]
    # Deux qualitatives
    return ["Barres groupées", "Heatmap de comptage"]


def generate_chart_title(x_col: str, y_col: str | None, chart_type: str) -> str:
    """
    Génère un titre dynamique et lisible pour le graphique
    en fonction des colonnes et du type choisi.
    """
    if y_col is None or y_col == "— Aucune —":
        titles = {
            "Histogramme":       f"Distribution de {x_col}",
            "Boxplot":           f"Dispersion de {x_col}",
            "Violin":            f"Distribution (violin) de {x_col}",
            "Barres":            f"Effectifs par {x_col}",
            "Camembert":         f"Répartition de {x_col}",
            "Treemap":           f"Treemap de {x_col}",
            "Ligne temporelle":  f"Évolution de {x_col} dans le temps",
        }
        return titles.get(chart_type, f"Analyse de {x_col}")

    titles = {
        "Nuage de points":   f"Relation entre {x_col} et {y_col}",
        "Ligne":             f"Évolution de {y_col} selon {x_col}",
        "Densité 2D":        f"Densité : {x_col} vs {y_col}",
        "Boxplot":           f"Distribution de {y_col} par {x_col}",
        "Violin":            f"Distribution (violin) de {y_col} par {x_col}",
        "Barres groupées":   f"{y_col} par {x_col}",
        "Ligne temporelle":  f"Évolution de {y_col} dans le temps",
        "Aire":              f"Évolution de {y_col} (aire) dans le temps",
        "Heatmap de comptage": f"Heatmap {x_col} × {y_col}",
    }
    return titles.get(chart_type, f"{x_col} vs {y_col}")


# ─── Palette Plotly cohérente avec le thème sombre ───────────────────────────
PLOTLY_TEMPLATE = "plotly_dark"
COLOR_SEQUENCE = ["#6c8ef7", "#a78bfa", "#f472b6", "#34d399", "#fb923c", "#60a5fa", "#f9a8d4"]


def build_chart(df: pd.DataFrame, x_col: str, y_col: str | None, chart_type: str) -> go.Figure:
    """
    Construit et retourne la figure Plotly adaptée au type de graphique demandé.
    Gère tous les cas de variables (quantitative, qualitative, temporelle).
    """
    y = y_col if (y_col and y_col != "— Aucune —") else None

    # ── Histogramme ──────────────────────────────────────────────────────────
    if chart_type == "Histogramme":
        fig = px.histogram(
            df, x=x_col,
            nbins=min(50, max(10, len(df) // 5)),
            color_discrete_sequence=[COLOR_SEQUENCE[0]],
            template=PLOTLY_TEMPLATE,
            marginal="rug",
            opacity=0.85,
        )
        fig.update_traces(marker_line_width=0.4, marker_line_color="#0f1117")

    # ── Boxplot ───────────────────────────────────────────────────────────────
    elif chart_type == "Boxplot":
        fig = px.box(
            df, x=x_col if y else None, y=y if y else x_col,
            color=x_col if y and detect_variable_type(df[x_col]) == "qualitative" else None,
            color_discrete_sequence=COLOR_SEQUENCE,
            template=PLOTLY_TEMPLATE,
            points="outliers",
        )

    # ── Violin ────────────────────────────────────────────────────────────────
    elif chart_type == "Violin":
        fig = px.violin(
            df, x=x_col if y else None, y=y if y else x_col,
            color=x_col if y and detect_variable_type(df[x_col]) == "qualitative" else None,
            color_discrete_sequence=COLOR_SEQUENCE,
            template=PLOTLY_TEMPLATE,
            box=True, points="outliers",
        )

    # ── Barres ────────────────────────────────────────────────────────────────
    elif chart_type == "Barres":
        counts = df[x_col].value_counts().reset_index()
        counts.columns = [x_col, "Effectif"]
        fig = px.bar(
            counts, x=x_col, y="Effectif",
            color="Effectif",
            color_continuous_scale="Blues",
            template=PLOTLY_TEMPLATE,
            text="Effectif",
        )
        fig.update_traces(textposition="outside")

    # ── Barres groupées ───────────────────────────────────────────────────────
    elif chart_type == "Barres groupées":
        if y and detect_variable_type(df[y]) == "quantitative":
            agg = df.groupby(x_col)[y].mean().reset_index()
            fig = px.bar(
                agg, x=x_col, y=y,
                color=x_col,
                color_discrete_sequence=COLOR_SEQUENCE,
                template=PLOTLY_TEMPLATE,
                text_auto=".2f",
            )
        else:
            ct = pd.crosstab(df[x_col], df[y]).reset_index().melt(id_vars=x_col)
            fig = px.bar(
                ct, x=x_col, y="value", color=y,
                barmode="group",
                color_discrete_sequence=COLOR_SEQUENCE,
                template=PLOTLY_TEMPLATE,
            )

    # ── Camembert ─────────────────────────────────────────────────────────────
    elif chart_type == "Camembert":
        counts = df[x_col].value_counts().reset_index()
        counts.columns = [x_col, "Effectif"]
        fig = px.pie(
            counts, names=x_col, values="Effectif",
            color_discrete_sequence=COLOR_SEQUENCE,
            template=PLOTLY_TEMPLATE,
            hole=0.35,
        )

    # ── Treemap ───────────────────────────────────────────────────────────────
    elif chart_type == "Treemap":
        counts = df[x_col].value_counts().reset_index()
        counts.columns = [x_col, "Effectif"]
        fig = px.treemap(
            counts, path=[x_col], values="Effectif",
            color="Effectif", color_continuous_scale="Blues",
            template=PLOTLY_TEMPLATE,
        )

    # ── Nuage de points ───────────────────────────────────────────────────────
    elif chart_type == "Nuage de points":
        fig = px.scatter(
            df, x=x_col, y=y,
            color_discrete_sequence=[COLOR_SEQUENCE[0]],
            template=PLOTLY_TEMPLATE,
            trendline="ols",
            trendline_color_override="#f472b6",
            opacity=0.75,
        )

    # ── Ligne ─────────────────────────────────────────────────────────────────
    elif chart_type == "Ligne":
        fig = px.line(
            df.sort_values(x_col), x=x_col, y=y,
            color_discrete_sequence=[COLOR_SEQUENCE[0]],
            template=PLOTLY_TEMPLATE,
            markers=True,
        )

    # ── Densité 2D ────────────────────────────────────────────────────────────
    elif chart_type == "Densité 2D":
        fig = px.density_contour(
            df, x=x_col, y=y,
            template=PLOTLY_TEMPLATE,
            color_discrete_sequence=COLOR_SEQUENCE,
        )
        fig.update_traces(contours_coloring="fill", colorscale="Blues")

    # ── Ligne temporelle ──────────────────────────────────────────────────────
    elif chart_type == "Ligne temporelle":
        temp_col = x_col
        val_col = y
        if val_col and detect_variable_type(df[val_col]) == "quantitative":
            agg = df.groupby(temp_col)[val_col].sum().reset_index()
            fig = px.line(
                agg, x=temp_col, y=val_col,
                color_discrete_sequence=[COLOR_SEQUENCE[0]],
                template=PLOTLY_TEMPLATE,
                markers=True,
            )
        else:
            # Pas de Y → compter les occurrences par période
            agg = df.groupby(temp_col).size().reset_index(name="Nombre")
            fig = px.line(
                agg, x=temp_col, y="Nombre",
                color_discrete_sequence=[COLOR_SEQUENCE[0]],
                template=PLOTLY_TEMPLATE,
                markers=True,
            )

    # ── Aire ──────────────────────────────────────────────────────────────────
    elif chart_type == "Aire":
        temp_col = x_col
        val_col = y
        if val_col:
            agg = df.groupby(temp_col)[val_col].sum().reset_index()
        else:
            agg = df.groupby(temp_col).size().reset_index(name="Nombre")
            val_col = "Nombre"
        fig = px.area(
            agg, x=temp_col, y=val_col,
            color_discrete_sequence=[COLOR_SEQUENCE[0]],
            template=PLOTLY_TEMPLATE,
        )

    # ── Heatmap de comptage ───────────────────────────────────────────────────
    elif chart_type == "Heatmap de comptage":
        ct = pd.crosstab(df[x_col], df[y] if y else df[x_col])
        fig = px.imshow(
            ct,
            color_continuous_scale="Blues",
            template=PLOTLY_TEMPLATE,
            text_auto=True,
        )

    else:
        # Fallback
        fig = px.scatter(df, x=x_col, y=y, template=PLOTLY_TEMPLATE)

    # Mise en forme commune
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,17,23,0.6)",
        font=dict(family="Inter", color="#c9cfe0"),
        margin=dict(t=30, b=40, l=40, r=20),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#2a3350"),
        xaxis=dict(gridcolor="#1e2640", zeroline=False),
        yaxis=dict(gridcolor="#1e2640", zeroline=False),
    )
    return fig


def compute_statistics(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Calcule les statistiques descriptives pour une colonne quantitative."""
    s = df[col].dropna()
    stats = {
        "Métrique": ["Moyenne", "Médiane", "Minimum", "Maximum", "Écart-type", "Valeurs manquantes"],
        "Valeur": [
            f"{s.mean():.4f}",
            f"{s.median():.4f}",
            f"{s.min():.4f}",
            f"{s.max():.4f}",
            f"{s.std():.4f}",
            str(int(df[col].isna().sum())),
        ],
    }
    return pd.DataFrame(stats)


# ═══════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════

with st.sidebar:
    st.markdown("## 📊 DataViz Explorer")
    st.markdown("<hr/>", unsafe_allow_html=True)

    # ── Upload fichier ──────────────────────────────────────────────────────
    st.markdown("#### 📁 Importer un fichier")
    uploaded_file = st.file_uploader(
        label="CSV ou Excel (.csv, .xlsx, .xls)",
        type=["csv", "xlsx", "xls"],
        help="Taille maximale recommandée : 50 Mo",
    )

    df = None
    if uploaded_file is not None:
        try:
            with st.spinner("Chargement des données…"):
                df = load_data(uploaded_file)
            st.success(f"✅ Fichier chargé : **{uploaded_file.name}**")
        except ValueError as e:
            st.error(str(e))
            df = None

    if df is not None:
        st.markdown("<hr/>", unsafe_allow_html=True)

        # ── Infos dataset ───────────────────────────────────────────────────
        st.markdown("#### 🗂 Informations")
        col1, col2 = st.columns(2)
        col1.metric("Lignes", f"{len(df):,}")
        col2.metric("Colonnes", f"{len(df.columns)}")

        # ── Types détectés ──────────────────────────────────────────────────
        type_df = build_type_table(df)
        quant_cols = type_df[type_df["Type détecté"] == "Quantitative"]["Colonne"].tolist()
        qual_cols  = type_df[type_df["Type détecté"] == "Qualitative"]["Colonne"].tolist()
        temp_cols  = type_df[type_df["Type détecté"] == "Temporelle"]["Colonne"].tolist()

        st.markdown(
            f"🔵 **Quantitatives** : {len(quant_cols)}  "
            f"🟢 **Qualitatives** : {len(qual_cols)}  "
            f"🟠 **Temporelles** : {len(temp_cols)}"
        )

        st.markdown("<hr/>", unsafe_allow_html=True)

        # ── Sélection des variables ─────────────────────────────────────────
        st.markdown("#### 🎛 Variables & graphique")
        all_cols = df.columns.tolist()

        x_col = st.selectbox("Variable X (axe principal)", all_cols, key="x_col")
        y_options = ["— Aucune —"] + [c for c in all_cols if c != x_col]
        y_col = st.selectbox("Variable Y (optionnelle)", y_options, key="y_col")
        y_col_val = None if y_col == "— Aucune —" else y_col

        # Suggestions automatiques
        suggested = suggest_chart_type(x_col, y_col_val, df)
        chart_type = st.selectbox(
            "Type de graphique",
            suggested,
            key="chart_type",
            help="Suggestions basées sur les types des variables sélectionnées",
        )

        st.markdown("<hr/>", unsafe_allow_html=True)

        # ── Filtre qualitative ──────────────────────────────────────────────
        st.markdown("#### 🔍 Filtres")
        filter_col = st.selectbox(
            "Filtrer sur une variable qualitative",
            ["— Aucun —"] + qual_cols,
            key="filter_col",
        )
        filter_vals = None
        if filter_col != "— Aucun —":
            unique_vals = sorted(df[filter_col].dropna().unique().tolist())
            filter_vals = st.multiselect(
                f"Valeurs de « {filter_col} »",
                unique_vals,
                default=unique_vals[:min(5, len(unique_vals))],
            )


# ═══════════════════════════════════════════════
#  ZONE PRINCIPALE
# ═══════════════════════════════════════════════

st.markdown('<p class="main-title">DataViz Explorer</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="main-subtitle">Importez un fichier CSV ou Excel et explorez vos données en quelques clics.</p>',
    unsafe_allow_html=True,
)

if df is None:
    # ── État vide : écran d'accueil ─────────────────────────────────────────
    st.markdown("---")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class="metric-card">
          <div class="metric-label">Formats supportés</div>
          <div class="metric-value">CSV · XLSX</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="metric-card">
          <div class="metric-label">Types de graphiques</div>
          <div class="metric-value">10+</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class="metric-card">
          <div class="metric-label">Détection auto</div>
          <div class="metric-value">Quant · Qual · Temp</div>
        </div>""", unsafe_allow_html=True)

    st.info("👈 Importez un fichier depuis la barre latérale pour commencer l'analyse.")
    st.stop()


# ── Application du filtre ───────────────────────────────────────────────────
df_filtered = df.copy()
if filter_col != "— Aucun —" and filter_vals:
    df_filtered = df_filtered[df_filtered[filter_col].isin(filter_vals)]

if df_filtered.empty:
    st.warning("⚠️ Le filtre appliqué ne retourne aucune ligne. Ajustez les valeurs sélectionnées.")
    st.stop()


# ── Onglets principaux ──────────────────────────────────────────────────────
tab_viz, tab_data, tab_stats, tab_types = st.tabs([
    "📈 Visualisation",
    "🗃 Aperçu des données",
    "📐 Statistiques",
    "🏷 Types de colonnes",
])


# ════════════════════════════════════════════════
#  ONGLET 1 : VISUALISATION
# ════════════════════════════════════════════════

with tab_viz:
    title = generate_chart_title(x_col, y_col_val, chart_type)
    x_type = detect_variable_type(df[x_col])
    y_type = detect_variable_type(df[y_col_val]) if y_col_val else None

    st.markdown(f'<p class="chart-title">{title}</p>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="chart-subtitle">'
        f'<b>X</b> : {x_col} <span class="badge-{"quant" if x_type == "quantitative" else "qual" if x_type == "qualitative" else "temp"}">{x_type}</span>'
        + (f' &nbsp;|&nbsp; <b>Y</b> : {y_col_val} <span class="badge-{"quant" if y_type == "quantitative" else "qual" if y_type == "qualitative" else "temp"}">{y_type}</span>' if y_col_val else "")
        + f' &nbsp;|&nbsp; {len(df_filtered):,} observations'
        + ("" if filter_col == "— Aucun —" else f' (filtré sur {filter_col})')
        + '</p>',
        unsafe_allow_html=True,
    )

    try:
        fig = build_chart(df_filtered, x_col, y_col_val, chart_type)
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Impossible de générer le graphique : {e}")


# ════════════════════════════════════════════════
#  ONGLET 2 : APERÇU DES DONNÉES
# ════════════════════════════════════════════════

with tab_data:
    st.markdown('<p class="section-header">Aperçu — 10 premières lignes</p>', unsafe_allow_html=True)
    st.dataframe(
        df_filtered.head(10),
        use_container_width=True,
        height=320,
    )

    st.markdown('<p class="section-header">Valeurs manquantes par colonne</p>', unsafe_allow_html=True)
    null_counts = df_filtered.isna().sum().reset_index()
    null_counts.columns = ["Colonne", "Valeurs nulles"]
    null_counts["% manquant"] = (null_counts["Valeurs nulles"] / len(df_filtered) * 100).round(2).astype(str) + " %"
    null_counts = null_counts[null_counts["Valeurs nulles"] > 0]

    if null_counts.empty:
        st.success("✅ Aucune valeur manquante dans ce dataset.")
    else:
        st.dataframe(null_counts, use_container_width=True)

        # Graphique des valeurs manquantes
        fig_null = px.bar(
            null_counts, x="Colonne", y="Valeurs nulles",
            color="Valeurs nulles", color_continuous_scale="Reds",
            template=PLOTLY_TEMPLATE,
            text="Valeurs nulles",
        )
        fig_null.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(15,17,23,0.6)",
            height=300, margin=dict(t=10, b=30),
            font=dict(color="#c9cfe0"),
        )
        st.plotly_chart(fig_null, use_container_width=True)


# ════════════════════════════════════════════════
#  ONGLET 3 : STATISTIQUES
# ════════════════════════════════════════════════

with tab_stats:
    st.markdown('<p class="section-header">Statistiques descriptives — Variables quantitatives</p>', unsafe_allow_html=True)

    quant_in_df = [c for c in df_filtered.columns if detect_variable_type(df_filtered[c]) == "quantitative"]

    if not quant_in_df:
        st.info("Aucune variable quantitative détectée dans ce dataset.")
    else:
        selected_stat_col = st.selectbox("Choisir une variable", quant_in_df, key="stat_col")

        c_stat, c_dist = st.columns([1, 2])

        with c_stat:
            stats_df = compute_statistics(df_filtered, selected_stat_col)
            st.dataframe(stats_df, use_container_width=True, hide_index=True)

        with c_dist:
            fig_hist = px.histogram(
                df_filtered, x=selected_stat_col,
                color_discrete_sequence=[COLOR_SEQUENCE[0]],
                template=PLOTLY_TEMPLATE,
                nbins=min(40, max(10, len(df_filtered) // 5)),
                marginal="box",
                opacity=0.85,
            )
            fig_hist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15,17,23,0.6)",
                height=300,
                margin=dict(t=10, b=30),
                font=dict(color="#c9cfe0"),
            )
            st.plotly_chart(fig_hist, use_container_width=True)

        # Tableau synthèse de toutes les quantitatives
        st.markdown('<p class="section-header">Résumé global (describe)</p>', unsafe_allow_html=True)
        st.dataframe(
            df_filtered[quant_in_df].describe().T.round(4),
            use_container_width=True,
        )


# ════════════════════════════════════════════════
#  ONGLET 4 : TYPES DE COLONNES
# ════════════════════════════════════════════════

with tab_types:
    st.markdown('<p class="section-header">Tableau récapitulatif des types détectés</p>', unsafe_allow_html=True)

    type_display = build_type_table(df)

    def color_type(val):
        colors = {
            "Quantitative": "color: #60a5fa; font-weight:600",
            "Qualitative":  "color: #34d399; font-weight:600",
            "Temporelle":   "color: #fb923c; font-weight:600",
        }
        return colors.get(val, "")

    styled = type_display.style.applymap(color_type, subset=["Type détecté"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    # Graphique camembert des proportions de types
    type_counts = type_display["Type détecté"].value_counts().reset_index()
    type_counts.columns = ["Type", "Nombre"]
    fig_types = px.pie(
        type_counts, names="Type", values="Nombre",
        color_discrete_map={
            "Quantitative": "#60a5fa",
            "Qualitative":  "#34d399",
            "Temporelle":   "#fb923c",
        },
        template=PLOTLY_TEMPLATE,
        hole=0.4,
    )
    fig_types.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(t=20, b=10),
        font=dict(color="#c9cfe0"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_types, use_container_width=True)
