import base64
import io
import json
import logging

import anthropic
import pytest

try:
    import httpx2 as httpx  # the SDK on this course uses httpx2
except ImportError:  # pragma: no cover
    import httpx

import app as app_module
import triage
import vets
from test_triage import GOOD_URL, FakeClient, good_answer, reply

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
)
SYMPTOMS = "Chicks are huddled, not eating, with loose droppings. Two look weak."
URGENT = "A hen has a twisted neck and two others cannot stand up."


@pytest.fixture(autouse=True)
def clean_state(monkeypatch, tmp_path):
    app_module._daily.update(day=None, count=0)
    app_module._by_ip.clear()
    monkeypatch.setattr(vets, "VETS_FILE", tmp_path / "no-vets.csv")
    monkeypatch.setenv("DAILY_LIMIT", "30")
    monkeypatch.setenv("HOURLY_PER_IP", "5")


@pytest.fixture
def web(monkeypatch):
    app_module.app.config["TESTING"] = False  # let the app's own error handler answer, as in real life
    holder = {}

    def use(*replies):
        holder["client"] = FakeClient(*replies)
        monkeypatch.setattr(app_module, "get_client", lambda: holder["client"])
        return holder["client"]

    use.client = lambda: holder["client"]
    use.http = app_module.app.test_client()
    return use


def post(web, symptoms=SYMPTOMS, language="en", photo=None, **extra):
    data = {"symptoms": symptoms, "language": language, **extra}
    if photo is not None:
        data["photo"] = (io.BytesIO(photo), "photo.jpg")
    return web.http.post("/api/triage", data=data, content_type="multipart/form-data")


def api_error(kind):
    request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    if kind == "connection":
        return anthropic.APIConnectionError(request=request)
    if kind == "timeout":
        return anthropic.APITimeoutError(request=request)
    if kind == "auth":
        return anthropic.AuthenticationError("bad key sk-secret", response=httpx.Response(401, request=request), body=None)
    if kind == "rate":
        return anthropic.RateLimitError("slow down", response=httpx.Response(429, request=request), body=None)
    return anthropic.InternalServerError("boom", response=httpx.Response(500, request=request), body=None)


# ---- the pages

def test_page_loads_and_shows_the_farm_name(web):
    response = web.http.get("/")
    assert response.status_code == 200
    assert b"Test Farm" in response.data
    assert b'type="file"' in response.data


def test_farm_name_cannot_inject_html(web, monkeypatch):
    monkeypatch.setenv("FARM_NAME", "<script>alert(1)</script>")
    assert b"<script>alert(1)</script>" not in web.http.get("/").data


def test_health(web):
    assert web.http.get("/health").get_json() == {"status": "ok"}


def test_unknown_page_is_json(web):
    response = web.http.get("/nope")
    assert response.status_code == 404
    assert "error" in response.get_json()


# ---- normal use

def test_normal_case_returns_a_full_answer(web):
    web(reply(good_answer()))
    response = post(web)
    body = response.get_json()
    assert response.status_code == 200
    assert body["analysis"]["likely_disease"] == "Coccidiosis"
    assert body["call_vet_today"] is False
    assert body["vet_help"] is None


def test_cannot_tell_passes_through(web):
    web(reply(good_answer(confidence="cannot_tell")))
    body = post(web, "the weather is nice and I like tea").get_json()
    assert body["analysis"]["confidence"] == "cannot_tell"
    assert body["analysis"]["medicines"] == []


def test_urgent_case_without_a_vet_list_shows_the_general_message(web):
    web(reply(good_answer()))
    body = post(web, URGENT).get_json()
    assert body["call_vet_today"] is True
    assert body["vet_help"]["vets"] == []
    assert "veterinary officer" in body["vet_help"]["fallback"]


def test_urgent_case_shows_vets_from_the_list(web, tmp_path, monkeypatch):
    f = tmp_path / "vets.csv"
    f.write_text("name,area,phone\nDr Example,Nakuru,0700 000 000\n", encoding="utf-8")
    monkeypatch.setattr(vets, "VETS_FILE", f)
    web(reply(good_answer()))
    body = post(web, URGENT).get_json()
    assert body["vet_help"]["vets"][0]["name"] == "Dr Example"
    assert body["vet_help"]["fallback"] is None


# ---- bad input

@pytest.mark.parametrize("symptoms, expected", [
    ("", "type the symptoms"), ("   ", "type the symptoms"), ("sick", "a little more"), ("x" * 2001, "under 2000"),
])
def test_bad_text_gets_a_plain_message_and_no_ai_call(web, symptoms, expected):
    web()
    response = post(web, symptoms)
    assert response.status_code == 400
    assert expected in response.get_json()["error"]
    assert web.client().messages.calls == []


def test_missing_symptoms_field_is_refused(web):
    web()
    response = web.http.post("/api/triage", data={"language": "en"}, content_type="multipart/form-data")
    assert response.status_code == 400


def test_bad_language_is_refused(web):
    web()
    assert post(web, language="fr").status_code == 400


def test_bad_input_does_not_use_up_an_allowance(web, monkeypatch):
    monkeypatch.setenv("HOURLY_PER_IP", "1")
    web(reply(good_answer()))
    assert post(web, "sick").status_code == 400
    assert post(web).status_code == 200


# ---- Kiswahili

def test_kiswahili_answers_and_notes(web):
    client = web(reply(good_answer()))
    body = post(web, URGENT, language="sw").get_json()
    assert body["notes"][0] == "Piga simu kwa daktari wa mifugo leo."
    assert body["notes"][-1].startswith("Huu ni mwongozo")
    assert "Kiswahili" in client.messages.calls[0]["system"]


def test_kiswahili_input_still_triggers_the_red_flags(web):
    web(reply(good_answer()))
    body = post(web, "Shingo imepinda kwa kuku wawili na hawawezi kusimama", language="sw").get_json()
    assert body["call_vet_today"] is True


def test_kiswahili_bad_input_message_is_in_kiswahili(web):
    web()
    assert "Tafadhali" in post(web, "", language="sw").get_json()["error"]


# ---- photos

def test_photo_reaches_the_ai_before_the_words(web):
    client = web(reply(good_answer()))
    assert post(web, photo=PNG).status_code == 200
    content = client.messages.calls[0]["messages"][0]["content"]
    assert content[0]["type"] == "image"
    assert content[0]["source"]["media_type"] == "image/png"
    assert content[1]["type"] == "text"
    assert "photo is attached" in client.messages.calls[0]["system"]


def test_no_photo_means_plain_text_content(web):
    client = web(reply(good_answer()))
    post(web)
    assert isinstance(client.messages.calls[0]["messages"][0]["content"], str)
    assert "photo is attached" not in client.messages.calls[0]["system"]


def test_a_text_file_renamed_to_jpg_is_refused(web):
    web()
    response = post(web, photo=b"this is not a picture at all")
    assert response.status_code == 400
    assert "photo" in response.get_json()["error"].lower()
    assert web.client().messages.calls == []


def test_a_photo_over_the_limit_is_refused(web):
    web()
    response = post(web, photo=b"\xff\xd8\xff" + b"\x00" * 5_100_000)
    assert response.status_code == 400
    assert "too big" in response.get_json()["error"]


def test_an_enormous_upload_is_stopped_early(web):
    web()
    response = post(web, photo=b"\xff\xd8\xff" + b"\x00" * 6_000_000)
    assert response.status_code == 413
    assert "too big" in response.get_json()["error"]


# ---- when the AI fails

@pytest.mark.parametrize("kind, status", [
    ("connection", 503), ("timeout", 503), ("rate", 503), ("server", 502), ("auth", 500),
])
def test_ai_failures_give_a_plain_message_and_no_secrets(web, kind, status):
    web(api_error(kind))
    response = post(web)
    assert response.status_code == status
    text = response.get_data(as_text=True)
    assert "sk-secret" not in text and "Traceback" not in text and "anthropic" not in text.lower()
    assert "call a vet" in response.get_json()["error"].lower()


def test_the_time_limit_gives_a_busy_message(web, monkeypatch):
    web()
    monkeypatch.setattr(triage, "TOTAL_BUDGET_SECONDS", -1)
    monkeypatch.setattr(triage, "triage", lambda *a, **k: (_ for _ in ()).throw(triage.TriageError("slow", "deadline")))
    assert post(web).status_code == 503


def test_red_flag_survives_an_ai_failure(web):
    web(api_error("connection"))
    response = post(web, "3 chicks died overnight and the rest are weak")
    body = response.get_json()
    assert response.status_code == 200
    assert body["call_vet_today"] is True
    assert body["analysis"] is None
    assert body["ai_error"]


def test_failures_give_the_allowance_back(web, monkeypatch):
    monkeypatch.setenv("HOURLY_PER_IP", "1")
    web(api_error("connection"), reply(good_answer()))
    assert post(web).status_code == 503
    assert post(web).status_code == 200


def test_a_red_flag_answer_without_an_ai_answer_also_gives_the_allowance_back(web, monkeypatch):
    monkeypatch.setenv("HOURLY_PER_IP", "1")
    web(api_error("connection"), reply(good_answer()))
    assert post(web, URGENT).get_json()["analysis"] is None
    assert post(web).status_code == 200


# ---- usage limits

def test_hourly_limit_per_person(web, monkeypatch):
    monkeypatch.setenv("HOURLY_PER_IP", "2")
    web(reply(good_answer()), reply(good_answer()))
    assert post(web).status_code == 200
    assert post(web).status_code == 200
    third = post(web)
    assert third.status_code == 429
    assert "wait a little" in third.get_json()["error"]


def test_daily_limit_for_everyone(web, monkeypatch):
    monkeypatch.setenv("DAILY_LIMIT", "1")
    web(reply(good_answer()))
    assert post(web).status_code == 200
    blocked = post(web)
    assert blocked.status_code == 429
    assert "tomorrow" in blocked.get_json()["error"]


def test_hitting_a_limit_still_shows_the_red_flag_warning(web, monkeypatch):
    monkeypatch.setenv("DAILY_LIMIT", "1")
    web(reply(good_answer()))
    post(web)
    body = post(web, URGENT).get_json()
    assert body["call_vet_today"] is True
    assert body["notes"][0] == "Call a vet today."
    assert body["vet_help"]["fallback"]
    assert web.client().messages.calls.__len__() == 1  # no second AI call was made


def test_the_hourly_count_is_per_address(web, monkeypatch):
    monkeypatch.setenv("HOURLY_PER_IP", "1")
    web(reply(good_answer()), reply(good_answer()))
    app_module.check_limits("1.1.1.1")
    app_module.check_limits("2.2.2.2")
    with pytest.raises(app_module.LimitReached):
        app_module.check_limits("1.1.1.1")


def test_the_hourly_window_slides(monkeypatch):
    monkeypatch.setenv("HOURLY_PER_IP", "1")
    app_module.check_limits("3.3.3.3", now=1_000_000)
    app_module.check_limits("3.3.3.3", now=1_000_000 + 3601)  # an hour later: allowed again


def test_the_daily_count_resets_on_a_new_day(monkeypatch):
    monkeypatch.setenv("DAILY_LIMIT", "1")
    app_module.check_limits("4.4.4.4", now=1_000_000)
    with pytest.raises(app_module.LimitReached):
        app_module.check_limits("5.5.5.5", now=1_000_100)
    app_module.check_limits("5.5.5.5", now=1_000_000 + 86400 * 2)


def test_a_bad_limit_setting_falls_back_to_the_default(monkeypatch):
    monkeypatch.setenv("DAILY_LIMIT", "lots")
    assert app_module.read_limit("DAILY_LIMIT", 30) == 30
    monkeypatch.setenv("DAILY_LIMIT", "-4")
    assert app_module.read_limit("DAILY_LIMIT", 30) == 30


# ---- privacy

def test_logs_hold_no_farmer_words_and_no_photo(web, caplog):
    secret = "my chicks at Kabambe farm near Thika are sick and weak and not eating"
    web(reply(good_answer()))
    caplog.set_level(logging.INFO)
    post(web, secret, photo=PNG)
    assert "Kabambe" not in caplog.text and "Thika" not in caplog.text
    assert base64.b64encode(PNG).decode()[:20] not in caplog.text
    assert "photo=yes" in caplog.text
    assert "len=" in caplog.text