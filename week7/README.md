@"
# Week 7: Poultry Health Triage Assistant

**Client:** Kabambe Poultry Farm (Muloft Systems)
**Status:** Scoped on Day 31. Code starts on Day 32 (Week 7, client project).

A web page where a farmer types the symptoms of a sick bird and uploads a photo. The app identifies the likely disease with a low, medium or high confidence label, researches trusted veterinary sources, and gives broad precautions, the type of treatment and established medicines with their sources, and a reminder to ask a vet or agrovet for the right product and dose. Serious signs always trigger "Call a vet today". It does not replace a vet.

## Read more
- [Project brief](poultry-triage/PROJECT_BRIEF.md): client, problem, solution, deliverables, timeline, price, risks, daily milestones and acceptance checks
- [Sign-off email](poultry-triage/SIGN_OFF_EMAIL.md): the confirmation email for the client
- [Project folder](poultry-triage): code and run steps, added as the build progresses

## How to run
Not built yet. Run steps will be added on delivery (Day 35).

## Safety design
- Fixed red-flag rules run before the AI and cannot be overridden by it
- The AI researches only the trusted websites in ``sources.txt``, and every medicine shows its source
- A checking step rejects doses, brand names and medicines with no source
- No doses, no brand names, no specific antibiotics
- Confidence is shown as low, medium or high, not as a percentage
- The app says "cannot tell, please see a vet" when the signs are unclear
- Every result tells the farmer to ask a vet or agrovet for the product and dose, and to check the withdrawal period
- Vet contacts are never invented: the app shows a general message until real ones are added
"@ | Set-Content week7\README.md