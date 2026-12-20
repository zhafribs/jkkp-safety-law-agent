# Safety — Malaysian project safety law and guidance

Repository: **https://github.com/zhafribs/jkkp-safety-law-agent**

Turn OpenCode into a read-only safety-law assistant. Clone this repo into your `Projects` folder, open it in OpenCode, select the **Safety** agent, and ask a question. Answers are grounded in the official documents stored in this repo, with the law, provision, page and official link.

Not legal advice. Verify current official texts and consult a qualified practitioner before relying on an answer for enforcement, prosecution or a formal submission.

## Quick start

```bash
mkdir -p ~/Projects
git clone https://github.com/zhafribs/jkkp-safety-law-agent.git ~/Projects/jkkp-safety-law-agent
cd ~/Projects/jkkp-safety-law-agent
opencode
```

Choose the **Safety** agent from the agent picker and ask, for example:

> Hey Safety, I want to relocate 4 workers. What are the accommodation requirements for a temporary wooden house and kitchen?

> What law applies to scaffolding, and what does JKKP guidance say about inspection?

> Make a detailed HIRARC for laying a 600 mm concrete pipe in a 1.5 m trench.

The agent is read-only: it can read, search and list files, but cannot edit files, run shell commands or browse the web. It can only answer from `sources/`.

## What is inside

```text
.opencode/agents/safety-law.md   OpenCode primary agent and its rules
sources/manifest.json            Every document: agency, type, status, link, page count, text file
sources/text/                    Searchable text snapshots with page markers
playbooks/hirarc.md              HIRARC method, L×S matrix, form columns, review rules
playbooks/jsa.md                 JSA / Job Hazard Analysis method and table
scripts/sync.py                  Refreshes sources and rebuilds the manifest
scripts/extra_sources.json       Curated official sources outside JKKP
```

## Coverage

The current snapshot contains about 340 documents:

| Agency | What it covers |
|---|---|
| **JKKP / DOSH** | All documents listed on JKKP's current and archived legislation pages: Acts, regulations, orders, codes of practice and guidelines. Includes repealed/revoked items marked as such. |
| **CIDB** | Act 520 and subsidiary instruments, CIDB circulars and guidelines, SICW and public CIS previews. |
| **BOMBA** | Fire Services Act 341, amending Act and regulations, fire-safety guidelines/directives and circulars. |
| **DOE** | Environmental Quality Act 127 and amendments, regulations, EIA guidance and selected environmental guidelines. |
| **JTKSM** | Act 446 and workers' accommodation regulations, plus the accommodation certificate checklist. |
| **KPKT / PLANMalaysia / Penang / MBPP** | Temporary workers' house on construction sites, short-term accommodation and Temporary Labour Quarters (TLQ) guidance for local authorities. |

**Boundaries:** other local councils are not yet included; local requirements vary by PBT. The agent asks for the project location and says when the relevant council is not covered. Laws from other regulators (for example Immigration, DOSH electrical or occupational health agencies not listed above) may be outside the corpus.

## How answers are meant to work

Every source has a `class` and `status` in `sources/manifest.json`:

- `law` — Act, Regulation or Order. The answer must name the law and provision, quote it, and give its page, status and official link.
- `code` / `guideline` / `circular` / `sop` — guidance, clearly marked **not law**.
- `status` — `in_force`, `repealed`, `revoked`, `not_yet_in_force` or `current`. Repealed and revoked documents are kept for history but must not be shown as current law.
- `binary` — a ZIP or other file with no searchable text; the agent gives the link and does not summarise it.

For a question that spans regulators, the answer separates the law and guidance from each agency. For worker accommodation, for example, it brings together JTKSM (Act 446), KPKT/local council temporary-building-permit guidance, BOMBA fire requirements and JKKP workplace safety.

## HIRARC and JSA

The playbooks encode the JKKP HIRARC 2008 method so the agent can draft a full HIRARC or JSA:

- **HIRARC:** activity → hazard → effect → existing control → likelihood × severity → risk band → recommended controls → PIC and due date → post-control reassessment. High risk is 15–25, medium 5–12, low 1–4.
- **JSA:** sequence of job steps → hazards at each step → required precautions. Follows the guideline's Appendix E (Job Hazard Analysis).

Cite the JKKP HIRARC guideline for the method. If a legal requirement is relevant, the agent must find and cite the law separately.

## Refreshing sources

Requirements: Python 3, `pdftotext` (poppler-utils), optional `xlrd` for the one `.xls` file, and optional `tesseract` + `pdftoppm` for OCR of image-only PDFs.

```bash
# Rebuild the JKKP document list and text snapshots
uv run --with xlrd python3 scripts/sync.py
```

If you have Tesseract with English and Malay language data:

```bash
TESSERACT=/path/to/tesseract uv run --with xlrd python3 scripts/sync.py --ocr
```

How updating works:

- **JKKP** pages are crawled live from the official legislation index and guidance categories, so new JKKP documents appear on the next sync.
- **Other agencies** are curated in `scripts/extra_sources.json`. Sync re-downloads and re-extracts them, but new CIDB/BOMBA/DOE/local-authority documents will not appear automatically until they are added to that file.
- Raw downloads are cached in `.cache/` and are not committed. Text snapshots and `sources/manifest.json` are committed.

## Rights and accuracy

The repo stores extracted text for searching, not the original PDFs. JKKP pages carry a “Copyright Reserved” notice and I did not find an open reuse licence; confirm permission before publishing this repo publicly. The Disclaimer on JKKP's site also says the Department does not warrant accuracy or completeness. This is why every answer should be checked against the official link for formal use.

## Other AI coding agents

OpenCode is the supported path. For Claude Code, Codex or another agent, point it at `sources/` and copy the rules from `.opencode/agents/safety-law.md`; that adaptation is not maintained here.
