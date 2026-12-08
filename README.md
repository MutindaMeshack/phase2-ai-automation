# Phase II: AI Automation

My work from the AI Masterclass 2 program (Automate and Monetize AI Skills): working with APIs, AI, web apps, file automation, web scraping and a full client project, one project at a time.

## Live demos
| App | What it does | Link |
|---|---|---|
| Poultry Health Helper | Farmers describe sick birds (and add a photo) and get likely problem, precautions and questions for the vet, in English or Kiswahili. Fixed red-flag rules and safety checks. Simulated client: Kabambe Poultry Farm | [Live demo](https://poultry-triage.onrender.com/) |
| Content Pipeline | Turns a topic into a blog post, five tweets and a LinkedIn post, with checks on every step | [Live demo](https://content-pipeline-yyhx.onrender.com/) |
| Complaint Reply Drafter | Turns a customer complaint into a polite reply draft | [Live demo](https://complaint-reply-ke.onrender.com/) |
| Egg Production Tracker | Flask app with a REST API and a password-protected web page | [Live demo](https://egg-tracker-guss.onrender.com/) |

The free host sleeps when idle, so the first load can take about a minute. The AI demos have daily usage limits, so they may pause if the limit is used up. Login details for the egg tracker are available on request. The Poultry Health Helper gives guidance, not a diagnosis, and does not replace a vet.

## Featured projects
| Project | What it does | Folder |
|---|---|---|
| Poultry Health Triage Assistant | A client project: web page with photo upload, English and Kiswahili, researched answers with source checks, fixed red-flag rules the AI cannot override, usage limits, privacy-safe logs and 164 tests. Delivered as a package with README, user guide and walkthrough script (simulated client) | [week7/poultry-triage](week7/poultry-triage) |
| Content Pipeline | A multi-step AI workflow: topic in, blog post, five tweets and a LinkedIn post out. Each step is checked, with 75 tests, a time limit and a review box for claims that need checking | [week6/content-pipeline](week6/content-pipeline) |
| Complaint Reply Drafter | A deployed AI web app that drafts replies to customer complaints | [week4/complaint-reply](week4/complaint-reply) |
| Egg Production Tracker | REST API (GET, POST, PUT, DELETE) plus a web page with login | [week4/egg-tracker](week4/egg-tracker) |
| Invoice Reminder Tool | Drafts polite reminders for overdue invoices from an Excel sheet and runs on a schedule | [week5/invoice-reminders](week5/invoice-reminders) |
| Shop Daily Sales Email | Builds an HTML sales report and emails it on a schedule | [week5/shop-sales-emailer](week5/shop-sales-emailer) |
| Job Trend Scraper | Collects listings from a practice site into a CSV, with robots.txt checks and a delay between requests | [week5/job-trend-scraper](week5/job-trend-scraper) |
| Document Sorter | Sorts and backs up files, with preview mode and logging | [week5/document-sorter](week5/document-sorter) |
| Chama FAQ Bot | Answers chama members' questions from a knowledge base | [week3/chama-bot](week3/chama-bot) |
| Tea Harvest Weather Agent | A tool-using AI agent that checks weather for harvest decisions | [week3/tea-harvest-agent](week3/tea-harvest-agent) |
| Customer Balance Lookup | A Flask web tool for a hardware shop | [week4/hardware-balance](week4/hardware-balance) |
| Dairy Co-op Payment Calculator | Calculates member payments for a dairy co-op (simulated client project) | [week2/dairy-calculator](week2/dairy-calculator) |
| KES Currency Tracker | A command-line tool that converts KES to USD, EUR and GBP with live rates | [week1/kes-currency-tracker](week1/kes-currency-tracker) |
| Travel Weather Tool | Chains two APIs: live weather, then country facts, saved to JSON | [week1/day3_travel_info.py](week1/day3_travel_info.py) |
| Country Info Web Page | A browser page using `fetch()` with loading and error states | [week1/day4_fetch.html](week1/day4_fetch.html) |

## Progress

### Week 1: APIs
- **Day 1:** What APIs are; first API call with Python `requests` (Open-Meteo weather)
- **Day 2:** API keys, `.env` files, error handling (OpenWeatherMap, ExchangeRate-API)
- **Day 3:** Command-line tool chaining two APIs, saving responses to JSON
- **Day 4:** Fetch API in JavaScript, async/await, loading and error states in the browser
- **Day 5:** Project: [Kenyan Business Currency Tracker](week1/kes-currency-tracker)

### Week 2: Client skills
- **Days 6 to 9:** Reading briefs, writing proposals, delivering work, scope and payment terms (writing exercises)
- **Day 10:** Full client cycle on a simulated brief: [Dairy Co-op Payment Calculator](week2/dairy-calculator) and [client messages](week2/day10_client_cycle.md)

### Week 3: AI with the Anthropic API
- **Day 11:** First AI API call with the Anthropic SDK; [SACCO Member Assistant](week3/sacco-assistant)
- **Day 12:** Prompt engineering (system prompts, few-shot, structured JSON); [Property Inquiry Extractor](week3/property-extractor)
- **Day 13:** Chatbot with conversation memory, rolling window, streaming and logs; [Kisumu Pharmacy Chatbot](week3/pharmacy-chatbot)
- **Day 14:** Function calling and a tool-using agent; [Tea Harvest Weather Agent](week3/tea-harvest-agent)
- **Day 15:** Project: [Chama FAQ Bot](week3/chama-bot)

### Week 4: Web apps and deployment
- **Day 16:** Flask basics (routes, JSON, status codes); [Customer Balance Lookup](week4/hardware-balance)
- **Day 17:** REST API with Flask (GET, POST, PUT, DELETE, API key from `.env`); [Egg Production Tracker API](week4/egg-tracker)
- **Day 18:** Connecting a browser frontend to a Flask backend (fetch, loading and error states, login session)
- **Day 19:** Deploying to Render with gunicorn and environment variables; the egg tracker goes live
- **Day 20:** Project: [Complaint Reply Drafter](week4/complaint-reply), a deployed AI web app with rate limits

### Week 5: Automation and scraping
- **Day 21:** File automation (move, rename, backup, preview mode, logging); [Document Sorter](week5/document-sorter)
- **Day 22:** Web scraping basics (`requests`, BeautifulSoup, robots.txt, CSV); [Job Trend Scraper](week5/job-trend-scraper)
- **Day 23:** Email and notification automation (`smtplib`, Gmail App Password, HTML reports, scheduling); [Shop Daily Sales Email](week5/shop-sales-emailer)
- **Day 25:** Project: [Invoice Reminder Tool](week5/invoice-reminders), drafts polite reminders for overdue invoices from an Excel sheet and runs on a schedule

### Week 6: Advanced AI applications
- **Day 26:** Working with documents (PDF text extraction, chunking, Word reports, document Q&A); [PDF Question Answerer](week6/pdf-qa)
- **Day 27:** Multi-step AI workflows (chained calls, checking each step, checkpoints and resume); [Brief Workflow](week6/brief-workflow)
- **Day 28:** Productizing an AI app (config files, plain-language errors, client guide, service description); [Complaint Reply Client Pack](week6/complaint-reply-client-pack)
- **Day 29:** Testing and reliability (pytest, fakes for the AI, retries and timeouts, safe error logging); tests added to the [Complaint Reply Client Pack](week6/complaint-reply-client-pack)
- **Day 30:** Project: [Content Pipeline](week6/content-pipeline), a multi-step AI app (plan, blog post, five tweets, LinkedIn post) with checks on every step, cut-off detection, a time limit, usage limits, 75 tests and a web page. Deployed on Render: [live demo](https://content-pipeline-yyhx.onrender.com/)

### Week 7: Client project
- **Day 31:** Scoping a client project (brief, risks, milestones, price, sign-off email); [Poultry Health Triage Assistant](week7/poultry-triage) for Kabambe Poultry Farm (simulated client)
- **Day 32:** Building the core (fixed red-flag rules, researched triage with source checks, 84 tests)
- **Day 33:** Completing and testing: web page, photo upload, English and Kiswahili, usage limits, logging, 164 automated tests; [week7/poultry-triage](week7/poultry-triage)
- **Day 34:** Deployed to Render and wrote the client delivery package. Live: [poultry-triage.onrender.com](https://poultry-triage.onrender.com) · [week7/poultry-triage-delivery](week7/poultry-triage-delivery)
- **Day 35:** Delivery message, feedback request and retrospective; [DELIVERY.md](week7/poultry-triage/DELIVERY.md) and [RETROSPECTIVE.md](week7/RETROSPECTIVE.md)

### Week 8: Launch your AI development service
- **Day 36:** Service positioning: one-sentence service, three client types and ideal client; [week8/SERVICE.md](week8/SERVICE.md)
- **Day 37:** Upwork profile: specialist headline, outcome-led overview and five portfolio projects; [week8/day37-README.md](week8/day37-README.md)
- **Day 38:** Pricing model: three services, three tiers each, value-based quoting and the projects I will not take; [week8/day38-README.md](week8/day38-README.md)

## Setup
```bash
pip install requests python-dotenv anthropic flask beautifulsoup4 openpyxl pypdf python-docx pytest gunicorn
```

Create a `.env` file in the project root (see `.env.example`). It is never committed.
```
OPENWEATHER_API_KEY=your_key_here
EXCHANGE_API_KEY=your_key_here
COUNTRIES_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
ORDERS_API_KEY=your_key_here
EGGS_API_KEY=your_key_here
EGGS_ADMIN_PASSWORD=your_value_here
FLASK_SECRET_KEY=your_key_here
GMAIL_ADDRESS=your_address_here
GMAIL_APP_PASSWORD=your_app_password_here
REPORT_TO=where_to_send_the_report
```
Optional: `DAILY_LIMIT` and `HOURLY_PER_IP` set the usage limits for the complaint reply app, the content pipeline and the poultry helper.

The client packs (`week6/complaint-reply-client-pack` and `week6/content-pipeline`) also read business details from a `config.env` file in their own folder. Copy `config.env.example` to `config.env` and fill it in. It is never committed.

The poultry helper (`week7/poultry-triage`) reads its own `.env` in its folder. Copy `.env.example` to `.env` and add your key. Optional settings there: `FARM_NAME`, `SEARCH_MODE` (`trusted` or `open`), `TRUST_PROXY` and `DISABLE_FILE_LOG`. See its README.

Where to get keys: openweathermap.org, exchangerate-api.com, restcountries.com and the Anthropic Console.

## Run
Run every command from the project root.

```bash
# Week 1
python week1/day1_weather.py
python week1/day2_weather.py
python week1/day2_currency.py
python week1/day3_travel_info.py
python week1/day3_load_saved.py
start week1/day4_fetch.html
python week1/kes-currency-tracker/currency_tracker.py

# Week 2
python week2/dairy-calculator/dairy_calculator.py

# Week 3
python week3/sacco-assistant/sacco_assistant.py
python week3/day12_prompt_practice.py
python week3/property-extractor/extract_inquiry.py
python week3/pharmacy-chatbot/pharmacy_chatbot.py
python week3/tea-harvest-agent/harvest_agent.py
python week3/chama-bot/chama_bot.py

# Week 4
python week4/day16_flask_practice.py
python week4/hardware-balance/app.py
python week4/day17_orders_api.py
python week4/egg-tracker/app.py
python week4/complaint-reply/app.py

# Week 5
python week5/document-sorter/sorter.py
python week5/day22_scraping_practice.py
python week5/job-trend-scraper/scraper.py
python week5/job-trend-scraper/scraper.py --pages 1
python week5/shop-sales-emailer/emailer.py            # preview only
python week5/shop-sales-emailer/emailer.py --send     # really send the email
python week5/shop-sales-emailer/scheduler.py          # send every day at 18:00
python week5/invoice-reminders/reminders.py
.\week5\invoice-reminders\schedule_daily.bat

# Week 6
python week6/day26_practice.py
python week6/pdf-qa/pdf_qa.py week6/pdf-qa/sample_contract.pdf
python week6/brief-workflow/workflow.py "Campaign brief for Demo Tea Co. aimed at Nairobi offices" --sources week6/brief-workflow/sample_sources
python week6/complaint-reply-client-pack/app.py
python week6/content-pipeline/app.py                  # then open http://127.0.0.1:5000

# Week 7
python week7/poultry-triage/app.py                    # then open http://127.0.0.1:5000
python week7/poultry-triage/run_cases.py --only 1     # try one sample case from the command line

# Tests (run each project's tests separately)
python -m pytest week6/complaint-reply-client-pack/tests -v
python -m pytest week6/content-pipeline/tests -v
python -m pytest week7/poultry-triage -q
```

## Deployment
All live apps are deployed on Render from this repository. Each uses its own Root Directory. The content pipeline and the poultry helper use a longer timeout because each request makes several AI calls.

| App | Root Directory | Start command |
|---|---|---|
| Egg Production Tracker | `week4/egg-tracker` | `gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT` |
| Complaint Reply Drafter | `week4/complaint-reply` | `gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT` |
| Content Pipeline | `week6/content-pipeline` | `gunicorn app:app --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT` |
| Poultry Health Helper | `week7/poultry-triage` | `gunicorn app:app --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT` |

Secrets and business settings are set in Render's Environment tab and are never in the code. The live AI demos run with their own API keys and a daily limit.

## Notes
- Generated files (logs, CSV output, dummy test folders) are kept out of Git through `.gitignore`.
- The scraper reads robots.txt, waits between requests and collects no personal data. See its README for the legal checks I would do before scraping a real site.
- The AI projects produce drafts. A person should read and check them before anything is published or sent.
- The Poultry Health Helper gives guidance, not a diagnosis. Its red-flag rules, Kiswahili wording and sample answers should be reviewed by a vet and a Swahili speaker before real farmers rely on it. Its README lists the known limits.