"""A model whose authors approve each download says so, and never offers a retry that can't work."""

import types

import pytest

from ai_detect import cli, downloads
from ai_detect.models import MODELS

GATED = "gpttrace-1b"
CARD = "https://huggingface.co/nakas/gpttrace-v8s-1b"


def _gated_error(code):
    from huggingface_hub.errors import GatedRepoError
    error = GatedRepoError.__new__(GatedRepoError)
    Exception.__init__(error, f"{code} Client Error. (Request ID: Root=1-abc)")
    error.response = types.SimpleNamespace(status_code=code)
    return error


@pytest.fixture(autouse=True)
def nothing_cached(monkeypatch):
    monkeypatch.setattr(downloads, "is_model_cached", lambda model: False)
    monkeypatch.setattr(downloads, "_STATE", {})


def _fail_with(monkeypatch, error):
    def plan(spec):
        raise error
    monkeypatch.setattr(downloads, "_file_plan", plan)


def test_only_gpttrace_1b_is_marked_gated():
    assert [m for m, spec in MODELS.items() if spec.gated] == [GATED]
    assert MODELS[GATED].public()["gated"] is True


def test_no_token_says_how_to_get_access(monkeypatch):
    _fail_with(monkeypatch, _gated_error(401))
    result = downloads.download(GATED)
    assert result["status"] == "failed"
    assert result["needs_access"] is True
    message = result["message"]
    assert "approve each download" in message
    assert CARD in message and "HF_TOKEN" in message
    assert "Request ID" not in message and "Retry" not in message and "resume" not in message


def test_account_without_approval_is_told_so(monkeypatch):
    _fail_with(monkeypatch, _gated_error(403))
    message = downloads.download(GATED)["message"]
    assert "have not given this Hugging Face account access yet" in message
    assert CARD in message


def test_other_failures_still_offer_a_retry(monkeypatch):
    _fail_with(monkeypatch, OSError("connection reset"))
    result = downloads.download("light")
    assert result["needs_access"] is False
    message = result["message"]
    assert "OSError: connection reset" in message and "Retry" in message


def test_access_message_clears_when_the_next_attempt_fails_differently(monkeypatch):
    _fail_with(monkeypatch, _gated_error(401))
    downloads.download(GATED)
    _fail_with(monkeypatch, OSError("connection reset"))
    assert "connection reset" in downloads.download(GATED)["message"]


def test_status_before_any_download_names_the_approval():
    message = downloads.status(GATED)["message"]
    assert "approve each download" in message and CARD in message
    assert "downloads on first use" in downloads.status("light")["message"]


def test_models_command_lists_needs_access(monkeypatch, capsys):
    monkeypatch.setattr(cli, "is_model_cached", lambda model: False)
    assert cli.cmd_models([]) == 0
    out = capsys.readouterr().out
    line = next(l for l in out.splitlines() if l.startswith(GATED))
    assert "needs access" in line
    assert f"Ask at {CARD}" in out
    assert sum("needs access" in l for l in out.splitlines()) == 2


def test_download_all_carries_on_past_the_gated_model(monkeypatch, capsys):
    fetched = set()

    def fake(model, on_progress=None):
        if MODELS[model].gated:
            return {"status": "failed", "message": "needs approval"}
        fetched.add(model)
        return {"status": "ready", "message": ""}
    monkeypatch.setattr(downloads, "download", fake)
    monkeypatch.setattr(cli, "is_model_cached", lambda model: model in fetched)
    assert cli.cmd_download(["all"]) != 0
    captured = capsys.readouterr()
    assert fetched == set(MODELS) - {GATED}
    assert f"{GATED}: ready" not in captured.out and "conpara: ready" in captured.out
    assert "needs approval" in captured.err + captured.out


@pytest.mark.parametrize("needs_access, restarts", [(True, 0), (False, 1)])
def test_mcp_scan_reports_the_reason_and_does_not_restart(monkeypatch, needs_access, restarts):
    import asyncio

    from ai_detect import server
    row = {"model": GATED, "state": "failed", "needs_access": needs_access,
           "message": "Ask for access at the model's page."}
    posts = []

    async def state(ids):
        return [row]

    async def call(path, body=None, method=None, timeout=30):
        posts.append(path)
    monkeypatch.setattr(server, "_models_state", state)
    monkeypatch.setattr(server, "_call", call)
    monkeypatch.setitem(server._engine, "url", "http://127.0.0.1:1")
    answer = asyncio.run(server._ensure_models([GATED]))
    assert len(posts) == restarts
    assert answer["status"] == "failed" and row["message"] in answer["message"]
