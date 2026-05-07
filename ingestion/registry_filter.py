import pandas as pd
from ingestion.input import InputConfig, PeriodBound

QUARTER_ORDER = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}


# Helpers
def _fy_label(fy_string: str) -> str:
    """'2023-2024' → 'FY24'"""
    return "FY" + fy_string[-2:]

def _fy_range(start: PeriodBound, end: PeriodBound) -> list[str]:
    """Return every FY label between start and end inclusive.
    e.g. start.fy='2023-2024', end.fy='2025-2026' → ['FY24', 'FY25', 'FY26']
    """
    start_num = int(start.fy[-2:])
    end_num   = int(end.fy[-2:])
    return [f"FY{y:02d}" for y in range(start_num, end_num + 1)]

# Main filter
def apply_filters(df: pd.DataFrame, cfg: InputConfig) -> pd.DataFrame:
    """
    Filter the registry DataFrame according to InputConfig.

    Expected DataFrame columns (from bse_xbrl_registry.fetch_registry):
        Year, Report Type, Quarterly, Scope, Link, Filing_Date_Time, Item
    """
    df = df.copy()
    start = cfg.period_start
    end   = cfg.period_end

    # Step 1: year range
    valid_fys = _fy_range(start, end)
    df = df[df["Year"].isin(valid_fys)]

    # Step 2: trim quarters at the start boundary
    # e.g. period starts at 2024Q4 → drop Q1/Q2/Q3 rows in FY24
    if start.quarter:
        start_fy  = _fy_label(start.fy)
        start_ord = QUARTER_ORDER[start.quarter]
        drop_mask = (
            (df["Year"] == start_fy) &
            (df["Report Type"] == "QR") &
            (df["Quarterly"].map(QUARTER_ORDER) < start_ord)
        )
        df = df[~drop_mask]

    # Step 3: trim quarters at the end boundary
    # e.g. period ends at 2026Q3 → drop Q4 rows in FY26
    if end.quarter:
        end_fy  = _fy_label(end.fy)
        end_ord = QUARTER_ORDER[end.quarter]
        drop_mask = (
            (df["Year"] == end_fy) &
            (df["Report Type"] == "QR") &
            (df["Quarterly"].map(QUARTER_ORDER) > end_ord)
        )
        df = df[~drop_mask]

    # Step 4: filing type
    if cfg.filing_type == "annual":
        df = df[df["Report Type"] == "AR"]
    elif cfg.filing_type == "quarterly":
        df = df[df["Report Type"] == "QR"]
    elif cfg.filing_type == "both":
        df = df[df["Report Type"].isin(["AR", "QR"])]

    # Step 5: scope
    if cfg.scope == "standalone":
        df = df[df["Scope"] == "Standalone"]
    elif cfg.scope == "consolidated":
        df = df[df["Scope"] == "Consolidated"]
    # "both" → keep all

    return df.reset_index(drop=True)


# Dev test
if __name__ == "__main__":
    from bse_xbrl_registry import fetch_registry
    from input import parse_args

    cfg = parse_args()
    print(f"\nFetching registry for {cfg.symbol} ({cfg.scrip_code})...")
    raw_df = fetch_registry(cfg.scrip_code)

    print(f"Raw rows     : {len(raw_df)}")    
    filtered_df = apply_filters(raw_df, cfg)
    print(f"Filtered rows: {len(filtered_df)}")
    print()
    print(filtered_df.to_string(index=False))