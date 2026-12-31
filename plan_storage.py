"""Sauvegarde des cases cochées du plan trail.

Si les secrets SUPABASE_URL et SUPABASE_KEY sont renseignés, les cases sont
stockées dans la table ``plan_trail_state`` de Supabase (partagées entre PC et
téléphone). Sinon, elles sont enregistrées dans un fichier local JSON.
"""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

TABLE = "plan_trail_state"
LOCAL_FILE = Path("plan_trail_state.json")


def _supabase_credentials() -> tuple[str, str] | None:
    try:
        url = st.secrets.get("SUPABASE_URL")
        key = st.secrets.get("SUPABASE_KEY")
    except Exception:
        return None
    if url and key:
        return str(url), str(key)
    return None


def _client():
    credentials = _supabase_credentials()
    if credentials is None:
        return None
    from supabase import create_client

    return create_client(*credentials)


def load_state() -> dict:
    """Retourne l'état sous forme ``{cle: bool}``."""
    client = _client()
    if client is not None:
        try:
            response = client.table(TABLE).select("cle, coche").execute()
            return {row["cle"]: bool(row["coche"]) for row in response.data}
        except Exception as error:
            st.warning(f"Sauvegarde en ligne indisponible, lecture du fichier local ({error}).")

    if LOCAL_FILE.exists():
        return json.loads(LOCAL_FILE.read_text(encoding="utf-8"))
    return {}


def save_changes(changes: dict) -> None:
    """Enregistre uniquement les cases modifiées ``{cle: bool}``."""
    if not changes:
        return

    client = _client()
    if client is not None:
        try:
            rows = [{"cle": cle, "coche": bool(value)} for cle, value in changes.items()]
            client.table(TABLE).upsert(rows).execute()
            return
        except Exception as error:
            st.warning(f"Enregistrement en ligne impossible, écriture locale ({error}).")

    current = json.loads(LOCAL_FILE.read_text(encoding="utf-8")) if LOCAL_FILE.exists() else {}
    current.update(changes)
    LOCAL_FILE.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
