"""
processor.py — applies sequential filters to pre-processed XBRL CSVs.

Reads from:   raw/pre-processed/<symbol>_*_processed.csv
Writes to:    raw/processed/<symbol>_*_processed.csv   (TBD — output dir TBC)

Filters
-------
1. AR period filter
   Annual report files (filename contains '-AR-') only carry full-year and
   balance-sheet data. The current_quarter duration (Q4 Jan–Mar) and any
   prior_bs rows are SEBI-mandated comparatives that belong to the quarterly
   view — strip them from the annual cut.

   Rows removed when report_type == AR:
     • period_label == 'current_quarter'
     • period_label == 'ytd'
     • period_label starts with 'prior_bs'
"""

import os
import pandas as pd
from processing.taxonomy_map import TAXONOMY_MAP

PRE_PROCESSED_DIR = "pre-processed"
PROCESSED_DIR     = "processed"


# ── Filters ───────────────────────────────────────────────────────────────────

def _filter_ar_periods(df: pd.DataFrame, fname: str) -> pd.DataFrame:
    """
    Filter 1 — AR period filter.

    For annual report files ('-AR-' in filename):
      Drop rows where period_label is 'current_quarter' or starts with 'prior_bs'.

    Quarterly files are returned unchanged.
    """
    if "-AR-" not in fname:
        return df

    drop_mask = (
        (df["period_label"] == "current_quarter") |
        (df["period_label"] == "ytd") |
        (df["period_label"].str.startswith("prior_bs"))
    )
    return df[~drop_mask].reset_index(drop=True)


# ── Taxonomy tagging ──────────────────────────────────────────────────────────

def _tag_taxonomy(df: pd.DataFrame, fname: str) -> pd.DataFrame:
    """
    Add statement, group, is_subtotal columns from TAXONOMY_MAP.
    Every row gets a value — unmapped elements get 'unmapped' / None / None.
    """
    mapping = df["element"].map(TAXONOMY_MAP)
    df = df.copy()
    df["statement"]   = mapping.map(lambda x: x[0] if isinstance(x, tuple) else "unmapped")
    df["group"]       = mapping.map(lambda x: x[1] if isinstance(x, tuple) else None)
    df["is_subtotal"] = mapping.map(lambda x: x[2] if isinstance(x, tuple) else None)
    return df


# ── Pipeline ──────────────────────────────────────────────────────────────────

_FILTERS = [
    _filter_ar_periods,
    _tag_taxonomy,
]


def _apply_filters(df: pd.DataFrame, fname: str) -> pd.DataFrame:
    for f in _FILTERS:
        df = f(df, fname)
    return df


# ── Batch processor ───────────────────────────────────────────────────────────

def process_all(raw_dir: str) -> list[str]:
    """
    Read every CSV from raw_dir/pre-processed/, apply all filters,
    write results to raw_dir/processed/.

    Returns list of output paths written.
    """
    pre_dir  = os.path.join(raw_dir, PRE_PROCESSED_DIR)
    out_dir  = os.path.join(raw_dir, PROCESSED_DIR)
    os.makedirs(out_dir, exist_ok=True)

    csv_files = sorted([
        f for f in os.listdir(pre_dir)
        if f.endswith("_processed.csv")
    ])

    if not csv_files:
        print("  No pre-processed CSVs found.")
        return []

    written = []
    for fname in csv_files:
        in_path  = os.path.join(pre_dir, fname)
        out_path = os.path.join(out_dir, fname)

        if os.path.exists(out_path):
            print(f"  [skip]    {fname}  (processed CSV exists)")
            continue

        df_in  = pd.read_csv(in_path)
        df_out = _apply_filters(df_in, fname)

        dropped = len(df_in) - len(df_out)
        df_out.to_csv(out_path, index=False)

        label_counts = df_out["period_label"].value_counts().to_dict()
        print(f"  [filter]  {fname}")
        print(f"            → {len(df_out)} rows  (dropped {dropped})  |  {label_counts}")
        written.append(out_path)

    return written


# ── Dev test ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
        "~/Documents/financials/XBRLs/RELIANCE/raw"
    )

    print(f"Processing: {raw_dir}/pre-processed/\n")
    written = process_all(raw_dir)
    print(f"\nDone — {len(written)} CSV(s) written to processed/")
