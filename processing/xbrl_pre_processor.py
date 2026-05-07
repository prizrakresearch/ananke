"""
xbrl_processor.py — processes flat unprocessed CSVs into tagged, metadata-enriched CSVs.

For each CSV in raw/unprocessed/:
  - Parses filename → scrip_code, report_type, scope, fy
  - Tags every row with a human-readable period_label based on actual date ranges
  - Adds metadata columns: scrip_code, report_type, scope, fy
  - Saves to raw/processed/

Period labels (assigned per row):
  Duration rows:
    current_quarter  — shorter date range (the reported quarter itself)
    ytd              — YTD range starting Apr 1 (quarterly filings)
    full_year        — full Apr–Mar range (annual filings)
  Instant rows:
    current_bs       — most recent balance-sheet date
    prior_bs_1       — second most recent date
    prior_bs_2       — third most recent date
"""

import os
import re
import pandas as pd

PROCESSED_DIR   = "pre-processed"
UNPROCESSED_DIR = "unprocessed"


# Filename parsing

_SCOPE_MAP = {"S": "Standalone", "C": "Consolidated"}

def _parse_filename(fname: str) -> dict:
    """
    '500325-AR-S-FY26_unprocessed.csv'  → {scrip_code, report_type:'AR', scope:'Standalone', fy:'FY26'}
    '500325-Q4-C-FY25_unprocessed.csv'  → {scrip_code, report_type:'Q4', scope:'Consolidated', fy:'FY25'}
    """
    stem  = os.path.splitext(fname)[0]                  # strip .csv
    stem  = stem.removesuffix("_unprocessed")           # strip suffix
    parts = stem.split("-")
    if len(parts) < 4:
        raise ValueError(f"Unexpected filename format: {fname}")
    return {
        "scrip_code":  parts[0],
        "report_type": parts[1],            # AR | Q1 | Q2 | Q3 | Q4
        "scope":       _SCOPE_MAP.get(parts[2], parts[2]),
        "fy":          parts[3],
    }


# Period labelling

def _label_periods(df: pd.DataFrame, report_type: str) -> pd.Series:
    """
    Assigns a period_label to every row based on its date context.

    Strategy
    --------
    Duration rows
        Collect the unique (start_date, end_date) pairs present in the file.
        • If only one pair exists  → every duration row is 'current_quarter'
          (Q1 corner-case: the quarter *is* the YTD)
        • If two pairs exist:
            - The pair with more days → 'ytd'  (quarterly filings)
                                      → 'full_year' (annual filings)
            - The pair with fewer days → 'current_quarter'
        • Any extra pairs → 'other_duration'

    Instant rows
        Sort unique instant_dates descending.
        Most recent → 'current_bs', then 'prior_bs_1', 'prior_bs_2', etc.
    """
    labels = pd.Series("other", index=df.index, dtype=str)

    # Duration───
    dur_mask = df["period_type"] == "duration"
    if dur_mask.any():
        dur_df = df.loc[dur_mask].copy()
        dur_df["_start"] = pd.to_datetime(dur_df["start_date"])
        dur_df["_end"]   = pd.to_datetime(dur_df["end_date"])
        dur_df["_span"]  = (dur_df["_end"] - dur_df["_start"]).dt.days

        # Unique (start, end) combinations and their span in days
        unique_ranges = (
            dur_df[["_start", "_end", "_span"]]
            .drop_duplicates()
            .sort_values("_span")
        )

        n = len(unique_ranges)
        is_annual = (report_type == "AR")

        if n == 1:
            # Q1 (or any single-range filing): quarter equals YTD
            labels[dur_mask] = "current_quarter"

        elif n == 2:
            short_start = unique_ranges.iloc[0]["_start"]
            short_end   = unique_ranges.iloc[0]["_end"]
            long_start  = unique_ranges.iloc[1]["_start"]
            long_end    = unique_ranges.iloc[1]["_end"]

            long_label  = "full_year" if is_annual else "ytd"

            for idx in dur_df.index:
                s, e = dur_df.loc[idx, "_start"], dur_df.loc[idx, "_end"]
                if s == long_start and e == long_end:
                    labels[idx] = long_label
                elif s == short_start and e == short_end:
                    labels[idx] = "current_quarter"
                else:
                    labels[idx] = "other_duration"

        else:
            # More than two duration ranges — label longest as full_year/ytd,
            # shortest as current_quarter, anything in between as other_duration
            spans_sorted = unique_ranges["_span"].values
            min_span = spans_sorted[0]
            max_span = spans_sorted[-1]
            long_label = "full_year" if is_annual else "ytd"

            for idx in dur_df.index:
                s = dur_df.loc[idx, "_span"]
                if s == max_span:
                    labels[idx] = long_label
                elif s == min_span:
                    labels[idx] = "current_quarter"
                else:
                    labels[idx] = "other_duration"

    # Instant────
    inst_mask = df["period_type"] == "instant"
    if inst_mask.any():
        inst_df = df.loc[inst_mask].copy()
        inst_df["_idate"] = pd.to_datetime(inst_df["instant_date"])

        sorted_dates = sorted(inst_df["_idate"].unique(), reverse=True)
        rank_map = {d: i for i, d in enumerate(sorted_dates)}

        _bs_labels = ["current_bs", "prior_bs_1", "prior_bs_2", "prior_bs_3"]

        for idx in inst_df.index:
            rank = rank_map.get(inst_df.loc[idx, "_idate"], len(_bs_labels))
            labels[idx] = _bs_labels[rank] if rank < len(_bs_labels) else "other_instant"

    return labels


# Single-file processor ─────────────────────────────────────────────────────

def process_csv(csv_path: str, processed_dir: str) -> str:
    """
    Process a single unprocessed CSV and write it to processed_dir.

    Added columns (prepended):
        scrip_code, report_type, scope, fy, period_label

    Returns the output path.
    """
    fname = os.path.basename(csv_path)
    meta  = _parse_filename(fname)

    df = pd.read_csv(csv_path)

    # Tag period labels before inserting metadata so _label_periods gets
    # the original column positions it expects
    period_labels = _label_periods(df, meta["report_type"])

    # Prepend metadata columns
    df.insert(0, "scrip_code",  meta["scrip_code"])
    df.insert(1, "report_type", meta["report_type"])
    df.insert(2, "scope",       meta["scope"])
    df.insert(3, "fy",          meta["fy"])
    df.insert(4, "period_label", period_labels)

    out_fname = os.path.splitext(fname)[0].removesuffix("_unprocessed") + "_processed.csv"
    out_path  = os.path.join(processed_dir, out_fname)
    df.to_csv(out_path, index=False)
    return out_path


# Batch processor─

def process_all(raw_dir: str) -> list[str]:
    """
    Process all CSVs in raw_dir/unprocessed/ → raw_dir/processed/

    Returns list of processed CSV paths written.
    """
    unprocessed_dir = os.path.join(raw_dir, UNPROCESSED_DIR)
    processed_dir   = os.path.join(raw_dir, PROCESSED_DIR)
    os.makedirs(processed_dir, exist_ok=True)

    csv_files = sorted([
        f for f in os.listdir(unprocessed_dir)
        if f.endswith("_unprocessed.csv")
    ])

    if not csv_files:
        print("  No CSVs found in unprocessed/.")
        return []

    written = []
    for fname in csv_files:
        in_path  = os.path.join(unprocessed_dir, fname)
        out_fname = os.path.splitext(fname)[0].removesuffix("_unprocessed") + "_processed.csv"
        out_path  = os.path.join(processed_dir, out_fname)

        if os.path.exists(out_path):
            print(f"  [skip]     {fname}  (pre-processed CSV exists)")
            continue

        print(f"  [process]  {fname}")
        try:
            out_path = process_csv(in_path, processed_dir)
            df = pd.read_csv(out_path)
            label_counts = df["period_label"].value_counts().to_dict()
            print(f"             → {len(df)} rows  |  {label_counts}")
            written.append(out_path)
        except Exception as e:
            print(f"             → ERROR: {e}")

    return written


# Dev test────────

if __name__ == "__main__":
    import sys

    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
        "~/Documents/financials/XBRLs/RELIANCE/raw"
    )

    print(f"Processing CSVs in: {raw_dir}/unprocessed/\n")
    csvs = process_all(raw_dir)
    print(f"\nDone — {len(csvs)} CSV(s) processed.")
