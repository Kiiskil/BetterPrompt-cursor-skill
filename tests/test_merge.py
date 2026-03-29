import json

import pytest

from betterprompt.pipeline.merge import merge_user_and_rag


def test_merge_ok() -> None:
    tool = json.dumps(
        {
            "answer": {"answer": "Lisää testit.", "citations": []},
            "verification_ok": True,
        },
        ensure_ascii=False,
    )
    out = merge_user_and_rag("tee x", tool)
    assert out is not None
    assert "tee x" in out
    assert "Lisää testit." in out
    assert "Parannettu promptti (Databank AI)" in out


def test_merge_refusal_none() -> None:
    tool = json.dumps(
        {"answer": {"answer": "Ei löydy lähteistäni.", "citations": []}},
        ensure_ascii=False,
    )
    assert merge_user_and_rag("tee x", tool) is None


def test_merge_verification_failed_none() -> None:
    tool = json.dumps(
        {
            "answer": {"answer": "jotain", "citations": []},
            "verification_ok": False,
        },
        ensure_ascii=False,
    )
    assert merge_user_and_rag("tee x", tool) is None


def test_merge_error_field_none() -> None:
    tool = json.dumps({"error": "fail"}, ensure_ascii=False)
    assert merge_user_and_rag("tee x", tool) is None


@pytest.mark.parametrize(
    "raw",
    ["Virhe: tyhjä kysymys", "{not json", ""],
)
def test_merge_invalid_none(raw: str) -> None:
    assert merge_user_and_rag("tee x", raw) is None
