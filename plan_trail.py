"""Page « Plan trail » : suivi d'un plan d'entraînement vers un objectif de course.

Les données viennent du DataFrame préparé par ``metrics.prepare_runs``
(colonnes ``date``, ``distance_km``, ``elevation_m`` optionnelle).
Les sorties longues et les tests se valident automatiquement ; les séances
de qualité et les footings se cochent à la main.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import NamedTuple

import pandas as pd

RACE_NAME = "10 ronde des Châteaux – trail 17 km / 480 D+"
RACE_DATE = dt.date(2027, 3, 21)
STATE_FILE = Path("plan_trail_state.json")


class Semaine(NamedTuple):
    numero: int
    lundi: dt.date
    long_km: float
    long_dplus: float
    theme: str
    qualite: str
    footing: str

    @property
    def dimanche(self) -> dt.date:
        return self.lundi + dt.timedelta(days=6)


PLAN: list[Semaine] = [
    Semaine(1, dt.date(2027, 1, 4), 10, 150, "Base", "6 x 1' en côte, récup marche", "45 min facile + renfo"),
    Semaine(2, dt.date(2027, 1, 11), 11, 200, "Base", "5 x 2' en côte", "45 min facile + renfo"),
    Semaine(3, dt.date(2027, 1, 18), 9, 0, "Décharge", "8 x 1' en côte", "40 min + renfo"),
    Semaine(4, dt.date(2027, 1, 25), 12, 250, "Construction", "4 x 4' en côte, allure seuil", "50 min facile + renfo"),
    Semaine(5, dt.date(2027, 2, 1), 13, 300, "Construction", "5 x 3' en côte", "50 min facile + renfo"),
    Semaine(6, dt.date(2027, 2, 8), 14, 300, "Construction", "3 x 8' en côte, allure seuil", "50 min facile + renfo"),
    Semaine(7, dt.date(2027, 2, 15), 12, 0, "Décharge", "6 x 2' en côte, descentes contrôlées", "45 min + renfo"),
    Semaine(8, dt.date(2027, 2, 22), 15, 350, "Pic", "3 x 10' allure seuil", "55 min + renfo"),
    Semaine(9, dt.date(2027, 3, 1), 16, 400, "Pic", "4 x 4' allure course en côte", "45 min + renfo"),
    Semaine(10, dt.date(2027, 3, 8), 11, 250, "Affûtage", "6 x 2' allure course", "40 min"),
    Semaine(11, dt.date(2027, 3, 15), 0, 0, "Affûtage", "10 x 1' vif", "20 min très facile"),
]

# Tests de préparation : (libellé, date limite, km minimum, D+ minimum)
RACE_TESTS: list[tuple[str, dt.date, float, float]] = [
    ("Test de 12 km avec 300 m de D+ avant le 15 février", dt.date(2027, 2, 15), 12, 300),
    ("Sortie de 16 km avec 400 m de D+ avant le 8 mars", dt.date(2027, 3, 8), 16, 400),
]


def load_runs(df: pd.DataFrame) -> pd.DataFrame:
    """Renvoie les sorties avec leur jour, distance (km) et D+ (m)."""
    runs = df.copy()
    runs["jour"] = pd.to_datetime(runs["date"], errors="coerce").dt.date
    runs["km"] = pd.to_numeric(runs["distance_km"], errors="coerce")
    if "elevation_m" in runs.columns:
        runs["dplus"] = pd.to_numeric(runs["elevation_m"], errors="coerce").fillna(0)
    else:
        runs["dplus"] = 0.0
    return runs[["jour", "km", "dplus"]].dropna(subset=["jour", "km"])


def runs_between(runs: pd.DataFrame, debut: dt.date, fin: dt.date) -> pd.DataFrame:
    return runs[(runs["jour"] >= debut) & (runs["jour"] <= fin)]


def sortie_longue_faite(runs: pd.DataFrame, semaine: Semaine) -> bool:
    """Validée si une sortie de la semaine atteint 95 % des km et 80 % du D+ visés."""
    if semaine.long_km == 0:
        return False
    w = runs_between(runs, semaine.lundi, semaine.dimanche)
    ok = w[(w["km"] >= 0.95 * semaine.long_km) & (w["dplus"] >= 0.8 * semaine.long_dplus)]
    return not ok.empty


def preparation_validee(runs: pd.DataFrame, limite: dt.date, km_min: float, dplus_min: float) -> bool:
    """Validé si une sortie avant la date limite atteint les km et le D+ visés."""
    ok = runs[(runs["jour"] <= limite) & (runs["km"] >= km_min) & (runs["dplus"] >= dplus_min)]
    return not ok.empty


def course_faite(runs: pd.DataFrame) -> bool:
    return not runs[(runs["jour"] == RACE_DATE) & (runs["km"] >= 16)].empty


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def render_plan_page(data: pd.DataFrame) -> None:
    """Affiche la page du plan. ``data`` est le DataFrame préparé de l'application."""
    import streamlit as st

    runs = load_runs(data)
    state = load_state()
    aujourdhui = dt.date.today()

    st.markdown(f"### Plan – {RACE_NAME}")
    st.caption(f"Course le dimanche 21 mars 2027 · {(RACE_DATE - aujourdhui).days} jours restants")
    st.info(
        "Les sorties longues et les tests se valident automatiquement après "
        "« Récupérer tout mon historique Garmin ». Coche les séances de qualité "
        "et les footings à la main."
    )

    total = 0
    faits = 0

    st.markdown("#### Tests de préparation")
    for label, limite, km, dp in RACE_TESTS:
        ok = preparation_validee(runs, limite, km, dp)
        total += 1
        faits += int(ok)
        st.markdown(("✅ " if ok else "⬜ ") + label)

    for s in PLAN:
        en_cours = s.lundi <= aujourdhui <= s.dimanche
        titre = f"Semaine {s.numero} · {s.lundi:%d/%m} au {s.dimanche:%d/%m} · {s.theme}"
        with st.expander(titre, expanded=en_cours):
            if s.long_km:
                ok = sortie_longue_faite(runs, s)
                total += 1
                faits += int(ok)
                st.markdown(
                    ("✅ " if ok else "⬜ ")
                    + f"Sortie longue : {s.long_km} km, {s.long_dplus} m D+ _(auto)_"
                )
            else:
                ok = course_faite(runs)
                total += 1
                faits += int(ok)
                st.markdown(("✅ " if ok else "⬜ ") + "Course 17 km _(auto)_")

            for libelle, cle in [
                (f"Qualité : {s.qualite}", f"s{s.numero}_qualite"),
                (f"Footing : {s.footing}", f"s{s.numero}_footing"),
            ]:
                coche = st.checkbox(libelle, value=state.get(cle, False), key=cle)
                state[cle] = coche
                total += 1
                faits += int(coche)

    save_state(state)
    st.progress(faits / total if total else 0.0, text=f"{faits}/{total} objectifs validés")
