"""Tests of the cache command on a temporary data directory (no DB or dump needed)."""
import pytest

from mediawiki_tools import cache


@pytest.fixture
def data(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIAWIKI_TOOLS_DATA", str(tmp_path))
    for d in ("cache/enwiktionary-20260601/lua", "cache/enwiktionary-20250101", "cache/frwiktionary-20260601",
              "scribunto/1.47.0-wmf.4/lualib", "scribunto/1.45.0-wmf.1/lualib", "db/enwiktionary", "downloads"):
        (tmp_path / d).mkdir(parents=True)
        (tmp_path / d / "f").write_text("x" * 10)
    # enwiktionary's DB refers to its 20260601 dump made by 1.47.0-wmf.4; frwiktionary has no DB
    monkeypatch.setattr(cache, "in_use", lambda: ({"enwiktionary-20260601": "enwiktionary"},
                                                  {"1.47.0-wmf.4": ["enwiktionary"]}, []))
    return tmp_path


def names(root, d):
    return sorted(p.name for p in (root / d).iterdir())


def test_list(data, capsys):
    cache.main(["list"])
    out = capsys.readouterr().out
    assert "cache/enwiktionary-20260601" in out and "in use (enwiktionary)" in out
    assert "cache/enwiktionary-20250101" in out and "unused" in out


def test_prune(data, capsys):
    cache.main(["prune", "-n"])
    assert "would remove" in capsys.readouterr().out
    assert len(names(data, "cache")) == 3                       # dry run: nothing removed
    cache.main(["prune"])
    assert names(data, "cache") == ["enwiktionary-20260601"]
    assert names(data, "scribunto") == ["1.47.0-wmf.4"]
    assert names(data, "db") == ["enwiktionary"] and names(data, "downloads") == ["f"]


def test_prune_keeps_versions_when_unknown(data, monkeypatch):
    monkeypatch.setattr(cache, "in_use", lambda: ({}, {}, ["enwiktionary"]))
    cache.main(["prune"])
    assert names(data, "scribunto") == ["1.45.0-wmf.1", "1.47.0-wmf.4"]   # a DB's version is unknown
    assert names(data, "cache") == []


def test_clean_wiki(data):
    cache.main(["clean", "enwiktionary"])
    assert names(data, "cache") == ["frwiktionary-20260601"]
    assert len(names(data, "scribunto")) == 2


def test_clean_all(data):
    cache.main(["clean"])
    assert names(data, "cache") == [] and names(data, "scribunto") == []
    assert names(data, "db") == ["enwiktionary"] and names(data, "downloads") == ["f"]
