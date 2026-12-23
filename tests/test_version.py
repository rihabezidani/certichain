# tests/test_version.py : la route /version (TP 6, partie 9)


def test_version(client, monkeypatch):
    monkeypatch.setenv("IMAGE_DIGEST", "sha256:essai")
    assert client.get("/version").get_json()["digest"] == "sha256:essai"
