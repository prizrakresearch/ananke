"""
stitcher.py — stitches all processed CSVs into a wide financial table.

Reads from:  raw/processed/*_processed.csv
Writes to:   <symbol_dir>/<symbol>_<split>.csv   (one level above raw/)

Layout
------
Rows    : one per element (financial line items only — statement != 'unmapped')
Columns : one per filing period  e.g.  FY26_AR  |  FY25_Q2

Column headers are formatted as:  <fy>_<report_type>
e.g.  FY26_AR   |   FY25_Q2   |   FY26_Q4

Canonical value selection
-------------------------
Each element maps to exactly one value per filing period, chosen by statement:

  IS  + AR  → full_year
  IS  + QR  → current_quarter
  CF  + AR  → full_year
  CF  + QR  → ytd
  BS  + AR  → current_bs
  BS  + QR  → current_bs

Columns are ordered chronologically (FY → report_type).
Rows are ordered IS → BS → CF, following the taxonomy_map group ordering.

Duplicate handling
------------------
Some elements appear multiple times per period because the XBRL encodes
sub-breakdowns alongside the aggregate under the same element name but
different context IDs.  Plain aggregate contexts follow the pattern
[Word][D|I] e.g. OneD, FourD, OneI.  Sub-item contexts contain digits or
underscores.  When duplicates exist we keep the plain-context row.
"""

import os
import re
import pandas as pd

from processing.taxonomy_map import TAXONOMY_MAP

PROCESSED_DIR = "processed"

_PLAIN_CTX = re.compile(r'^[A-Za-z]+[DI]$')

_INDEX_COLS    = ["scrip_code", "scope", "fy", "report_type", "period_label"]

_STMT_ORDER  = {"IS": 0, "BS": 1, "CF": 2}
_GROUP_ORDER = {
    "Income": 0, "Expenses": 1, "ProfitCascade": 2, "OCI": 3,
    "ShareCapital": 4, "EPS": 5, "Ratios": 6,
    "NoncurrentAssets": 10, "CurrentAssets": 11, "Equity": 12,
    "NoncurrentLiabilities": 13, "CurrentLiabilities": 14,
    "OperatingActivities": 20, "InvestingActivities": 21,
    "FinancingActivities": 22, "CashReconciliation": 23,
}

_PERIOD_ORDER = {
    "full_year": 0, "ytd": 1, "current_quarter": 2,
    "current_bs": 3, "prior_bs_1": 4, "prior_bs_2": 5,
}

_SCOPE_SHORT = {"Standalone": "S", "Consolidated": "C"}

_QTR_ORDER = {"AR": 0, "Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}

_QR_TYPES = {"Q1", "Q2", "Q3", "Q4"}

# Canonical period_label to keep per (statement, filing-family)
_CANONICAL = {
    ("IS", "AR"): "full_year",
    ("CF", "AR"): "full_year",
    ("BS", "AR"): "current_bs",
    ("IS", "QR"): "current_quarter",
    ("CF", "QR"): "ytd",
    ("BS", "QR"): "current_bs",
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _is_plain(ctx: str) -> bool:
    return bool(_PLAIN_CTX.match(str(ctx)))


def _col_key(col_label: str) -> tuple:
    """Sort key for period columns: FY → report_type."""
    # col_label format: FY26_AR  or  FY26_Q2
    parts = col_label.split("_", 1)
    if len(parts) < 2:
        return (99, 99)
    fy, rtype = parts
    fy_num = int(fy[2:]) if fy.startswith("FY") and fy[2:].isdigit() else 99
    return (fy_num, _QTR_ORDER.get(rtype, 99))


def _element_sort_key(elem: str) -> tuple:
    entry = TAXONOMY_MAP.get(elem)
    if entry:
        s, g, _ = entry
        return (_STMT_ORDER.get(s, 99), _GROUP_ORDER.get(g, 99), elem)
    return (99, 99, elem)


def _dedup(df: pd.DataFrame) -> pd.DataFrame:
    """Keep aggregate context rows; drop sub-item breakdowns."""
    key = _INDEX_COLS + ["element"]
    counts = df.groupby(key, sort=False).size()
    if counts.max() == 1:
        return df

    df = df.copy()
    df["_plain"] = df["context_id"].apply(_is_plain)
    df = (
        df.sort_values("_plain", ascending=False)
          .groupby(key, sort=False)
          .first()
          .reset_index()
          .drop(columns=["_plain"])
    )
    return df


def _resolve_canonical(df: pd.DataFrame) -> pd.DataFrame:
    """
    For each element × filing keep only the one row whose period_label
    matches the canonical choice for its statement type:

        IS/AR  → full_year      IS/QR  → current_quarter
        CF/AR  → full_year      CF/QR  → ytd
        BS/AR  → current_bs     BS/QR  → current_bs

    Rows whose (statement, filing-family) has no mapping are kept as-is.
    """
    df = df.copy()

    def _target(row):
        family = "QR" if row["report_type"] in _QR_TYPES else row["report_type"]
        return _CANONICAL.get((row["statement"], family))

    df["_target"] = df.apply(_target, axis=1)

    # Keep rows where period_label matches the target (or target is None → keep all)
    mask = df["_target"].isna() | (df["period_label"] == df["_target"])
    return df[mask].drop(columns=["_target"]).reset_index(drop=True)


def _col_label(row: pd.Series) -> str:
    """Column header: <fy>_<report_type>  (one column per filing)."""
    return f"{row['fy']}_{row['report_type']}"


_SPLITS = {
    "AR_Standalone":    {"report_type": "AR",  "scope": "Standalone"},
    "AR_Consolidated":  {"report_type": "AR",  "scope": "Consolidated"},
    "QR_Standalone":    {"report_type": "QR",  "scope": "Standalone"},
    "QR_Consolidated":  {"report_type": "QR",  "scope": "Consolidated"},
}


def _pivot(df: pd.DataFrame) -> pd.DataFrame:
    """Pivot long df → wide (elements × periods), ordered and metadata-tagged."""
    df = df.copy()
    df["_col"] = df.apply(_col_label, axis=1)

    wide = df.pivot_table(
        index   = "element",
        columns = "_col",
        values  = "value",
        aggfunc = "first",
    )
    wide.columns.name = None
    wide.index.name   = "element"

    ordered_cols = sorted(wide.columns, key=_col_key)
    wide = wide[ordered_cols]
    wide = wide.loc[sorted(wide.index, key=_element_sort_key)]

    wide.insert(0, "group",     wide.index.map(lambda e: TAXONOMY_MAP.get(e, (None, None, None))[1]))
    wide.insert(0, "statement", wide.index.map(lambda e: TAXONOMY_MAP.get(e, (None, None, None))[0]))
    wide = wide.reset_index()

    # Drop rows that are entirely NaN across all period columns
    period_cols = [c for c in wide.columns if c not in ("element", "statement", "group")]
    wide = wide.dropna(subset=period_cols, how="all").reset_index(drop=True)

    return wide


# ── Main ──────────────────────────────────────────────────────────────────────

def stitch(raw_dir: str, symbol: str) -> list[str]:
    """
    Concatenate, deduplicate, resolve canonical periods, and pivot processed
    CSVs into 4 wide tables:
        AR_Standalone | AR_Consolidated | QR_Standalone | QR_Consolidated

    Rows = line items (elements), Columns = filing periods (one per filing).
    Saves each to <symbol_dir>/<symbol>_<split>.csv.

    Returns list of output paths written.
    """
    processed_dir = os.path.join(raw_dir, PROCESSED_DIR)
    symbol_dir    = os.path.dirname(raw_dir)

    csv_files = sorted([
        f for f in os.listdir(processed_dir)
        if f.endswith("_processed.csv")
    ])

    if not csv_files:
        print("  No processed CSVs found to stitch.")
        return []

    # ── 1. Load & concatenate ─────────────────────────────────────────────────
    frames = []
    for fname in csv_files:
        frames.append(pd.read_csv(os.path.join(processed_dir, fname)))
        print(f"  [read]  {fname}  ({len(frames[-1])} rows)")

    long_df = pd.concat(frames, ignore_index=True)
    print(f"\n  Total long rows : {len(long_df)}")

    # ── 2. Keep only mapped financial rows ────────────────────────────────────
    financial = long_df[long_df["statement"] != "unmapped"].copy()
    print(f"  Financial rows  : {len(financial)}")

    # ── 3. Deduplicate (aggregate context > sub-item breakdown) ───────────────
    financial = _dedup(financial)
    print(f"  After dedup     : {len(financial)}")

    # ── 4. Resolve canonical period per element × statement × filing ──────────
    financial = _resolve_canonical(financial)
    print(f"  After canonical : {len(financial)}\n")

    # ── 5. Split into 4 cuts and pivot each ───────────────────────────────────
    written = []
    for split_name, criteria in _SPLITS.items():
        scope = criteria["scope"]
        rtype = criteria["report_type"]

        if rtype == "AR":
            mask = (financial["scope"] == scope) & (financial["report_type"] == "AR")
        else:
            mask = (financial["scope"] == scope) & (financial["report_type"].isin(_QR_TYPES))

        subset = financial[mask]
        if subset.empty:
            print(f"  [{split_name}]  no data — skipped")
            continue

        wide = _pivot(subset)
        out_path = os.path.join(symbol_dir, f"{symbol}_{split_name}.csv")
        wide.to_csv(out_path, index=False)
        print(f"  [{split_name}]  {wide.shape[0]} elements × {wide.shape[1]} cols  →  {out_path}")
        written.append(out_path)

    return written


# ── Dev test ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
        "~/Documents/financials/XBRLs/RELIANCE/raw"
    )
    symbol = sys.argv[2] if len(sys.argv) > 2 else "RELIANCE"

    print(f"Stitching: {raw_dir}/processed/\n")
    stitch(raw_dir, symbol)
