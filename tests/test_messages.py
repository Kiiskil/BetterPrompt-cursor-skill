from betterprompt.pipeline.messages import last_user_message_text


def test_last_user_string() -> None:
    msgs = [
        {"role": "system", "content": "s"},
        {"role": "user", "content": "eka"},
        {"role": "assistant", "content": "a"},
        {"role": "user", "content": "viimeinen"},
    ]
    i, t = last_user_message_text(msgs)
    assert i == 3
    assert t == "viimeinen"


def test_last_user_multimodal_text_parts() -> None:
    msgs = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "osa1"},
                {"type": "text", "text": "osa2"},
            ],
        }
    ]
    i, t = last_user_message_text(msgs)
    assert i == 0
    assert t == "osa1\nosa2"


def test_no_user() -> None:
    assert last_user_message_text([{"role": "assistant", "content": "x"}]) == (None, None)
