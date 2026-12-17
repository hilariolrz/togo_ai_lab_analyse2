# -*- coding: utf-8 -*-
"""Pilotage des services publics numériques (version simplifiée et commentée).
Pour lancer l'app : streamlit run app.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# 1. CONFIGURATION GÉNÉRALE ET CHEMINS
# ==============================================================================
# Chemins des dossiers de données (relatifs au fichier app.py)
ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "sorties" / "reporting"
ANALYSES = ROOT / "sorties" / "analyses"

# Titre de l'onglet navigateur et mise en page large
st.set_page_config(page_title="Services publics numériques", page_icon="", layout="wide")

# Palette de couleurs du dashboard (tu peux les changer ici)
BLEU, VERT, OR, GRIS = "#2F6690", "#3A9D9A", "#E6A23C", "#17324D"

# Petite fonction utile pour convertir "true", "1" ou "oui" en booléen Python
est_vrai = lambda s: s.astype(str).str.lower().isin(["true", "1", "oui"])


@st.cache_data(show_spinner=False)
def charger_csv(dossier: Path, nom: str, dates: list[str] = ()) -> pd.DataFrame:
    """Charge un CSV séparé par ';' et convertit les colonnes de dates si elles existent.
    Le cache évite de relire les fichiers à chaque clic sur un filtre.
    """
    fichier = dossier / nom
    if not fichier.exists():
        return pd.DataFrame()
    df = pd.read_csv(fichier, sep=";", encoding="utf-8-sig")
    for col in dates:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def filtrer(df: pd.DataFrame, col_date: str | None, debut, fin, region: str, service: str | None = None) -> pd.DataFrame:
    """Applique les filtres communs (période, région, service) uniquement si la colonne existe."""
    if df.empty:
        return df
    out = df.copy()
    if col_date and col_date in out.columns:
        d = pd.to_datetime(out[col_date], errors="coerce")
        out = out.loc[d.between(pd.Timestamp(debut), pd.Timestamp(fin))]
    if region != "Toutes" and "region" in out.columns:
        out = out[out["region"].eq(region)]
    if service and service != "Tous les services" and "nom_service" in out.columns:
        out = out[out["nom_service"].eq(service)]
    return out


def style(fig, h=330):
    """Uniformise la hauteur, les marges et le fond transparent des graphiques Plotly."""
    fig.update_layout(
        height=h,
        margin=dict(l=8, r=8, t=42, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


# ==============================================================================
# 2. CHARGEMENT DES DONNÉES
# ==============================================================================
TX = charger_csv(REPORT, "transactions_enrichies.csv", ["date_soumission", "date_lancement"])
TK = charger_csv(REPORT, "tickets_enrichis.csv", ["date_ouverture", "date_cloture"])
ENQ = charger_csv(REPORT, "enquete_enrichie.csv", ["date_reponse"])
CAMP = charger_csv(REPORT, "campagnes_enrichies.csv", ["date_debut"])
COV = charger_csv(REPORT, "connectivite_enrichie.csv")
KPI = charger_csv(REPORT, "kpi_resultats_globaux.csv")

# Sécurité : on arrête l'app proprement si le script d'analyse n'a pas encore tourné
if TX.empty:
    st.error("Tables absentes. Lance d'abord : python scripts/run_analysis.py")
    st.stop()

# ==============================================================================
# 3. EN-TÊTE ET BARRE LATÉRALE (FILTRES)
# ==============================================================================
st.markdown(
    """
    <style>
        .header-box {
            background: linear-gradient(135deg, #0f2942, #164e63);
            padding: 20px 24px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            gap: 18px;
            margin-bottom: 16px;
        }
        .header-box img {
            height: 80px;
            width: auto;
            border-radius: 8px;
            background: white;
            padding: 4px;
        }
        .header-box h1 {
            color: #ffffff;
            margin: 0;
            font-size: 1.8rem;
        }
        .header-box p {
            color: #d1e5f0;
            margin: 4px 0 0 0;
            font-size: 0.95rem;
        }
    </style>
    <div class="header-box">
        <img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSgaoAyOKjvf2haF-2fyzdaItlCx2zq2azPHtgvVEcU_Q&s" alt="Logo">
        <div>
            <h1>Pilotage des services publics numériques</h1>
            <p>Togo AI Lab · Adoption, performance, expérience usager et territoires</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.title("Pilotage des services publics numériques")
st.caption("Togo AI Lab · Adoption, performance, expérience usager et territoires")

st.sidebar.header("Filtres")

# Choix de la période basé sur les dates min et max des transactions
d_min, d_max = TX["date_soumission"].min().date(), TX["date_soumission"].max().date()
periode = st.sidebar.date_input("Période", value=(d_min, d_max), min_value=d_min, max_value=d_max)
debut, fin = periode if isinstance(periode, tuple) and len(periode) == 2 else (d_min, d_max)

# Listes déroulantes région et service
regions = ["Toutes"] + sorted(TX["region"].dropna().astype(str).unique())
services = ["Tous les services"] + sorted(TX["nom_service"].dropna().astype(str).unique())
region = st.sidebar.selectbox("Région", regions)
service = st.sidebar.selectbox("Service", services)

# Menu de navigation entre les 5 vues
vue = st.sidebar.radio(
    "Vue",
    ["Vue exécutive", "Adoption", "Qualité de service", "Expérience & territoires", "Sensibilisation"],
)

# Application des filtres à chaque table (campagnes n'a pas de filtre service)
tx = filtrer(TX, "date_soumission", debut, fin, region, service)
tk = filtrer(TK, "date_ouverture", debut, fin, region, service)
enq = filtrer(ENQ, "date_reponse", debut, fin, region, service)
camp = filtrer(CAMP, "date_debut", debut, fin, region, None)

# ==============================================================================
# 4. VUES DU TABLEAU DE BORD
# ==============================================================================

# --- VUE 1 : Vue exécutive (chiffres clés + tendances globales) ---
if vue == "Vue exécutive":
    n_tx = len(tx)
    termines = int(tx["est_terminee"].sum()) if "est_terminee" in tx else int(tx["statut_transaction"].eq("Terminée").sum())
    cible_ok = est_vrai(tx["cible_evaluable"]) if "cible_evaluable" in tx else pd.Series(False, index=tx.index)
    respect_ok = est_vrai(tx["cible_respectee"]) if "cible_respectee" in tx else pd.Series(False, index=tx.index)
    taux_cible = 100 * respect_ok[cible_ok].sum() / cible_ok.sum() if cible_ok.sum() else np.nan

    # Ligne des 4 indicateurs principaux
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transactions", f"{n_tx:,}".replace(",", " "))
    c2.metric("Usagers distincts", f"{tx['usager_id'].nunique():,}".replace(",", " "))
    c3.metric("Taux de terminaison", f"{100 * termines / n_tx:.1f}%" if n_tx else "—")
    c4.metric("Délais cibles respectés", f"{taux_cible:.1f}%" if not np.isnan(taux_cible) else "—")

    # Courbe mensuelle à gauche, camembert des statuts à droite
    g1, g2 = st.columns([1.3, 1])
    mois_tx = tx.assign(mois=tx["date_soumission"].dt.to_period("M").astype(str)).groupby("mois").size().reset_index(name="transactions")
    g1.plotly_chart(style(px.line(mois_tx, x="mois", y="transactions", markers=True, title="Transactions par mois")), use_container_width=True)
    statuts = tx["statut_transaction"].value_counts().rename_axis("statut").reset_index(name="transactions")
    g2.plotly_chart(style(px.pie(statuts, names="statut", values="transactions", hole=0.55, title="Statuts")), use_container_width=True)

    # Barres horizontales des 5 services les plus demandés
    top5 = tx.groupby("nom_service").size().nlargest(5).reset_index(name="transactions")
    st.plotly_chart(style(px.bar(top5, x="transactions", y="nom_service", orientation="h", title="Top 5 services", color_discrete_sequence=[BLEU]), 280), use_container_width=True)
    st.info("Note : le volume observé ne mesure pas l'adoption globale sans effectif de référence des usagers.")

# --- VUE 2 : Adoption (canaux, services, évolution mensuelle) ---
elif vue == "Adoption":
    c1, c2 = st.columns(2)
    canaux = tx.groupby("canal").size().sort_values(ascending=False).reset_index(name="transactions")
    c1.plotly_chart(style(px.bar(canaux, x="canal", y="transactions", color="canal", title="Par canal")), use_container_width=True)

    par_srv = tx.groupby("nom_service").agg(transactions=("transaction_id", "nunique"), terminees=("est_terminee", "sum")).sort_values("transactions", ascending=False).reset_index()
    c2.plotly_chart(style(px.bar(par_srv.head(10), x="transactions", y="nom_service", orientation="h", title="Top 10 services", color_discrete_sequence=[VERT])), use_container_width=True)

    # Barres empilées par mois et par statut
    evol = tx.assign(mois=tx["date_soumission"].dt.to_period("M").astype(str)).groupby(["mois", "statut_transaction"]).size().reset_index(name="transactions")
    st.plotly_chart(style(px.bar(evol, x="mois", y="transactions", color="statut_transaction", title="Évolution mensuelle par statut")), use_container_width=True)
    st.dataframe(par_srv, use_container_width=True, hide_index=True)

# --- VUE 3 : Qualité de service (délais cibles + tickets support) ---
elif vue == "Qualité de service":
    # On garde uniquement les transactions où la cible de délai est évaluable
    eval_tx = tx.loc[est_vrai(tx["cible_evaluable"])].copy() if "cible_evaluable" in tx else pd.DataFrame()
    if not eval_tx.empty:
        eval_tx["ok"] = est_vrai(eval_tx["cible_respectee"])
        perf = eval_tx.groupby("nom_service").agg(dossiers=("transaction_id", "count"), ok=("ok", "sum")).reset_index()
        perf["taux_pct"] = 100 * perf["ok"] / perf["dossiers"]
        fig = px.bar(perf.sort_values("taux_pct"), x="taux_pct", y="nom_service", orientation="h", title="Respect des délais cibles (%)", color="taux_pct", color_continuous_scale="RdYlGn")
        st.plotly_chart(style(fig, 400), use_container_width=True)
    else:
        st.warning("Aucun dossier évaluable sur ce filtre.")

    # Analyse des tickets d'assistance si la table n'est pas vide
    if not tk.empty:
        c1, c2 = st.columns(2)
        c1.plotly_chart(style(px.bar(tk["statut_ticket"].value_counts().rename_axis("statut").reset_index(name="tickets"), x="statut", y="tickets", title="Statut des tickets", color_discrete_sequence=[OR])), use_container_width=True)
        cat = tk.groupby("categorie_harmonisee").size().sort_values().reset_index(name="tickets")
        c2.plotly_chart(style(px.bar(cat, x="tickets", y="categorie_harmonisee", orientation="h", title="Tickets par catégorie", color_discrete_sequence=[BLEU])), use_container_width=True)

        # Médiane calculée sur les tickets résolus sans date de clôture future
        resolus = tk[(tk["statut_ticket"] == "Résolu") & (~tk["date_cloture_future_reference"].astype(str).str.lower().eq("true"))]
        med = pd.to_numeric(resolus["duree_calendaire_jours_asof"], errors="coerce").median()
        st.metric("Délai médian de clôture (jours)", f"{med:.0f}" if not np.isnan(med) else "—")

# --- VUE 4 : Expérience usager et couverture territoriale ---
elif vue == "Expérience & territoires":
    if not enq.empty:
        c1, c2 = st.columns(2)
        sat = enq.assign(note=pd.to_numeric(enq["satisfaction_globale_net"], errors="coerce")).groupby("region", dropna=True)["note"].mean().reset_index()
        c1.plotly_chart(style(px.bar(sat, x="region", y="note", title="Satisfaction moyenne / 5", color_discrete_sequence=[VERT])), use_container_width=True)
        age = enq.assign(ease=pd.to_numeric(enq["facilite_utilisation_net"], errors="coerce")).groupby("tranche_age")["ease"].mean().reset_index()
        c2.plotly_chart(style(px.bar(age, x="tranche_age", y="ease", title="Facilité perçue / 5", color_discrete_sequence=[BLEU])), use_container_width=True)

    # Double axe : barres (transactions / 1 000 hab.) + courbe (couverture 4G)
    reg = charger_csv(ANALYSES, "territoires_synthese_region.csv")
    if not reg.empty:
        fig = go.Figure()
        fig.add_bar(x=reg["region"], y=reg["transactions_pour_1000_hab_pondere"], name="Transactions / 1 000 hab.", marker_color=BLEU)
        fig.add_scatter(x=reg["region"], y=reg["couverture_4g_moyenne_pct"], name="Couverture 4G (%)", mode="lines+markers", yaxis="y2", line=dict(color=VERT, width=3))
        fig.update_layout(title="Transactions et couverture 4G par région", yaxis=dict(title="Tx / 1 000 hab."), yaxis2=dict(title="4G (%)", overlaying="y", side="right"))
        st.plotly_chart(style(fig, 350), use_container_width=True)

# --- VUE 5 : Campagnes de sensibilisation ---
elif vue == "Sensibilisation":
    if not camp.empty:
        # Conversion propre en numérique pour éviter les erreurs de calcul
        cols = ["personnes_touchees_net", "interactions_net", "clics_ou_inscriptions_net", "budget_fcfa"]
        c_num = camp.assign(**{c: pd.to_numeric(camp[c], errors="coerce") for c in cols})
        portee = c_num["personnes_touchees_net"].sum()
        inter = c_num.loc[c_num["personnes_touchees_net"].notna(), "interactions_net"].sum()
        elig = c_num[c_num["budget_fcfa"].notna() & c_num["clics_ou_inscriptions_net"].gt(0)]
        cout = elig["budget_fcfa"].sum() / elig["clics_ou_inscriptions_net"].sum() if len(elig) else np.nan

        c1, c2, c3 = st.columns(3)
        c1.metric("Expositions cumulées", f"{portee:,.0f}".replace(",", " "))
        c2.metric("Interactions / 100 expos.", f"{100 * inter / portee:.1f}%" if portee else "—")
        c3.metric("Coût / action", f"{cout:,.0f} FCFA".replace(",", " ") if not np.isnan(cout) else "—")

        # Taux d'engagement par canal de diffusion
        par_canal = c_num.groupby("canal_diffusion").agg(touchees=("personnes_touchees_net", "sum"), inter=("interactions_net", "sum")).reset_index()
        par_canal["taux_100"] = 100 * par_canal["inter"] / par_canal["touchees"].replace(0, np.nan)
        st.plotly_chart(style(px.bar(par_canal, x="canal_diffusion", y="taux_100", title="Interactions / 100 expositions par canal", color_discrete_sequence=[OR])), use_container_width=True)
    else:
        st.warning("Aucune campagne sur la période sélectionnée.")

# Pied de page commun à toutes les vues
st.caption("Données synthétiques de cas d'étude — pas une statistique officielle.")
