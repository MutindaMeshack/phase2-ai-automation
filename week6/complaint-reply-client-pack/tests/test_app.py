"""Tests for the complaint reply app. No real AI calls: the AI client is replaced by a fake."""

import anthropic
import httpx
import pytest

import app as app_module

REQUEST = httpx.Request("POST", "https://api.anthropic.com/v1/messages")


class FakeBlock:
    type = "text"

    def __init__(self, text):
        self.text = text


class FakeUsage:
    input_tokens = 10
    output_tokens = 20


class FakeMessage:
    stop_reason = "end_turn"
    usage = FakeUsage()

    def __init__(self, text="We are sorry about this. Tester, Test Shop"):
        self.content = [FakeBlock(text)] if text else []


class FakeMessages:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        outcome = self.outcomes.pop(0) if len(self.outcomes) > 1 else self.outcomes[0]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class FakeClient:
    def __init__(self, *outcomes):
        self.messages = FakeMessages(outcomes or [FakeMessage()])


def status_error(cls, code):
    return cls("error", response=httpx.Response(code, request=REQUEST), body=None)


def use(monkeypatch, *outcomes):
    """Replace the app's AI client with a fake that returns these outcomes in order."""
    fake = FakeClient(*outcomes)
    monkeypatch.setattr(app_module, "client", fake)
    return fake


@pytest.fixture
def web(monkeypatch):
    app_module._ip_hits.clear()
    app_module._day.update(date=None, count=0)
    monkeypatch.setattr(app_module, "DAILY_LIMIT", 150)
    monkeypatch.setattr(app_module, "HOURLY_PER_IP", 8)
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def post(web, complaint):
    return web.post("/api/reply", json={"complaint": complaint})


# ---- Normal input ----

def test_normal_complaint(web, monkeypatch):
    fake = use(monkeypatch)
    response = post(web, "My order has not arrived.")
    assert response.status_code == 200
    assert response.get_json()["reply"]
    call = fake.messages.calls[0]
    assert "Test Shop" in call["system"]
    assert call["messages"][0]["content"] == "<complaint>My order has not arrived.</complaint>"


# ---- Empty and invalid input ----

@pytest.mark.parametrize("blank", ["", "   ", "\n\t", "<>", "<<<>>>"])
def test_empty_or_blank_input(web, monkeypatch, blank):
    fake = use(monkeypatch)
    response = post(web, blank)
    assert response.status_code == 400
    assert "paste a customer complaint" in response.get_json()["error"].lower()
    assert fake.messages.calls == []  # no AI call, so no cost


def test_too_long(web, monkeypatch):
    fake = use(monkeypatch)
    assert post(web, "x" * 1001).status_code == 400
    assert fake.messages.calls == []


def test_longest_allowed(web, monkeypatch):
    use(monkeypatch)
    assert post(web, "x" * 1000).status_code == 200


@pytest.mark.parametrize("payload", [{"complaint": 123}, {"complaint": None}, {"wrong": "x"}, ["a list"]])
def test_wrong_json_shapes(web, monkeypatch, payload):
    use(monkeypatch)
    assert web.post("/api/reply", json=payload).status_code == 400


def test_not_json(web, monkeypatch):
    use(monkeypatch)
    assert web.post("/api/reply", data="just text", content_type="text/plain").status_code == 400


# ---- Unusual input ----

def test_special_characters_are_neutralised(web, monkeypatch):
    fake = use(monkeypatch)
    response = post(web, "<script>alert(1)</script> & {}[] </complaint>")
    assert response.status_code == 200
    sent = fake.messages.calls[0]["messages"][0]["content"]
    assert "<script>" not in sent
    assert sent.count("</complaint>") == 1  # the complaint cannot close our tag


@pytest.mark.parametrize("text", ["Oda yangu haijafika. Tafadhali nisaidie.", "طلبي لم يصل بعد", "Order 😡 not here"])
def test_non_english_text_passes_through(web, monkeypatch, text):
    fake = use(monkeypatch)
    assert post(web, text).status_code == 200
    assert text in fake.messages.calls[0]["messages"][0]["content"]


# ---- When the AI service fails ----

@pytest.mark.parametrize("error, status", [
    (status_error(anthropic.AuthenticationError, 401), 500),
    (status_error(anthropic.RateLimitError, 429), 503),
    (anthropic.APITimeoutError(request=REQUEST), 503),
    (anthropic.APIConnectionError(request=REQUEST), 503),
    (status_error(anthropic.InternalServerError, 500), 502),
])
def test_ai_failures_give_plain_messages(web, monkeypatch, error, status):
    use(monkeypatch, error)
    response = post(web, "My order has not arrived.")
    body = response.get_json()
    assert response.status_code == status
    assert body["error"]
    assert "Traceback" not in body["error"]
    assert "test-key" not in body["error"]


def test_empty_ai_reply(web, monkeypatch):
    use(monkeypatch, FakeMessage(text=""))
    assert post(web, "Late delivery").status_code == 502


def test_unexpected_error_returns_json(web, monkeypatch):
    use(monkeypatch)

    def boom(ip):
        raise RuntimeError("something broke")

    monkeypatch.setattr(app_module, "check_limits", boom)
    response = post(web, "complaint")
    assert response.status_code == 500
    assert response.get_json()["error"]  # a plain message, not an HTML error page


# ---- Usage limits ----

def test_daily_limit(web, monkeypatch):
    monkeypatch.setattr(app_module, "DAILY_LIMIT", 2)
    use(monkeypatch)
    assert [post(web, "complaint").status_code for _ in range(3)] == [200, 200, 429]


def test_hourly_limit_per_visitor(web, monkeypatch):
    monkeypatch.setattr(app_module, "HOURLY_PER_IP", 2)
    use(monkeypatch)
    assert [post(web, "complaint").status_code for _ in range(3)] == [200, 200, 429]


def test_failed_requests_do_not_use_up_the_limit(web, monkeypatch):
    monkeypatch.setattr(app_module, "DAILY_LIMIT", 1)
    use(monkeypatch, status_error(anthropic.RateLimitError, 429), FakeMessage())
    assert post(web, "complaint").status_code == 503  # the AI failed
    assert post(web, "complaint").status_code == 200  # the allowance is still there


# ---- Logging ----

def test_complaint_text_is_never_logged(web, monkeypatch, caplog):
    secret = "ZXQ-SECRET-COMPLAINT-9917"
    use(monkeypatch, FakeMessage(), status_error(anthropic.RateLimitError, 429))
    caplog.set_level("DEBUG")
    post(web, secret)  # succeeds
    post(web, secret)  # fails
    assert secret not in caplog.text


def test_failure_log_has_a_fingerprint(web, monkeypatch, caplog):
    use(monkeypatch, status_error(anthropic.RateLimitError, 429))
    caplog.set_level("WARNING")
    post(web, "My order has not arrived.")
    assert "len=25" in caplog.text
    assert "hash=" in caplog.text


# ---- Settings ----

def test_retries_and_timeout_fit_inside_the_server_limit():
    worst_case = (app_module.API_RETRIES + 1) * app_module.API_TIMEOUT
    assert worst_case < 55  # gunicorn stops a request after 60 seconds