"""Poultry health helper: the web page and its one API route.

Run it:   python week7/poultry-triage/app.py
On Render: gunicorn app:app --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT
"""
import logging
import os
import threading
import time
import uuid
from logging.handlers import RotatingFileHandler
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")

import triage  # noqa: E402  (after .env is loaded)
import vets  # noqa: E402
from images import MAX_IMAGE_BYTES, PhotoProblem, prepare_image  # noqa: E402
from messages import LANGUAGES, say  # noqa: E402
from red_flags import find_red_flags  # noqa: E402

log = logging.getLogger("app")

# One request is at most a photo plus some text. Anything bigger is refused early.
MAX_REQUEST_BYTES = MAX_IMAGE_BYTES + 200_000
SERVER_TIMEOUT = 120  # gunicorn --timeout; the triage time budget plus retries must stay below this

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_BYTES
if os.environ.get("TRUST_PROXY") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)


def setup_logging():
    root = logging.getLogger()
    if getattr(root, "_poultry_ready", False):
        return
    root.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    root.addHandler(console)
    if os.environ.get("DISABLE_FILE_LOG") != "1":
        (HERE / "logs").mkdir(exist_ok=True)
        handler = RotatingFileHandler(HERE / "logs" / "app.log", maxBytes=500_000,
                                      backupCount=3, encoding="utf-8")
        handler.setFormatter(fmt)
        root.addHandler(handler)
    root._poultry_ready = True


setup_logging()


# ---------------------------------------------------------------- usage limits

def read_limit(name: str, default: int) -> int:
    try:
        value = int(os.environ.get(name, default))
    except ValueError:
        return default
    return value if value > 0 else default


class LimitReached(Exception):
    def __init__(self, kind):
        super().__init__(kind)
        self.kind = kind  # "daily" or "hourly"


_lock = threading.Lock()
_daily = {"day": None, "count": 0}
_by_ip = {}


def check_limits(ip: str, now=None):
    """Use up one slot, or raise LimitReached. Returns a token for release_slot."""
    now = now if now is not None else time.time()
    today = time.strftime("%Y-%m-%d", time.gmtime(now))
    with _lock:
        if _daily["day"] != today:
            _daily["day"], _daily["count"] = today, 0
        recent = [t for t in _by_ip.get(ip, []) if now - t < 3600]
        if _daily["count"] >= read_limit("DAILY_LIMIT", 30):
            raise LimitReached("daily")
        if len(recent) >= read_limit("HOURLY_PER_IP", 5):
            raise LimitReached("hourly")
        recent.append(now)
        _by_ip[ip] = recent
        _daily["count"] += 1
    return now


def release_slot(ip: str, token):
    """Give the slot back when the work failed, so a failure never costs the farmer an allowance."""
    with _lock:
        if token in _by_ip.get(ip, []):
            _by_ip[ip].remove(token)
            _daily["count"] = max(0, _daily["count"] - 1)


# ---------------------------------------------------------------- the AI client

_client = None


def get_client():
    global _client
    if _client is None:
        _client = triage.make_client()
    return _client


# ---------------------------------------------------------------- helpers

def error_json(message, status, **extra):
    body = {"error": message}
    body.update(extra)
    return jsonify(body), status


def vet_help(call_vet_today: bool, language: str):
    """Vets from vets.csv when the case is urgent; a general message while the list is empty."""
    if not call_vet_today:
        return None
    found = vets.load_vets()
    return {"vets": found, "fallback": None if found else say("no_vets", language)}


def client_ip():
    return request.remote_addr or "unknown"


# ---------------------------------------------------------------- routes

@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    return render_template("index.html", farm_name=os.environ.get("FARM_NAME", "Your Farm"))


@app.route("/api/triage", methods=["POST"])
def api_triage():
    rid = uuid.uuid4().hex[:8]
    started = time.time()
    language = (request.form.get("language") or "en").strip().lower()
    if language not in LANGUAGES:
        return error_json(say("bad_language"), 400)

    try:
        symptoms = triage.clean_symptoms(request.form.get("symptoms", ""), language)
    except triage.InputProblem as err:
        return error_json(str(err), 400)

    image = None
    upload = request.files.get("photo")
    if upload and upload.filename:
        try:
            image = prepare_image(upload.read(MAX_IMAGE_BYTES + 1), language)
        except PhotoProblem as err:
            return error_json(str(err), 400)

    ip = client_ip()
    try:
        token = check_limits(ip)
    except LimitReached as hit:
        # Even when the helper is out of allowance, the free red-flag check still runs.
        flags = find_red_flags(symptoms, language)
        urgent = bool(flags)
        log.info("rid=%s %s limit reached (%s), red flags: %s", rid, triage.fingerprint(symptoms),
                 hit.kind, [f["id"] for f in flags] or "none")
        notes = ([say("vet_today", language)] if urgent else []) + [say("always", language)]
        return error_json(say(f"limit_{hit.kind}", language), 429,
                          call_vet_today=urgent, red_flags=[f["reason"] for f in flags],
                          notes=notes, vet_help=vet_help(urgent, language))

    try:
        result = triage.triage(get_client(), symptoms, image=image, language=language)
    except triage.InputProblem as err:
        release_slot(ip, token)
        return error_json(str(err), 400)
    except Exception as err:
        release_slot(ip, token)
        return handle_ai_failure(err, rid, symptoms, language)

    if result["analysis"] is None:  # red flags came back, but the AI did not
        release_slot(ip, token)
    result["vet_help"] = vet_help(result["call_vet_today"], language)
    analysis = result["analysis"] or {}
    log.info("rid=%s %s | photo=%s | language=%s | vet=%s | confidence=%s | %.1fs",
             rid, triage.fingerprint(symptoms), "yes" if image else "no", language,
             result["call_vet_today"], analysis.get("confidence", "none"), time.time() - started)
    return jsonify(result)


def handle_ai_failure(err, rid, symptoms, language):
    import anthropic

    log.warning("rid=%s %s failed: %s", rid, triage.fingerprint(symptoms), type(err).__name__)
    if isinstance(err, triage.ConfigError):
        return error_json(str(err), 500)
    if isinstance(err, triage.TriageError):
        return error_json(say("busy" if err.code == "deadline" else "failed", language),
                          503 if err.code == "deadline" else 502)
    if isinstance(err, anthropic.AuthenticationError):
        return error_json(say("failed", language), 500)
    if isinstance(err, (anthropic.RateLimitError, anthropic.APITimeoutError, anthropic.APIConnectionError)):
        return error_json(say("busy", language), 503)
    if isinstance(err, anthropic.APIStatusError):
        return error_json(say("failed", language), 502)
    return error_json(say("failed", language), 500)


@app.errorhandler(Exception)
def any_error(err):
    if isinstance(err, HTTPException):
        if err.code == 413:
            return error_json(say("photo_big", "en") + " / " + say("photo_big", "sw"), 413)
        return error_json(err.description, err.code)
    log.exception("unexpected error")
    return error_json(say("failed", "en"), 500)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host=os.environ.get("APP_HOST", "127.0.0.1"), port=port, debug=False)