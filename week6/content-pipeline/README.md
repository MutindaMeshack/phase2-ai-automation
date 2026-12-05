# Content Pipeline

Turns one topic into a blog post, five tweets and a LinkedIn post, written in a business's own voice.

**What it does:** The owner types a topic and a few facts about the business, and gets a content package to review and publish.

**Live demo:** https://content-pipeline-yyhx.onrender.com
(Free hosting, so the first load after a quiet spell can take about a minute. It runs on a demo business with a daily limit, so it may stop if the limit is used up.)

**Who it helps:** Small businesses and freelance marketers in Kenya who need regular social media and blog content but have little time to write it.

**Problem it solves:** Writing a blog post and matching social posts by hand takes time that many small business owners do not have. This gives a checked first draft in about 15 to 30 seconds, and tells the owner what to check before publishing.

![Content Pipeline showing a blog post, tweets and a LinkedIn post](content-pipeline-example.jpg)

## How it works
It is a multi-step workflow. Each step is a separate AI call, and each answer is checked before the next step runs.

1. **Plan:** a title, an angle and 3 to 5 key points (checked as JSON).
2. **Blog post:** written from the plan (checked for length, and for being cut off).
3. **Tweets:** five different tweets (checked for count, 280 characters each, at most 2 hashtags, no duplicates).
4. **LinkedIn post:** written from the plan and the blog post (checked for length, hashtags, and being cut off).

If a check fails, the step is asked once more and told exactly what was wrong. If it fails again, the tool stops and says which step failed, instead of showing a broken result.

After the four steps, the tool lists what the owner must check: any numbers that were not in the input, and any `[ADD ...]` placeholders. The AI is told to write a placeholder when it needs a detail (a price, a phone number) that it was not given.

## Settings (`config.env`)
| Setting | Meaning |
|---|---|
| `BUSINESS_NAME` | The business the content is written for |
| `VOICE` | One line on how the business sounds (optional) |
| `TONE` | `professional`, `friendly` or `energetic` |
| `LANGUAGE` | `english` or `swahili` |
| `DEFAULT_AUDIENCE` | Who the content is for, unless the visitor types something else |
| `SUPPORT_CONTACT` | Who to contact if something stops working |

The tone, language and audience can also be changed on the page for each package.

## Files
| File | Purpose |
|---|---|
| `app.py` | The Flask web app and API: input checks, usage limits, plain error messages, logging |
| `pipeline.py` | The four-step workflow, its checks and the review notes |
| `settings.py` | Reads and checks the settings, with plain error messages |
| `templates/index.html` | The web page |
| `tests/` | 75 automated tests |
| `config.env.example` | Template for the business settings |
| `.env.example` | Template for the API key |
| `requirements.txt` | What the app needs to run (including `gunicorn` for the host) |
| `requirements-dev.txt` | The same, plus the test tools |
| `logs/app.log` | Created when the app runs; kept out of Git |

## Run locally
```bash
pip install -r week6/content-pipeline/requirements.txt
```
1. Create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=your_key_here
```
2. Copy `week6/content-pipeline/config.env.example` to `config.env` in the same folder, and fill in the business details.
3. Start the app:
```bash
python week6/content-pipeline/app.py
```
Open http://127.0.0.1:5000

## Deploying to Render
| Setting | Value |
|---|---|
| Root Directory | `week6/content-pipeline` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT` |

Environment variables (set in Render, never in the code): `ANTHROPIC_API_KEY`, `BUSINESS_NAME`, `TONE`, `LANGUAGE`, `DEFAULT_AUDIENCE`, `SUPPORT_CONTACT`, `TRUST_PROXY=1` (so the hourly limit works per visitor behind Render's proxy) and optionally `DAILY_LIMIT` and `HOURLY_PER_IP`.

It runs with one worker, because the usage limits are kept in memory. The 120-second timeout leaves room for a package, which takes about 15 to 30 seconds.

## Testing
```bash
pip install -r week6/content-pipeline/requirements-dev.txt
python -m pytest week6/content-pipeline/tests -v
```
The 75 tests replace the AI with a fake, so they run in seconds, cost nothing and need no API key. They cover the whole workflow, second tries after a failed check, answers that were cut off, bad JSON, invalid input, special characters, Swahili, Arabic and emoji, every kind of AI failure, the usage limits, the logs, the settings and the web page.

## Reliability and safety
- **Checked steps.** No step passes on to the next without passing its check.
- **Cut-off detection.** An answer that stops because it ran out of room is detected and asked again, not shown as finished.
- **Time limits.** No new AI call starts after 60 seconds. Each call has its own timeout and one automatic retry. The server allows 120 seconds, and a test checks that the numbers fit.
- **Usage limits.** 30 packages a day and 3 an hour per visitor by default. A package that fails does not use up the visitor's allowance.
- **Privacy.** The topic, the notes and the content are never logged. Only timings, token counts and, for failures, a request id with the input's length and a short hash. `logs/` and `config.env` are kept out of Git.
- **Untrusted text.** The topic and notes are placed between tags and the AI is told to treat them as material, not instructions. On the page, the AI's text is added with `textContent`, so it cannot run as code.
- **No URL input, on purpose.** A public app that fetches any web address a visitor types can be used to reach private addresses on the server, and rewriting other people's articles raises copyright problems. The owner pastes their own facts instead.

## What testing with the real AI found
- **Answers were being cut off.** In an early run the LinkedIn post stopped in the middle of a word, and the length checks did not notice. I added a check for the AI stopping early and raised the token limits (the AI now uses about a third of them or less).
- **Six real runs after the fix** took 14 to 27 seconds, with no second tries.
- **Mixed voice.** The blog addressed the reader as the shop while the tweets spoke as the shop. A rule to always write as the business, saying "we" and "you", fixed it.
- **The AI invented claims.** The first draft said "many of our customers started with one small pack", which was not in the facts given. I tightened the rules, and that claim disappeared. But smaller unsupported details still appear, for example "there is no shop to visit" in English, and in Swahili a line saying delivery time may vary by area. A rule lowers the risk without removing it, so the owner must read everything before publishing.
- **Swahili.** A Swahili package completed with all checks passing, in about 22 seconds. It needs review by a Swahili speaker before publishing, and it shows the same kind of unsupported detail as the English version.

## Limits
- It's an AI draft. It can get facts wrong, and the number and placeholder checks do not catch every invented statement.
- Written for English and Swahili. Swahili should be checked by a Swahili speaker before publishing.
- The notes are sent to the Claude API. Do not paste customers' personal details.
- The usage limits are kept in memory, so they reset when the app restarts, and it runs as one worker.
- A free host sleeps when idle, so the first load can take about a minute.

## What I would add next
- A fifth step that lists every statement in the content that is not supported by the facts the owner gave.
- Safe URL input for the owner's own pages (blocking private addresses, with size and time limits).
- Saving past packages, and settings for more than one client.