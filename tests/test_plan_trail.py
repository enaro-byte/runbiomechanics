import datetime as dt

import pandas as pd

from plan_trail import (
    PLAN,
    Semaine,
    course_faite,
    load_runs,
    sortie_longue_faite,
    preparation_validee,
)


def _data(rows):
    return pd.DataFrame(rows, columns=["date", "distance_km", "elevation_m"])


def test_sortie_longue_validee_si_km_et_dplus_atteints():
    runs = load_runs(_data([("2027-01-06", 10.0, 160.0)]))
    semaine = PLAN[0]  # semaine du 4 janvier, 10 km / 150 m D+
    assert sortie_longue_faite(runs, semaine)


def test_sortie_longue_refusee_si_trop_courte():
    runs = load_runs(_data([("2027-01-06", 6.0, 160.0)]))
    assert not sortie_longue_faite(runs, PLAN[0])


def test_sortie_longue_refusee_hors_semaine():
    runs = load_runs(_data([("2027-01-12", 10.0, 160.0)]))  # semaine suivante
    assert not sortie_longue_faite(runs, PLAN[0])


def test_semaine_sans_sortie_longue_jamais_validee_automatiquement():
    runs = load_runs(_data([("2027-03-17", 20.0, 500.0)]))
    assert not sortie_longue_faite(runs, Semaine(0, dt.date(2027, 3, 15), 0, 0, "", "", ""))


def test_test_de_preparation_avant_date_limite():
    runs = load_runs(_data([("2027-02-10", 12.5, 320.0)]))
    assert preparation_validee(runs, dt.date(2027, 2, 15), 12, 300)


def test_test_de_preparation_apres_date_limite_refuse():
    runs = load_runs(_data([("2027-02-20", 12.5, 320.0)]))
    assert not preparation_validee(runs, dt.date(2027, 2, 15), 12, 300)


def test_colonne_denivele_absente_ne_plante_pas():
    df = pd.DataFrame({"date": ["2027-01-06"], "distance_km": [10.0]})
    runs = load_runs(df)
    assert runs.iloc[0]["dplus"] == 0.0


def test_course_validee_le_jour_j():
    runs = load_runs(_data([("2027-03-21", 17.0, 480.0)]))
    assert course_faite(runs)
