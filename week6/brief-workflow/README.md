# Brief Workflow

A three-step AI workflow that turns source material into a short professional brief. Each step's output feeds the next, is checked, and is saved, so a failure halfway doesn't lose the finished steps.

## The steps
1. **Facts:** reads the source files and lists the facts that matter for the topic, with the file each came from
2. **Key points:** condenses the facts into exactly 5 points
3. **Brief:** writes a two-paragraph brief using only those points

## What makes it safe to use
- It checks each step's output (5 points, 2 paragraphs) and retries once before stopping
- It saves every step to a run folder, and `--resume` reuses finished steps
- If it fails, it says which step and why
- Text from the sources is treated as data, never as instructions
- With no sources, it labels the result UNVERIFIED, because the model has no web access

## Setup
```bash
pip install anthropic python-dotenv
```

## Run
```bash
python week6/brief-workflow/workflow.py "Campaign brief for Demo Tea Co. aimed at Nairobi offices" --sources week6/brief-workflow/sample_sources
python week6/brief-workflow/workflow.py "your topic"      # no sources: marked UNVERIFIED
```

## Example output
```
(venv) PS C:\Users\Administrator\Downloads\OneDrive\Desktop\phase2-week1\phase2-ai-automation> python week6/brief-workflow/workflow.py "Campaign brief for Demo Tea Co. aimed at Nairobi offices" --sources week6/brief-workflow/sample_sources
Using 2 source file(s): customer_reviews.txt, fact_sheet.txt
[1/3] Gathering facts...
[2/3] Condensing into 5 key points...
[3/3] Writing the brief...

This brief is for the Nairobi offices of Demo Tea Co., aimed at offices, small hotels, and households in Nairobi and Kiambu. The main message is that Demo Tea Co. is a family-run tea packer based in Limuru, founded in 2016, that packs black tea grown by 340 smallholder farmers in Kericho and Nandi. Its fully recyclable packaging shows the farmers' cooperative each tea came from. The company facts come from a fact sheet labelled "fictional, for software testing," so they should be verified before any external use.

The range has three products: Everyday Black (100 tea bags, KES 280), Morning Strong (50 tea bags, KES 190), and Masala Blend (25 tea bags, KES 150). Delivery within Nairobi is free for orders above KES 1,500. Orders outside Nairobi go by courier in 2 to 3 days. Customers can pay by M-Pesa or on delivery. The sources do not include campaign objectives, budget, timeline, target metrics, channels, competitor information, messaging guidelines, or Nairobi sales or market data, so these must be supplied before the campaign can be planned. The next step is to confirm the company facts and provide those missing details, starting with the campaign objectives and budget, so the team can choose channels and set a timeline.
```

## Limits
- With sources, the brief is only as good (and as true) as the files you provide
- Without sources it relies on the model's memory, so facts can be wrong or out of date
- It does not search the web
- Source text is sent to the Anthropic API, so only use material you are allowed to share
- The sample sources are fictional