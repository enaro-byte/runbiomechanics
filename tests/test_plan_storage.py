import plan_storage


class _FakeTable:
    def __init__(self, store):
        self.store = store
        self._payload = None

    def select(self, _columns):
        return self

    def upsert(self, rows):
        self._payload = rows
        return self

    def execute(self):
        if self._payload is not None:
            for row in self._payload:
                self.store[row["cle"]] = row["coche"]
            self._payload = None
            return type("R", (), {"data": []})()
        return type("R", (), {"data": [{"cle": k, "coche": v} for k, v in self.store.items()]})()


class _FakeClient:
    def __init__(self, store):
        self.store = store

    def table(self, _name):
        return _FakeTable(self.store)


def test_save_changes_upserts_only_given_keys(monkeypatch):
    store = {"s1_qualite": False}
    monkeypatch.setattr(plan_storage, "_client", lambda: _FakeClient(store))

    plan_storage.save_changes({"s2_footing": True})

    assert store == {"s1_qualite": False, "s2_footing": True}


def test_load_state_reads_booleans_from_supabase(monkeypatch):
    store = {"s3_qualite": True}
    monkeypatch.setattr(plan_storage, "_client", lambda: _FakeClient(store))

    assert plan_storage.load_state() == {"s3_qualite": True}


def test_local_fallback_without_credentials(monkeypatch, tmp_path):
    monkeypatch.setattr(plan_storage, "_client", lambda: None)
    monkeypatch.setattr(plan_storage, "LOCAL_FILE", tmp_path / "state.json")

    plan_storage.save_changes({"s1_footing": True})

    assert plan_storage.load_state() == {"s1_footing": True}
