# Complaint Reply Drafter: Client Pack

**Original live demo:** https://complaint-reply-ke.onrender.com/
*(This is the Day 20 version. It runs on a free server, so if it has been idle, the first load can take about a minute.)*

A web tool for small businesses that get customer complaints on WhatsApp. Paste the complaint, click Generate Reply, and get a polite draft that acknowledges the problem and offers a clear next step, without blaming anyone or promising things the business hasn't agreed to.

This folder is the **client pack**: the same tool packaged so a business owner can use it without touching the code. Their business name, sign-off, tone and language live in one settings file. It also has automated tests and safe error logging (see [Testing and reliability](#testing-and-reliability)).

## Who it helps
Shops, courier services, Airbnb hosts and restaurants that want to reply well without spending 20 minutes writing each message.

## How it works
1. The page sends the complaint to a Flask API.
2. The API sends it to Claude with a system prompt built from the client's settings. The prompt sets the rules: polite, no blame, no refunds or exact times promised, one clear next step, and a sign-off with the client's name and business.
3. The draft comes back to the page. The owner reviews it, changes anything that is not true for their business, and sends it.

Serious complaints (illness, injury, theft, legal threats) get a short, careful reply with a note telling the owner to handle it personally.

## What makes it client-ready
- **Settings in one file.** `config.env` holds the business name, sign-off, contact line, tone and language. The client never opens the code.
- **Secrets kept apart.** The AI key lives in `.env` (or the host's environment variables), set up by me and not the client.
- **Plain error messages.** A setup mistake or a failed request shows a sentence the client can follow, not a Python error.
- **Documentation for the client.** `CLIENT_GUIDE.md` is a three-step guide and `SERVICE.md` describes what it does, what it replaces and what it costs.
- **Tested and logged.** 32 automated tests, retries and timeouts for the AI service, and an error log that never contains customers' text.

## Settings (`config.env`)
| Setting | Meaning |
|---|---|
| `BUSINESS_NAME` | The business the replies are written for |
| `SIGN_OFF_NAME` | The name that signs each reply |
| `CONTACT_LINE` | Optional line added before the sign-off |
| `TONE` | `friendly`, `formal` or `warm` |
| `LANGUAGE` | `auto` (the customer's language), `english` or `swahili` |
| `SUPPORT_CONTACT` | Who the client contacts if something stops working |

## Files
| File | Purpose |
|---|---|
| `app.py` | The Flask web app and API, with retries, timeouts and logging |
| `settings.py` | Reads and checks the settings, and turns mistakes into plain messages |
| `config.env.example` | Template the client copies to `config.env` and edits |
| `templates/index.html` | The web page |
| `tests/` | Automated tests (`test_app.py`, `test_retries.py`, `conftest.py`) |
| `requirements.txt` | What the app needs to run |
| `requirements-dev.txt` | The same, plus the test tools |
| `CLIENT_GUIDE.md` | One-page, three-step guide for the business owner |
| `SERVICE.md` | Service description and price |
| `logs/errors.log` | Created when the app runs; problems only, never complaint text (kept out of Git) |

## Stack
Python, Flask, Claude (Anthropic API), pytest, HTML and JavaScript. The original version is deployed on Render.

## Run locally
```bash
pip install -r week6/complaint-reply-client-pack/requirements.txt
```
1. Create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=your_key_here
```
2. Copy `week6/complaint-reply-client-pack/config.env.example` to `config.env` in the same folder, and fill in the business details.
3. Start the app:
```bash
python week6/complaint-reply-client-pack/app.py
```
Open http://127.0.0.1:5000

## Testing and reliability
```bash
pip install -r week6/complaint-reply-client-pack/requirements-dev.txt
python -m pytest week6/complaint-reply-client-pack/tests -v
```
The 32 tests replace the AI with a fake, so they run in seconds, cost nothing and need no API key. They cover:
- normal, empty, blank, too-long and wrongly shaped input
- special characters, Swahili, Arabic and emoji
- every kind of AI failure (bad key, rate limit, timeout, no connection, server error, empty reply)
- the daily and hourly usage limits
- the logs
- the retry behaviour of the AI client

**Bugs the tests found.** The first run had 4 failures in the app, and each was a real bug:
1. A failed AI call still used up the visitor's daily and hourly allowance. Fixed: the allowance is given back when the AI fails.
2. An unexpected crash returned an HTML error page that the web page cannot read. Fixed: every error now returns a plain JSON message.
3. The retry and timeout settings were not named, and could add up to the 60 seconds the server allows. Fixed: `API_TIMEOUT` and `API_RETRIES` are set at the top of `app.py`, and a test checks the worst case stays under 55 seconds.
4. Failures were not logged. Fixed: `logs/errors.log` records the time, a request id, the input's length and a short hash, and the reason.

After the fixes, all 32 tests pass.

**Retries and timeouts.** The AI client retries rate limits, server errors and connection problems by itself, up to 2 times with a growing pause. Each attempt is limited to 15 seconds. Two tests prove that it retries and then gives up. A timeout gets its own message: "The AI service took too long to answer."

## Example
![Complaint Reply Drafter showing a draft reply](complaint-reply-example.png)

## Protecting the tool
- The API key lives only in `.env` or the host's environment settings and never reaches the browser.
- Each visitor is limited per hour, and there is a daily cap, so a public link can't run up a large bill. A failed request does not use up the allowance.
- Complaints are limited to 1,000 characters. The complaint text is never stored or logged. Normal replies log only token counts and timing. Failures log a request id and the complaint's length and a short hash, which is enough to recognise the same input failing twice without keeping it. A test checks this.
- `config.env` (the real business details) and `logs/` are kept out of Git.

## Limits
- It's an AI draft, so the owner must read it before sending. It may get facts or Swahili wording wrong, and the wording varies a little between runs (for example "we" in one draft and "I" in another).
- It doesn't know the business's policies, so it never promises refunds or times.
- Complaints are sent to the Claude API. Do not paste phone numbers or other personal details.
- It is written for English and Swahili. Other languages are passed through to the AI but are not part of what I promise.
- The limits are kept in memory, so they reset when the app restarts, and it runs as one worker.
- A free host sleeps when idle, which may not suit a paying client.