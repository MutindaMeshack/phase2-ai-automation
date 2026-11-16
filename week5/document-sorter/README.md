# Document Sorter

A command-line tool for an office that downloads documents into one folder all day. It sorts the loose files into subfolders by type and logs every move.

## What it does
| Folder | File types |
|---|---|
| Contracts | .docx, .doc |
| Evidence | .jpg, .jpeg, .png |
| Filings | .pdf |
| Correspondence | .txt, .eml |
| Other | everything else |

## Safe by design
- **Preview first.** Without `--apply` nothing is moved.
- **Asks before moving.** You must type `yes`.
- **Never overwrites.** A name already in use becomes `name (2).ext`.
- **Logs every move** in `sort_log.txt`: timestamp, original path and new path.
- **Leaves subfolders alone**, and skips hidden files, Word temporary files and the log.
- **Refuses protected folders** such as a drive root or your home folder.
- **Runs only on this computer.** Nothing is uploaded, and the tool reads file names, never contents.

## Setup
Install Python 3. There is nothing else to install.

## Usage
```bash
python week5/document-sorter/sorter.py "C:\path\to\folder"           # preview
python week5/document-sorter/sorter.py "C:\path\to\folder" --apply   # move, after asking
```

## Example output
```
Folder: C:\Users\Administrator\Downloads\OneDrive\Desktop\phase2-week1\phase2-ai-automation\week5\document-sorter\dummy_firm_docs

  client_message.eml  ->  Correspondence/
  Contract_FINAL_v3.docx  ->  Contracts/
  Court_filing_2026_044.pdf  ->  Filings/
  email_printout.txt  ->  Correspondence/
  evidence_photo.png  ->  Evidence/
  IMG_4827.jpg  ->  Evidence/
  IMG_4828.JPG  ->  Evidence/
  invoice_scan.tiff  ->  Other/
  Lease_draft.doc  ->  Contracts/
  notes.xlsx  ->  Other/
  README_no_extension  ->  Other/
  scan001.pdf  ->  Filings/
  scan002.pdf  ->  Filings/
  Signed Contract (client A).DOCX  ->  Contracts/

Summary:
  Contracts       3
  Evidence        3
  Filings         3
  Correspondence  2
  Other           3
  Total           14

Move 14 files? Type yes to continue: yes

  Moved: client_message.eml -> Correspondence/client_message.eml
  Moved: Contract_FINAL_v3.docx -> Contracts/Contract_FINAL_v3.docx
  Moved: Court_filing_2026_044.pdf -> Filings/Court_filing_2026_044.pdf
  Moved: email_printout.txt -> Correspondence/email_printout.txt
  Moved: evidence_photo.png -> Evidence/evidence_photo.png
  Moved: IMG_4827.jpg -> Evidence/IMG_4827.jpg
  Moved: IMG_4828.JPG -> Evidence/IMG_4828.JPG
  Moved: invoice_scan.tiff -> Other/invoice_scan.tiff
  Moved: Lease_draft.doc -> Contracts/Lease_draft.doc
  Moved: notes.xlsx -> Other/notes.xlsx
  Moved: README_no_extension -> Other/README_no_extension
  Moved: scan001.pdf -> Filings/scan001 (2).pdf  (renamed: that name was already taken)
  Moved: scan002.pdf -> Filings/scan002.pdf
  Moved: Signed Contract (client A).DOCX -> Contracts/Signed Contract (client A).DOCX

Done: 14 moved, 0 failed.
```

## Limits
- It sorts by file type only, not by client or case.
- Files that are open in another program fail, and are logged and skipped.
- The log lists file names, which may identify clients. Keep it on the office computer and never commit it.
- Tested only on invented files. The firm should test it on a copy of a real folder first and check its own confidentiality and data-protection obligations (I am not a lawyer).