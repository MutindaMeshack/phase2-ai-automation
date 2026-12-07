# Poultry Health Triage Assistant

**Status:** Built and tested (Day 33). Web page, photo upload, English and Kiswahili, usage limits and logging are working locally. Deployment to Render and the client handover come next.

A web page where a farmer types the symptoms of a sick bird and can add a photo. The app identifies the likely disease with a low, medium or high confidence label, researches trusted veterinary sources, and gives broad precautions, the type of treatment and established medicines with their sources, and a reminder to ask a vet or agrovet for the right product and dose. Serious signs always trigger "Call a vet today". It does not replace a vet.

## What is in this folder
- [PROJECT_BRIEF.md](PROJECT_BRIEF.md): client, problem, solution, deliverables, timeline, price, risks, daily milestones and acceptance checks
- [SIGN_OFF_EMAIL.md](SIGN_OFF_EMAIL.md): the confirmation email for the client
- `app.py`: the web page and its one API route
- `triage.py`, `red_flags.py`: the triage logic and the fixed red-flag rules
- `messages.py`: all fixed wording, English and Kiswahili
- `images.py`, `vets.py`, `vets.csv`: photo checks and the optional vets list
- `sources.txt`, `blocked.txt`: the trusted websites and the sites left out in open mode
- `tests/`: 164 automated tests

## How to run
```bash
pip install -r week7/poultry-triage/requirements.txt
pip install -r week7/poultry-triage/requirements-dev.txt
copy week7\poultry-triage\.env.example week7\poultry-triage\.env   # then add your key
python week7/poultry-triage/app.py                                 # open http://127.0.0.1:5000
python -m pytest week7/poultry-triage -q                           # 164 tests
```

Optional settings in `.env`:
- `SEARCH_MODE=open`: search the whole web, leaving out `blocked.txt` (default is `trusted`, which I recommend)
- `HOURLY_PER_IP=30` and `DAILY_LIMIT=200`: usage limits
- `FARM_NAME=Kabambe Poultry Farm`: the name shown on the page

## Safety design
- Fixed red-flag rules (English and Kiswahili) run before the AI and cannot be overridden by it
- The AI researches only the trusted websites in `sources.txt`, and every medicine shows its source
- A checking step rejects doses (including Kiswahili units), brand marks, named antibiotics and medicines with no source
- Confidence is shown as low, medium or high, never a percentage, and is capped at "medium" because symptoms alone cannot justify "high"
- The app says "cannot tell, please see a vet" when the signs are unclear
- If the AI names Newcastle disease or avian influenza, "Call a vet today" is forced on. The AI can raise the alarm but never lower it.
- A photo is extra evidence only. The app never decides from the photo alone.
- Photo type is read from the file's first bytes, so a renamed text file is refused
- If the AI fails but a red flag was found, the red flag still reaches the farmer
- Even when a usage limit is reached, the free red-flag warning still shows
- Logs never contain the farmer's words or the photo, only length, a short hash and yes/no flags
- Errors are in plain words and always tell the farmer to call a vet if signs are serious
- Vet contacts are never invented: the app shows a general message until real ones are added to `vets.csv`

## Testing
Automated: 164 tests pass.

By hand: a normal case, a case with a photo, an empty box, text that is too short, unrelated text, a red-flag case, a big phone photo, a renamed text file, no internet and the usage limit. All worked as expected. A normal question with a photo took about 17 seconds.

## Known limits
- The checks confirm a medicine's source was among the search results, not what the page says. A vet should read sample answers.
- Only the ® and ™ marks are caught as brand names.
- The red-flag rules and the Kiswahili wording need review by a vet and a Swahili speaker before real farmers use them.
- `vets.csv` is empty until real, checked contacts are added.
- Usage counts are kept in memory and reset when the app restarts.

## What I would fix with one more day
1. Have a vet review 10 sample answers and the red-flag rules.
2. Have a Swahili speaker review every Kiswahili line.
3. Add real vet and agrovet contacts to `vets.csv`.
4. Keep usage counts across restarts.