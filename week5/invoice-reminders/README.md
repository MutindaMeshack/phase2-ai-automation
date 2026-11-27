# Invoice Reminder Helper

## What it does (for the business owner)
Every weekday morning it looks at your invoice list, finds invoices that are unpaid and past their due date, and writes a polite reminder message for each one. The messages wait in a folder called **Outbox**. You read them and send the ones you want. **It never sends anything by itself.**

The wording gets firmer the longer an invoice is overdue: a friendly reminder in the first week, a firmer one up to day 30, and a final reminder after that. Each invoice gets one message per level, so you are never flooded with copies.

## What it replaces
About 30 minutes a week of checking unpaid invoices and writing a follow-up email to each late client. The helper finds the overdue invoices and writes the drafts for you. You only read them and press send.

## What you do
1. Keep your invoices in `invoices.xlsx` with four columns: **Client Name, Invoice Amount, Due Date, Paid**.
2. Each morning, open the **Outbox** folder, read the new messages and send them.
3. Change **Paid** to `yes` when a client pays, so they are not chased again.

If a row has a blank or unclear **Paid** cell or an unreadable date, the helper leaves it alone and lists it in `run_log.txt` for you to check. It never guesses.

## Setting it up on your computer (3 steps)
1. **Install Python** from python.org (tick "Add python to PATH"), then run `pip install -r requirements.txt` in this folder.
2. **Put `invoices.xlsx` in this folder,** and open `reminders.py` in Notepad to change the three lines at the top (your business name, your name, and your payment details).
3. **Double-click `schedule_daily.bat`.** It tells Windows to run the helper every weekday at 8am.

To check it is working, open `run_log.txt` the next morning. There should be one new line.

## If something looks wrong
- Open `run_log.txt`. Each line shows the date, time, `success` or `error`, how many invoice rows it read, and a short note.
- "Could not open the file" usually means `invoices.xlsx` is open in Excel. Close it.
- The computer must be on at 8am.

## Example output
```
2026-11-27 | 16:48:09 | success | rows=11 | drafted 0, already drafted 6, needs checking 2
2026-11-27 | 16:48:30 | success | rows=11 | drafted 0, already drafted 6, needs checking 2
2026-11-27 | 16:56:00 | success | rows=11 | drafted 0, already drafted 6, needs checking 2
```
## For developers
- `reminders.py` reads the `.xlsx` with `openpyxl`, decides each row's status, and writes drafts with exclusive file creation so existing drafts are never overwritten.
- Dates are read day first (15/10/2026). Amounts like `KES 22,000` are accepted.
- Test options: `--dry-run`, `--today YYYY-MM-DD`, `--file`.
- `make_sample_invoices.py` creates a fictional test sheet. Real client sheets and the Outbox are never committed.

## Limits
- It writes drafts only. Sending is a person's job. (A future version could email the owner "3 reminders are ready".)
- The sheet must have exactly the four column names above.
- It does not know when a client has paid unless the Paid column is updated.
- It reads one sheet (the first). Invoice numbers are not used, so two invoices for the same client, due date and amount count as one.
- It runs on the client's computer, so the computer must be on at the scheduled time.