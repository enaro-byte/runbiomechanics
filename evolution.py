"""Vue « Évolution » : suivre ta progression dans le temps, en langage simple."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from theme import TEAL, BLUE, AMBER, style_figure


# =====================================================
# CALCULS (fonctions pures, testées)
# =====================================================

def weekly_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Résume les sorties par semaine (lundi → dimanche), sans trou dans le temps."""
    columns = ["semaine", "distance_km", "sorties", "denivele_m", "allure_min_km", "fc_moyenne"]
    if frame.empty:
        return pd.DataFrame(columns=columns)

    df = frame.copy()
    df["semaine"] = df["date"].dt.to_period("W-SUN").dt.start_time
    grouped = df.groupby("semaine")

    weekly = pd.DataFrame({
        "distance_km": grouped["distance_km"].sum(),
        "duree_min": grouped["duration_min"].sum(),
        "sorties": grouped.size(),
    })
    weekly["denivele_m"] = grouped["elevation_m"].sum() if "elevation_m" in df else 0.0
    weekly["fc_moyenne"] = grouped["avg_hr_bpm"].mean() if "avg_hr_bpm" in df else float("nan")

    # Semaines sans sortie = 0 km, pour que les moyennes glissantes soient justes.
    full_index = pd.date_range(weekly.index.min(), weekly.index.max(), freq="W-MON")
    weekly = weekly.reindex(full_index)
    weekly[["distance_km", "duree_min", "sorties", "denivele_m"]] = (
        weekly[["distance_km", "duree_min", "sorties", "denivele_m"]].fillna(0)
    )
    weekly["allure_min_km"] = weekly["duree_min"] / weekly["distance_km"].where(weekly["distance_km"] > 0)
    weekly["km_moyenne_4s"] = weekly["distance_km"].rolling(4, min_periods=1).mean()

    weekly.index.name = "semaine"
    return weekly.reset_index()


def monthly_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Résume les sorties par mois."""
    if frame.empty:
        return pd.DataFrame(columns=["mois", "distance_km", "sorties", "allure_min_km", "fc_moyenne"])

    df = frame.copy()
    df["mois"] = df["date"].dt.to_period("M").dt.start_time
    grouped = df.groupby("mois")
    monthly = pd.DataFrame({
        "distance_km": grouped["distance_km"].sum(),
        "duree_min": grouped["duration_min"].sum(),
        "sorties": grouped.size(),
    })
    monthly["fc_moyenne"] = grouped["avg_hr_bpm"].mean() if "avg_hr_bpm" in df else float("nan")
    monthly["allure_min_km"] = monthly["duree_min"] / monthly["distance_km"]
    return monthly.reset_index()


def recent_trend(weekly: pd.DataFrame) -> dict:
    """Compare les 4 dernières semaines aux 4 précédentes."""
    if len(weekly) < 5:
        return {}

    last = weekly.tail(4)
    previous = weekly.iloc[-8:-4]

    def mean_or_none(series):
        value = series.mean()
        return None if pd.isna(value) else float(value)

    last_pace = last["duree_min"].sum() / last["distance_km"].sum() if last["distance_km"].sum() > 0 else None
    previous_pace = (
        previous["duree_min"].sum() / previous["distance_km"].sum()
        if previous["distance_km"].sum() > 0 else None
    )

    return {
        "km_last": float(last["distance_km"].sum()),
        "km_previous": float(previous["distance_km"].sum()),
        "sorties_last_week": float(last["sorties"].mean()),
        "sorties_previous_week": float(previous["sorties"].mean()),
        "pace_last": last_pace,
        "pace_previous": previous_pace,
        "denivele_last": float(last["denivele_m"].sum()),
        "denivele_previous": float(previous["denivele_m"].sum()),
    }


def format_minutes(value: float | None) -> str:
    if value is None or pd.isna(value):
        return "—"
    total = round(value * 60)
    minutes, seconds = divmod(total, 60)
    return f"{minutes}:{seconds:02d} /km"


# =====================================================
# AFFICHAGE
# =====================================================

def _metric_card(label: str, value: str, delta: str | None, help_text: str) -> None:
    st.metric(label, value, delta=delta, help=help_text)


def render_evolution(frame: pd.DataFrame) -> None:
    """Affiche la vue d'évolution complète."""
    if frame.empty:
        st.info("Pas encore assez de sorties pour afficher une évolution.")
        return

    weekly = weekly_summary(frame)
    monthly = monthly_summary(frame)
    trend = recent_trend(weekly)

    st.markdown("### Où en es-tu ?")
    st.caption("Chaque chiffre compare les 4 dernières semaines aux 4 semaines précédentes.")

    if trend:
        km_delta = trend["km_last"] - trend["km_previous"]
        c1, c2, c3 = st.columns(3)
        _metric_card(
            "Kilomètres (4 dernières semaines)",
            f"{trend['km_last']:.0f} km",
            f"{km_delta:+.0f} km vs 4 semaines avant",
            "Ton volume récent. Une hausse régulière est bien tolérée, une hausse brutale augmente le risque de blessure.",
        )
        _metric_card(
            "Sorties par semaine",
            f"{trend['sorties_last_week']:.1f}",
            f"{trend['sorties_last_week'] - trend['sorties_previous_week']:+.1f} vs avant",
            "Le nombre moyen de sorties par semaine sur la période récente.",
        )
        if trend["pace_last"] and trend["pace_previous"]:
            pace_delta_sec = (trend["pace_last"] - trend["pace_previous"]) * 60
            c3.metric(
                "Allure moyenne (4 dernières semaines)",
                format_minutes(trend["pace_last"]),
                f"{pace_delta_sec:+.0f} s/km vs avant",
                help="Plus le chiffre est petit, plus tu cours vite. Un delta négatif (vert) signifie que tu as accéléré.",
            )
        else:
            c3.metric("Allure moyenne (4 dernières semaines)", format_minutes(trend.get("pace_last")))
    else:
        st.info("Il faut au moins 5 semaines de données pour comparer les périodes.")

    st.markdown("### Volume par semaine")
    st.caption("Barres : kilomètres courus chaque semaine. Ligne : moyenne des 4 dernières semaines.")
    fig = go.Figure()
    fig.add_bar(x=weekly["semaine"], y=weekly["distance_km"], name="Km de la semaine", marker_color=TEAL, opacity=0.85)
    fig.add_scatter(x=weekly["semaine"], y=weekly["km_moyenne_4s"], name="Moyenne 4 semaines", mode="lines", line=dict(color=AMBER, width=3))
    fig.update_yaxes(title_text="Kilomètres")
    st.plotly_chart(style_figure(fig), use_container_width=True)

    if weekly["denivele_m"].sum() > 0:
        st.markdown("### Dénivelé par semaine")
        st.caption("Plus il est haut, plus tu as grimpé. Utile pour préparer un trail.")
        fig_d = go.Figure()
        fig_d.add_bar(x=weekly["semaine"], y=weekly["denivele_m"], name="D+ (m)", marker_color=BLUE)
        fig_d.update_yaxes(title_text="Mètres de D+")
        st.plotly_chart(style_figure(fig_d), use_container_width=True)

    st.markdown("### Allure moyenne par mois")
    st.caption(
        "Plus la courbe monte, plus tu cours vite (l'axe est inversé : un chiffre plus petit "
        "en min/km est plus rapide). L'allure dépend aussi du terrain : compare surtout des sorties similaires."
    )
    monthly_pace = monthly.dropna(subset=["allure_min_km"])
    if not monthly_pace.empty:
        fig_p = go.Figure()
        fig_p.add_scatter(
            x=monthly_pace["mois"],
            y=monthly_pace["allure_min_km"],
            mode="lines+markers",
            line=dict(color=TEAL, width=3),
            name="Allure (min/km)",
            customdata=monthly_pace["distance_km"],
            hovertemplate="%{x|%B %Y}<br>%{y:.2f} min/km<br>%{customdata:.0f} km<extra></extra>",
        )
        fig_p.update_yaxes(title_text="min/km (plus haut = plus rapide)", autorange="reversed")
        st.plotly_chart(style_figure(fig_p), use_container_width=True)

    st.markdown("### Fréquence cardiaque moyenne par mois")
    st.caption(
        "À allure égale, une fréquence cardiaque qui baisse signale généralement une meilleure forme. "
        "Si tes sorties faciles restent très hautes, elles sont sans doute trop intenses pour être faciles."
    )
    monthly_hr = monthly.dropna(subset=["fc_moyenne"])
    if not monthly_hr.empty:
        fig_h = go.Figure()
        fig_h.add_scatter(
            x=monthly_hr["mois"],
            y=monthly_hr["fc_moyenne"],
            mode="lines+markers",
            line=dict(color=AMBER, width=3),
            name="FC moyenne",
            hovertemplate="%{x|%B %Y}<br>%{y:.0f} bpm<extra></extra>",
        )
        fig_h.update_yaxes(title_text="bpm")
        st.plotly_chart(style_figure(fig_h), use_container_width=True)
    else:
        st.info("Pas de fréquence cardiaque dans les données importées.")

    with st.expander("Comprendre les mots utilisés ici"):
        st.markdown(
            """
- **Kilomètres** : distance totale courue sur la période.
- **Moyenne glissante 4 semaines** : moyenne des 4 dernières semaines, qui lisse les semaines irrégulières.
- **Allure** : temps pour parcourir 1 km (6:00 /km signifie 6 min par km).
- **D+ (dénivelé positif)** : total des montées rencontrées pendant la sortie.
- **FC moyenne** : fréquence cardiaque moyenne pendant la sortie, en battements par minute.
- **Zone facile** : une intensité où tu peux parler en phrases complètes. Si tu n'y arrives pas, la sortie est trop dure.
            """
        )
