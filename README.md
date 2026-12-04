# Phase II: AI Automation

My work from the AI Masterclass 2 program (Automate and Monetize AI Skills): working with APIs, AI, web apps, file automation and web scraping, one small project at a time.

## Live demos
| App | What it does | Link |
|---|---|---|
| Complaint Reply Drafter | Turns a customer complaint into a polite reply draft | [Live demo](https://complaint-reply-ke.onrender.com/) |
| Egg Production Tracker | Flask app with a REST API and a password-protected web page | [Live demo](https://egg-tracker-guss.onrender.com/) |

The free host sleeps when idle, so the first load can take about a minute. Login details for the egg tracker are available on request.

## Featured projects
| Project | What it does | Folder |
|---|---|---|
| Content Pipeline | One topic in; a blog post, five tweets and a LinkedIn post out. Each step is checked, with tests, safe logging and a web page | [week6/content-pipeline](week6/content-pipeline) |
| Complaint Reply Client Pack | The complaint app packaged for a client: settings file, plain-language errors, client guide, service description and automated tests | [week6/complaint-reply-client-pack](week6/complaint-reply-client-pack) |
| Brief Workflow | A multi-step AI workflow that turns source files into a checked campaign brief, with checkpoints and resume | [week6/brief-workflow](week6/brief-workflow) |
| PDF Question Answerer | Answers questions about a PDF and cites the page | [week6/pdf-qa](week6/pdf-qa) |
| Invoice Reminder Tool | Drafts polite reminders for overdue invoices from an Excel sheet and runs on a schedule | [week5/invoice-reminders](week5/invoice-reminders) |
| Shop Daily Sales Email | Emails a daily sales and stock summary from CSV files | [week5/shop-sales-emailer](week5/shop-sales-emailer) |
| Job Trend Scraper | Collects listings from a practice site into a CSV, with robots.txt checks and a delay between requests | [week5/job-trend-scraper](week5/job-trend-scraper) |
| Document Sorter | Sorts and backs up files, with preview mode and logging | [week5/document-sorter](week5/document-sorter) |
| Complaint Reply Drafter | A deployed AI web app that drafts replies to customer complaints | [week4/complaint-reply](week4/complaint-reply) |
| Egg Production Tracker | REST API (GET, POST, PUT, DELETE) plus a web page with login | [week4/egg-tracker](week4/egg-tracker) |
| Customer Balance Lookup | A Flask web tool for a hardware shop | [week4/hardware-balance](week4/hardware-balance) |
| Chama FAQ Bot | Answers chama members' questions from a knowledge base | [week3/chama-bot](week3/chama-bot) |
| Tea Harvest Weather Agent | A tool-using AI agent that checks weather for harvest decisions | [week3/tea-harvest-agent](week3/tea-harvest-agent) |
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
- **Day 29:** Testing and reliability (pytest, a fake AI for fast free tests, retries and timeouts, safe error logging). 32 tests on the [Complaint Reply Client Pack](week6/complaint-reply-client-pack) found and fixed 4 bugs: failed requests used up the visitor's allowance, crashes returned an unreadable HTML page, the retry and timeout settings could outlast the server limit, and failures were not logged
- **Day 30:** Project: [Content Pipeline](week6/content-pipeline), a multi-step AI app that turns one topic into a blog post, five tweets and a LinkedIn post. It checks every step, detects answers that were cut off, flags numbers and placeholders for the owner to check, and has 75 tests, safe logging and a web page

## Setup
```bash
pip install requests python-dotenv anthropic flask beautifulsoup4 openpyxl pypdf python-docx schedule
pip install pytest    # only needed to run the tests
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
Optional: `DAILY_LIMIT` and `HOURLY_PER_IP` set the usage limits for the complaint reply apps and the content pipeline.

The Complaint Reply Client Pack and the Content Pipeline keep their business details (name, tone, language and so on) in their own `config.env`: copy the `config.env.example` in each folder and fill it in. The AI key still comes from `.env`.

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
python -m pytest week6/complaint-reply-client-pack/tests -v
python week6/content-pipeline/app.py
python -m pytest week6/content-pipeline/tests -v
```

## Deployment
Both live apps are deployed on Render from this repository. Each uses its own Root Directory and the start command `gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT`.

| App | Root Directory |
|---|---|
| Egg Production Tracker | `week4/egg-tracker` |
| Complaint Reply Drafter | `week4/complaint-reply` |

Secrets are set in Render's Environment tab and are never in the code.

## Notes
- Generated files (logs, CSV output, dummy test folders) are kept out of Git through `.gitignore`.
- The scraper reads robots.txt, waits between requests and collects no personal data. See its README for the legal checks I would do before scraping a real site.
- The Week 6 tests (Complaint Reply Client Pack and Content Pipeline) replace the AI with a fake, so they run in seconds, cost nothing and need no API key.