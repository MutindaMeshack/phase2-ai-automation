"""Checks that the Anthropic client retries temporary errors, and gives up after a limit. No real network."""

import anthropic
import httpx2
import pytest

GOOD_REPLY = {
    "id": "msg_test", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
    "content": [{"type": "text", "text": "Hello"}],
    "stop_reason": "end_turn", "stop_sequence": None,
    "usage": {"input_tokens": 1, "output_tokens": 1},
}
HEADERS = {"retry-after-ms": "10"}  # keeps the test fast


def make_client(handler):
    return anthropic.Anthropic(
        api_key="test", max_retries=2,
        http_client=httpx2.Client(transport=httpx2.MockTransport(handler)),
    )


def ask(client):
    return client.messages.create(model="claude-haiku-5-5", max_tokens=50,
                                  messages=[{"role": "user", "content": "hi"}])


def test_retries_a_rate_limit_then_succeeds():
    calls = []

    def handler(request):
        calls.append(1)
        if len(calls) == 1:
            return httpx2.Response(429, headers=HEADERS, json={
                "type": "error", "error": {"type": "rate_limit_error", "message": "slow down"}})
        return httpx2.Response(200, json=GOOD_REPLY)

    assert ask(make_client(handler)).content[0].text == "Hello"
    assert len(calls) == 2


def test_gives_up_after_the_retry_limit():
    calls = []

    def handler(request):
        calls.append(1)
        return httpx2.Response(500, headers=HEADERS, json={
            "type": "error", "error": {"type": "api_error", "message": "broken"}})

    with pytest.raises(anthropic.InternalServerError):
        ask(make_client(handler))
    assert len(calls) == 3  # the first try plus 2 retries