## Author
*Adyot Huria* - adyothuria@gmail.com - https://github.com/prizrakresearch  
---

## Problem
Structured financial data for Indian listed companies exists — BSE publishes XBRL filings for every listed company under LODR Regulation 33. But access to that data in a clean, usable form is effectively paywalled. Commercial data providers charge rates that are out of reach for early-career analysts, students, and small firms doing basic market intelligence. Even government-adjacent institutions that mandate the filings don't expose them in any analyst-friendly format.

The data is public. The barrier is entirely one of tooling.

Oracle removes that barrier. It is a fully automated pipeline that pulls XBRL filings directly from BSE at no cost, parses and normalizes them against the Ind-AS taxonomy, and produces analysis-ready financial statement tables with complete provenance back to the source filing.

---

# Oracle V0.2
Oracle is a financial statement extraction pipeline that resolves a listed Indian company into its complete historical filing registry, downloads the underlying XBRL artifacts directly from BSE, parses and normalizes the filings into structured financial statement tables, and stitches them into analysis-ready wide-format datasets.

###### The system is designed around three principles:
- deterministic reconstruction of reported financials directly from exchange filings
- reproducible filing-level provenance from raw XML to final tables
- separation between ingestion, normalization, taxonomy tagging, and presentation

###### The pipeline intentionally preserves intermediate artifacts at every transformation stage instead of exposing only final stitched statements.
This allows analysts to:
- trace any reported value back to its original XBRL filing
- inspect normalization and taxonomy decisions
- validate period mappings and statement classifications
- audit unexpected outputs or unmapped elements
- debug filing-level inconsistencies introduced by exchange data

Every output produced by Oracle is traceable back to:
- the original BSE registry entry
- the downloaded XBRL artifact
- the parsed XBRL element
- the transformation stage that produced the final value

Rather than treating the pipeline as a black-box extractor, Oracle preserves a fully inspectable transformation chain from raw XML → parsed rows → tagged financial elements → final structured statements.

The pipeline currently supports:
- annual filings
- quarterly filings
- standalone and consolidated statements
- BSE XBRL registries across the Ind-AS regime

No values are manually edited or post-corrected outside the pipeline.

---

# Changes over V0.1

V0.1 used NSE/BSE PDF filings as the data source. Extraction relied on Claude API for OCR, with string matching, fuzzy matching, and embeddings as fallbacks — a pipeline that worked but cost roughly ₹400 per company for a full set of annual and quarterly filings. Centralised access to quarterly filings was also unreliable. For a retail trader or early-career analyst running this regularly across multiple companies, that cost adds up fast and kills the use case.

V0.2 replaces the entire extraction layer with BSE's XBRL registry. The data is structured at source, free to access, and covers every listed company from FY18 Q2 onwards. Cost drops to zero. Reliability improves because the input is machine-readable XML rather than PDF.

---

## Project Structure

```
oracle/
├── pipeline.py                     # top-level orchestrator
├── bse_securities_master.py        # download master list of BSE securities
├── artifacts/
│   └── bse_securities_master.csv   # pre-downloaded master securities list
├── ingestion/
│   ├── input.py                    # CLI argument parser + symbol resolver
│   ├── bse_smart_search.py         # BSE smart search (name → scrip code)
│   ├── bse_xbrl_registry.py        # fetch full XBRL filing registry from BSE
│   ├── registry_filter.py          # filter registry by period / type / scope
│   └── downloader.py               # download XBRL XML files from BSE
└── processing/
    ├── xbrl_parser.py              # parse XML → flat CSV
    ├── xbrl_pre_processor.py       # tag period labels + prepend metadata
    ├── processor.py                # AR period filter + taxonomy tagging
    ├── taxonomy_map.py             # XBRL element → statement / group / display label
    └── stitcher.py                 # pivot to wide financial tables with section headers
```

---

## Setup

**Requirements:** Python 3.11+

> **Output directory** — by default all downloads and outputs go to `~/Documents/financials/XBRLs/`. To use a different path, set the `ORACLE_OUTPUT_DIR` environment variable before running (see `.env.example`).

```bash
# Clone and enter the repo
git clone <repo-url>
cd oracle

# Run the first-time setup script
# Mac / Linux:
bash firstrun.sh

# Windows (PowerShell):
.\firstrun.ps1
```

The setup script:
- Creates `~/Documents/financials/` and its subdirectories
- Creates a Python virtual environment at `.venv/` inside the project directory
- Installs all dependencies from `requirements.txt`

After setup, activate the environment before running the pipeline:

```bash
# Mac / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\Activate.ps1
```

---

## Quickstart

```bash
# All annual + quarterly filings for RELIANCE, FY24–FY26, both scopes
python pipeline.py --symbol RELIANCE --period 2024-2026

# Quarterly only, consolidated, FY24 Q4 through FY26 Q2
python pipeline.py --symbol RELIANCE --period 2024Q4-2026Q2 --q --c

# Annual only, standalone, using scrip code directly
python pipeline.py --code 500325 --period 2024-2026 --a --s
```

#### Outputs land in `~/Documents/financials/XBRLs/<SYMBOL>/`.

---

## CLI Reference

```
python pipeline.py --symbol TICKER  --period PERIOD  [options]
               or  --code SCRIP_CODE
```

### Source (one required)
| Flag | Description |
|---|---|
| `--symbol TICKER` | BSE ticker symbol, e.g. `RELIANCE` |
| `--code SCRIP_CODE` | BSE scrip code, e.g. `500325` |

### Period (required)
| Format | Meaning |
|---|---|
| `2024-2026` | FY ending 2024 → FY ending 2026 (all quarters) |
| `2024Q4-2026Q3` | Q4 FY24 → Q3 FY26 |
| `2020-2026Q2` | FY20 (all) → Q2 FY26 |

Year `N` maps to fiscal year `(N-1)–N`, e.g. `2026` = Apr 2025–Mar 2026.

### Filing Type (default: both)
| Flag | Description |
|---|---|
| `--a` | Annual reports only |
| `--q` | Quarterly reports only |
| `--aq` | Annual + quarterly (explicit) |

### Scope (default: both)
| Flag | Description |
|---|---|
| `--s` | Standalone only |
| `--c` | Consolidated only |
| `--sc` | Standalone + consolidated (explicit) |

### Statements (default: all)
| Flag | Description |
|---|---|
| `--IS` | Income statement |
| `--BS` | Balance sheet |
| `--CF` | Cash flow statement |

Flags can be combined freely: `--IS --BS` produces only income statement + balance sheet output.

> **Note** — XBRL filings always bundle all three statements in a single XML file; they cannot be selectively downloaded. The `--IS`/`--BS`/`--CF` flags apply at the stitching stage: only the requested statements appear in the output CSVs. The download, parse, and pre-processing stages always run in full.

---

## Pipeline Stages

`pipeline.py` runs these stages in sequence:

| # | Stage | Module | Input → Output |
|---|---|---|---|
| 1 | Resolve symbol | `ingestion/input.py` | ticker → scrip code (via BSE smart search) |
| 2 | Fetch registry | `ingestion/bse_xbrl_registry.py` | scrip code → full list of filings |
| 3 | Filter registry | `ingestion/registry_filter.py` | full registry → filings matching period / type / scope |
| 4 | Download XMLs | `ingestion/downloader.py` | filing links → `.xml` files in `raw/Raw XMLs/` |
| 5 | Parse XMLs | `processing/xbrl_parser.py` | `.xml` → flat CSVs in `raw/unprocessed/` |
| 6 | Pre-process | `processing/xbrl_pre_processor.py` | adds `period_label`, `scrip_code`, `scope`, `fy` → `raw/pre-processed/` |
| 7 | Filter & tag | `processing/processor.py` | AR period filter + taxonomy tagging → `raw/processed/` |
| 8 | Stitch | `processing/stitcher.py` | all processed CSVs → wide financial tables in `<SYMBOL>/` |

### Stage details

**Parse (5)** — `xbrl_parser.py` extracts every data element from each XML with its XBRL context (period dates, duration vs. instant). Output columns: `element`, `value`, `context_id`, `period_type`, `start_date`, `end_date`, `instant_date`.

**Pre-process (6)** — `xbrl_pre_processor.py` reads the flat CSV and assigns a human-readable `period_label` to each row based on the actual date ranges in the file:
- Duration rows: `current_quarter`, `ytd`, `full_year`
- Instant rows: `current_bs`, `prior_bs_1`, `prior_bs_2`, ...

**Filter & tag (7)** — `processor.py` applies two passes:
1. **AR period filter** — strips `current_quarter`, `ytd`, and `prior_bs` rows from annual report files (these are SEBI-mandated comparatives that belong in the quarterly view)
2. **Taxonomy tagging** — maps each element to `(statement, group, is_subtotal)` via `taxonomy_map.py`. Elements not in the taxonomy get `statement = "unmapped"`

**Stitch (8)** — `stitcher.py` pivots the long-format processed CSVs into a wide table (elements × filing periods). It:
- Selects the canonical value per element per period (e.g. annual IS rows → `full_year`, quarterly BS rows → `current_bs`)
- Deduplicates elements that appear with both aggregate and sub-item contexts (keeps aggregate)
- Injects statement headers, group headers, and blank spacers
- Computes derived rows: basic/diluted shares outstanding from PAT ÷ EPS
- Aggregates unmapped elements into a single **Other (Unmapped)** catch-all row per statement, placed at the end of that statement's section

---

## Output Files

All outputs for a symbol are written to `~/Documents/financials/XBRLs/<SYMBOL>/`.

```
<SYMBOL>/
├── <SYMBOL>_xbrl_registry.csv        # full BSE filing registry for this scrip
│
├── <SYMBOL>_AR_Standalone.csv        # annual, standalone
├── <SYMBOL>_AR_Consolidated.csv      # annual, consolidated
├── <SYMBOL>_QR_Standalone.csv        # quarterly, standalone
├── <SYMBOL>_QR_Consolidated.csv      # quarterly, consolidated
│
└── raw/
    ├── manifest.csv          # filename → BSE download link tracker
    ├── Raw XMLs/             # original XBRL XML files
    ├── unprocessed/          # flat CSVs from XML parsing
    ├── pre-processed/        # CSVs with period labels + metadata
    └── processed/            # CSVs with taxonomy tags, ready for stitching
```

### Column headers

Each period column is named `<FY>_<report_type>`, e.g. `FY26_AR`, `FY25_Q2`. Columns are ordered chronologically.

---

## Notes

**XBRL mandate** — BSE required XBRL filings from July 2017 (FY18 Q2 onwards). FY17 and FY18 Q1 filings have no XBRL links; the downloader flags these as `[no xbrl]` and skips them.

**Duplicate links** — If a filing's BSE download link changes between runs (BSE occasionally re-files), the downloader saves the new file as `[!Duplicate]<filename>.xml` and warns with both links for manual review.

**Unmapped elements** — XBRL filings occasionally include elements outside the standard Ind-AS taxonomy (e.g. discontinued-operations OCI lines, sector-specific items). These are aggregated per statement into an **Other (Unmapped)** row at the end of each statement section so output totals remain traceable. Add recurring unmapped elements to `processing/taxonomy_map.py` for explicit classification.

**Securities master** — `bse_securities_master.py` downloads the full list of active BSE equity securities and saves it to `artifacts/bse_securities_master.csv`. Run this independently if you need to look up scrip codes without the smart search.

```bash
python bse_securities_master.py
```

---

## Known Limitations

**Cash Flow Statements are unreliable before ~FY2021**

This is the most significant data gap in the pipeline. CF statements are either absent or structurally incomplete for most companies prior to approximately FY2021. Three compounding reasons:
- The early XBRL taxonomy (post-2017 mandate) focused on the Balance Sheet and P&L. Cash Flow tagging standards were not standardised until later taxonomy revisions under Ind-AS.
- The Companies Act exempts Small Companies, OPCs, Dormant Companies, and certain private start-ups from preparing a Cash Flow Statement entirely. These entities make up a large share of the BSE filing population and will never have CF data regardless of filing year.
- Granular line-by-line CF tagging only became the norm after Ind-AS adoption and subsequent taxonomy revisions; many companies filed CF narratives as PDF attachments rather than structured XBRL prior to this.

In practice: do not rely on CF data for periods before FY2021. Where CF data is absent the stitcher will produce empty or sparse CF columns, which accurately reflects the source filings.

**No data before FY2018 Q2**
BSE required XBRL filings under LODR Regulation 33 from July 2017. FY18 Q1 and all earlier periods have no XBRL links. The downloader flags these as `[no xbrl]` and skips them.

**IGAAP-era filings (pre-Ind-AS) are not supported**
The taxonomy map covers the Ind-AS XBRL element namespace only. Companies that had not yet transitioned to Ind-AS by their filing date will produce a high proportion of unmapped elements, as their XBRL uses the older AS (IGAAP) taxonomy with different element names. Phase I companies (net worth ≥ ₹500 crore) were on Ind-AS from FY17; Phase II from FY18.

**Taxonomy map requires manual maintenance**
`processing/taxonomy_map.py` is a hand-curated mapping of XBRL elements to statement sections and display labels. Elements introduced by new taxonomy versions or used by specific sectors (banking, insurance, NBFCs) may not yet be mapped and will appear in the **Other (Unmapped)** catch-all row. Add recurring unmapped elements to `taxonomy_map.py` for explicit classification.

**BSE only**
Oracle fetches data exclusively from BSE's XBRL registry. NSE is not supported. For companies cross-listed on both exchanges the underlying financials are identical; only the filing metadata differs.

---

## XBRL Mandate & Taxonomy Timeline

**2011 — XBRL first mandated (IGAAP)**
SEBI/MCA mandated XBRL filing for listed companies under the old AS (IGAAP) taxonomy. The initial scope prioritised the Balance Sheet and Profit & Loss Account. Cash Flow Statements were not consistently required in structured form at this stage.

**2015–2017 — Ind-AS taxonomy introduced (phased)**
The Ind-AS taxonomy replaced the IGAAP taxonomy in step with India's convergence with IFRS:
- Voluntary adoption permitted for accounting periods beginning on or after **1 April 2015**
- Mandatory for Phase I companies (net worth ≥ ₹500 crore) from **FY 2016–17**
- ICAI issued updated Ind-AS XBRL taxonomy exposure drafts in early 2017 ahead of full mandatory rollout
- The AS (old GAAP) taxonomy continued to be updated in parallel for companies not yet subject to Ind-AS; both taxonomies were active concurrently during the transition period

**July 2017 — XBRL mandated on BSE for quarterly/annual results (LODR Reg 33)**
BSE began requiring XBRL-tagged financial results under LODR Regulation 33 from this point. Oracle's downloader treats FY18 Q1 and earlier as pre-mandate and skips them accordingly.

**~2021 onwards — CF statements become consistently present**
Prior to roughly 2021, Cash Flow Statement data is absent or inconsistent in XBRL filings for several reasons:
- Early taxonomy focus was on BS and P&L; CF tagging standards followed later
- Companies Act exempts Small Companies, OPCs, Dormant Companies, and certain private start-ups from preparing a Cash Flow Statement entirely — these entities make up a large share of the BSE filing population
- Granular CF tagging only became the norm after Ind-AS adoption and subsequent taxonomy revisions standardised line-by-line electronic reporting of cash flows for major listed companies

**Mid-2025 — MCA21 V3 and Integrated Filing (taxonomy explosion)**
The Ministry of Corporate Affairs launched the final set of 38 upgraded company forms in July 2025 as part of the MCA21 V3 platform. This is the primary cause of the jump from a few hundred XBRL line items per filing to over 20,000:
- **Deep line-by-line tagging** — the revised eForm AOC-4 XBRL now requires granular tagging of financial statements, board reports, and auditor reports, not just summary-level figures
- **Extract reporting** — the Board's Report and Auditor's Report (standalone and consolidated) must be submitted as machine-readable extracts; data that was previously narrative or PDF-only must now be broken into individually tagged data points
- **New mandatory disclosure areas** — thousands of additional lines appear because companies must now tag specific disclosures that were previously unstructured

---

## Filing Structure Notes

**Why AR files contain both `full_year` and `current_quarter` periods**
Under LODR Regulation 33, when a company files its Q4 results it must simultaneously report both the standalone quarter (Jan–Mar) and the full-year totals (Apr–Mar) in the same submission. The XBRL file BSE receives for the annual filing therefore contains two duration contexts by design — the regulator mandates the comparison in the same document.

This is also why the AR and Q4 XMLs are identical: they are literally the same filing. BSE exposes it twice in the registry under two different labels — one tagged as "Year", one as "Quarter".

**Why AR files contain `current_bs` and `prior_bs_1` but IS/CF only have current-period durations**
IS and CF are flow statements — they measure what happened over a period. The prior year's flow data already exists as a standalone XBRL filing from the previous year, so SEBI does not require re-embedding it in the current year's XBRL.

The balance sheet is a stock statement — it measures a position at a point in time. The prior year closing balance sheet is also the current year opening balance sheet, and you cannot present a balance sheet without it. It is not "available elsewhere" in the same way: equity, retained earnings, and every movement schedule reconcile from that prior date to the current date. Without it in the same document the filing is structurally incomplete.

This reflects standard accounting logic (Ind AS 1): a balance sheet must always be presented with two snapshots in the same document. IS and CF only require the current period — prior year comparatives for those live in the previous year's XBRL.

The result is that a processed AR file always has two instant dates (`current_bs`, `prior_bs_1`) but only current-period duration ranges. The pipeline's AR period filter strips `prior_bs` rows before stitching so the prior year balance sheet does not overwrite or duplicate the standalone prior-year filing.

---


