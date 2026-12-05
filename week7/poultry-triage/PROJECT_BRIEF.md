# Project Brief: Poultry Health Triage Assistant

| | |
|---|---|
| **Client** | Kabambe Poultry Farm |
| **Prepared by** | Muloft Systems |
| **Date** | 5 December 2026 |
| **Problem** | Poultry diseases can cause heavy losses, and some spread through a flock within days. Workers often cannot tell which signs mean "act today", and a vet may not be reachable quickly. Farmers also sometimes use antibiotics when they are not needed, which wastes money and adds to drug resistance. Many diseases look alike, so a wrong guess is easy to make. |
| **Solution** | A mobile-friendly web page. The farmer types the symptoms (English or Kiswahili) and uploads a photo. The app identifies the likely disease, researches trusted veterinary sources, and returns the likely disease with a low, medium or high confidence label, broad precautions, the type of treatment and established medicines with their sources, and a prompt to ask a vet or agrovet for the right product and dose. Serious signs always show "Call a vet today". |
| **What it is not** | Not a vet and not a diagnosis. It gives no doses and no brand names. It names generic medicines only when its sources support them, and shows the source. The vet's advice always comes first. |
| **Deliverables** | 1. Working web app on Render, with a photo upload and text input<br>2. Red-flag rules that force "Call a vet today" for serious signs<br>3. `sources.txt`: the list of trusted websites the app may research, which the client can edit<br>4. A checking step that rejects any dose, brand name or medicine without a source<br>5. Optional `vets.csv` file for vet contacts, with a safe message when it is empty<br>6. Automated tests: normal, empty and invalid input, red-flag cases, and the checking step<br>7. Plain-language error messages, a time limit and a daily usage limit<br>8. 1-page user guide<br>9. README with setup and run steps<br>10. 30-minute handover call |
| **Timeline** | 5 days: Monday 7 December to Friday 11 December 2026 |
| **Price** | KES 30,000 one-time build (KES 15,000 before I start, KES 15,000 on delivery) + KES 3,500/month support. Claude API use is billed on the client's own API key. |

## How it works
1. The farmer types the symptoms and uploads a photo (the photo is optional extra evidence).
2. Fixed red-flag rules check the text first. A serious sign shows **"Call a vet today"** at the top, whatever the AI says. Suspected Newcastle disease or avian influenza also says to report to the county veterinary office.
3. The AI reads the text and photo and names the likely disease with a low, medium or high label (never a percentage). If it cannot tell, it says so and advises seeing a vet.
4. The AI searches only the trusted sources in `sources.txt`, then gives broad precautions, the type of treatment and established medicines, each with its source. A checking step rejects any dose, brand name or unsourced medicine, and asks the AI once more before failing safely.
5. The page tells the farmer to ask a vet or agrovet for the product and dose, to check the withdrawal period for eggs and meat, and gives questions to ask the vet.
6. If the client has added vets to `vets.csv`, the page shows them. If not, it shows a general "contact your nearest vet" message.

Antibiotics: the app may say that an antibiotic could be needed and that only a vet can prescribe it. It does not name a specific antibiotic.

## Out of scope (separate quotes)
WhatsApp bot, voice input, doses, brand names, naming specific antibiotics, percentage confidence scores, diagnosis from a photo alone, any claim of accuracy, user accounts, saving farm records, languages other than English and Kiswahili, a vet directory built by me.

## What I need from the client
- 10 real symptom descriptions from the farm, by Monday
- The type of birds kept (layers, broilers, kienyeji) and the flock size
- A vet or agrovet to read 10 sample outputs before launch, if available
- A Claude API key and a spending limit

## Risks and how I manage them
1. **Wrong or overconfident advice.** Red-flag rules run before the AI. The AI shows a confidence label, never certainty, and says "cannot tell" when unsure. Every result carries a "call a vet, their advice comes first" note. I do not claim the app is accurate.
2. **Photos do not help.** Phone photos are often dark or blurry. The app works without a photo, and the page shows a short guide on taking a useful one. The photo is extra evidence and never the basis of a verdict.
3. **Scope creep.** The deliverables above are agreed in writing before I start. Any extra request goes on a separate change list with its own price.

Also watching:
- **Wrong or unsupported medicine advice.** Every medicine shows its source. A checking step rejects doses, brands and unsourced medicines. The client's vet or agrovet reads 10 sample outputs before launch. I will only say the outputs were reviewed if that really happens.
- **Slow or costly research step.** I set a time limit, a daily usage limit and a spending limit on the API key, and test the speed on Day 3.
- **No vet contacts at the start.** The app still works. I deliver an empty, documented `vets.csv`, and I will not enter numbers I have not verified.

## Daily milestones
| Day | Milestone | Done when |
|---|---|---|
| Monday | Setup, symptom samples and `sources.txt` | I have 10 symptom descriptions and one case returns a sourced answer |
| Tuesday | Red-flag rules, research step and checking step | Serious cases always show "Call a vet today", and answers with doses or unsourced medicines are rejected |
| Wednesday | Web page with photo upload | A farmer can send text and a photo from a phone and see the full result |
| Thursday | Testing, Kiswahili, limits and logging | Tests pass, speed is acceptable, errors are plain, and logs hold no farmer text |
| Friday | Deploy, guide, handover | Live on Render, and the client can edit `sources.txt` and `vets.csv` without me |

## Done when (acceptance)
- A normal case returns the likely disease, precautions, a treatment type and medicines with sources
- An input that does not clearly match a disease returns "cannot tell, please see a vet"
- An empty or invalid input gets a plain-language message, not a crash
- A red-flag case always shows "Call a vet today"
- No dose or brand name appears in any result, and every medicine named shows a source from `sources.txt`
- Every result tells the farmer to ask a vet or agrovet for the product and dose
- The app is live on a Render link and works on a phone
- The client has the user guide and has had the handover call