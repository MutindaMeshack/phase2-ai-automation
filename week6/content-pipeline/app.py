"""
Content Pipeline (Flask app)
----------------------------
A business owner types a topic and gets a content package: a blog post, 5 tweets
and a LinkedIn post. The multi-step work is in pipeline.py. This file is the web
part: input checks, usage limits, plain error messages and logging.

Business details come from config.env, and the AI key from .env or the host's
environment variables.

Run locally:
    python week6/content-pipeline/app.py
Then open http://127.0.0.1:5000

On a host such as Render the start command is:
    gunicorn app:app --workers 1 --threads 4 --timeout 120
(one worker, because the usage limits are kept in memory)

Problems are written to logs/app.log. The topic and notes are never logged:
only their length and a short hash, so a repeated failure can be recognised.
"""

import logging
import os
import threading
import time
import uuid
from collections import deque
from datetime import date
from logging.handlers import RotatingFileHandler
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

import pipeline
from settings import ConfigError, load_settings

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / "config.env")
load_dotenv()  # the .env file with the AI key; values already set (by a host or the tests) win


def setup_logging():
    logging.basicConfig(level=logging.INFO)
    if os.getenv("DISABLE_FILE_LOG") == "1":  # used by the tests
        return
    try:
        log_dir = BASE / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(log_dir / "app.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    except OSError:
        logging.warning("Could not create logs/app.log, so logs will only show in this window.")
        return
    handler.setLevel(logging.INFO)
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logging.getLogger().addHandler(handler)


setup_logging()

try:
    SETTINGS = load_settings()
except ConfigError as e:
    raise SystemExit(f"\nSETUP PROBLEM: {e}\n")

# Time limits. A package is four AI calls. No new call starts after TOTAL_BUDGET_SECONDS (in pipeline.py),
# and one call can take up to (API_RETRIES + 1) x API_TIMEOUT. All of that must fit inside the server's limit.
API_TIMEOUT = 20.0
API_RETRIES = 1
SERVER_TIMEOUT = 120  # must match gunicorn's --timeout in the start command


def read_limit(name, default):
    try:
        value = int(os.getenv(name, default))
    except ValueError:
        return default
    return value if value > 0 else default


# A package uses four AI calls or more, so the limits are lower than for a single reply.
DAILY_LIMIT = read_limit("DAILY_LIMIT", 30)
HOURLY_PER_IP = read_limit("HOURLY_PER_IP", 3)

MAX_TOPIC = 300
MAX_AUDIENCE = 200
MAX_NOTES = 3000

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20000  # reject very large request bodies

# Behind a host's proxy, the real visitor address is in X-Forwarded-For.
# Only trust that header when told to: otherwise a visitor could fake it.
if os.getenv("TRUST_PROXY") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

client = anthropic.Anthropic(api_key=SETTINGS.api_key, timeout=API_TIMEOUT, max_retries=API_RETRIES)

_lock = threading.Lock()
_ip_hits = {}  # visitor address -> timestamps of recent requests
_day = {"date": None, "count": 0}


class InputProblem(Exception):
    """The visitor's input is wrong. The message says how, in plain words."""


def fail(message, status):
    return jsonify({"error": message}), status


def check_limits(ip):
    """Return None if the request is allowed, otherwise a message to show the visitor."""
    now = time.time()
    today = date.today().isoformat()  # server date (on a UTC host, midnight is 3 am in Kenya)
    with _lock:
        if _day["date"] != today:
            _day["date"], _day["count"] = today, 0
        if _day["count"] >= DAILY_LIMIT:
            return "Today's limit for content packages has been reached. Please try again tomorrow."

        hits = _ip_hits.setdefault(ip, deque())
        while hits and now - hits[0] > 3600:
            hits.popleft()
        if len(hits) >= HOURLY_PER_IP:
            return "Too many packages were requested in the last hour. Please try again later."

        if len(_ip_hits) > 5000:  # keep memory bounded
            for key in [k for k, v in _ip_hits.items() if not v or now - v[-1] > 3600]:
                del _ip_hits[key]

        hits.append(now)
        _day["count"] += 1
    return None


def release_slot(ip):
    """Give the allowance back when the package could not be made, so a failure costs the visitor nothing."""
    with _lock:
        hits = _ip_hits.get(ip)
        if hits:
            hits.pop()
        if _day["count"] > 0:
            _day["count"] -= 1


def read_field(data, name, label, max_len, required=False, default=""):
    value = data.get(name)
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise InputProblem(f"{label} must be text.")
    value = pipeline.clean(value)
    if not value:
        if required:
            raise InputProblem(f"Please enter {label}.")
        return default
    if len(value) > max_len:
        raise InputProblem(f"{label[0].upper() + label[1:]} is too long. Please keep it under {max_len} characters.")
    return value


def read_choice(data, name, label, allowed, default):
    value = data.get(name)
    if value is None or value == "":
        return default
    if not isinstance(value, str) or value.strip().lower() not in allowed:
        raise InputProblem(f"{label} must be one of: {', '.join(allowed)}.")
    return value.strip().lower()


def build_brief(data):
    """Check the visitor's input and combine it with the business settings. Raises InputProblem."""
    return {
        "topic": read_field(data, "topic", "a topic", MAX_TOPIC, required=True),
        "audience": read_field(data, "audience", "the audience", MAX_AUDIENCE, default=SETTINGS.audience),
        "source_notes": read_field(data, "source_notes", "the notes", MAX_NOTES),
        "tone": read_choice(data, "tone", "Tone", pipeline.TONES, SETTINGS.tone),
        "language": read_choice(data, "language", "Language", pipeline.LANGUAGES, SETTINGS.language),
        "business_name": SETTINGS.business_name,
        "voice": SETTINGS.voice,
    }


@app.after_request
def add_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.errorhandler(Exception)
def handle_error(error):
    if isinstance(error, HTTPException):
        return jsonify({"error": error.description}), error.code
    app.logger.exception("Unexpected error on %s", request.path)
    return jsonify({"error": "Something went wrong. Please try again."}), 500


@app.route("/")
def home():
    return render_template(
        "index.html",
        business_name=SETTINGS.business_name,
        default_audience=SETTINGS.audience,
        default_tone=SETTINGS.tone,
        default_language=SETTINGS.language,
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/package", methods=["POST"])
def make_package():
    request_id = uuid.uuid4().hex[:8]
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return fail('Send JSON like {"topic": "..."}', 400)
    try:
        brief = build_brief(data)
    except InputProblem as problem:
        return fail(str(problem), 400)

    ip = request.remote_addr or "unknown"
    blocked = check_limits(ip)
    if blocked:
        return fail(blocked, 429)

    who = f"rid={request_id} topic: {pipeline.fingerprint(brief['topic'])}"
    started = time.time()
    try:
        package = pipeline.run_pipeline(client, brief)
    except anthropic.AuthenticationError:
        release_slot(ip)
        app.logger.error("%s | Anthropic rejected the API key", who)
        return fail(f"The service is not set up correctly. Please contact {SETTINGS.support_contact}.", 500)
    except anthropic.RateLimitError:
        release_slot(ip)
        app.logger.warning("%s | AI service rate limit, retries used up", who)
        return fail("The AI service is busy. Please try again in a minute.", 503)
    except anthropic.APITimeoutError:
        release_slot(ip)
        app.logger.warning("%s | AI service timed out", who)
        return fail("The AI service took too long to answer. Please try again.", 503)
    except anthropic.APIConnectionError:
        release_slot(ip)
        app.logger.warning("%s | could not reach the AI service", who)
        return fail("Could not reach the AI service. Check your internet and try again.", 503)
    except anthropic.APIStatusError as err:
        release_slot(ip)
        app.logger.error("%s | AI service error, status %s", who, err.status_code)
        return fail("The AI service had a problem. Please try again later.", 502)
    except pipeline.PipelineError as err:
        release_slot(ip)
        app.logger.warning("%s | pipeline stopped at step '%s'", who, err.step)
        return fail(str(err), 503 if err.step == "deadline" else 502)

    # Timing and counts only: the topic, the notes and the content are never logged
    app.logger.info("rid=%s package ok in %.1fs, %s review notes", request_id, time.time() - started,
                    len(package["notes"]))
    return jsonify(package)


if __name__ == "__main__":
    # Local use only. On a host, gunicorn starts the app instead.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False)