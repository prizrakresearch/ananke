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

from processing.taxonomy_map import TAXONOMY_MAP, PRESENTATION_ORDER, TEMPLATE_GROUP, DISPLAY_LABEL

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
    "Other": 99,
}

# Template-aligned group order (BSE XBRL HTML viewer layout) — kept for reference
_TEMPLATE_GROUP_ORDER = {
    "Income": 0, "Expenses": 1, "Profit": 2, "Attribution": 3, "OCI": 4,
    "ShareCapital": 5, "EPS": 6, "Ratios": 7,
    "NoncurrentAssets": 10, "CurrentAssets": 11, "BSTotal": 12, "Equity": 13,
    "NoncurrentLiabilities": 14, "CurrentLiabilities": 15,
    "OperatingActivities": 20, "InvestingActivities": 21,
    "FinancingActivities": 22, "CashReconciliation": 23,
    "Other": 99,
}

# Human-readable section header labels for each group
_GROUP_LABELS = {
    "Income":                 "Income",
    "Expenses":               "Expenses",
    "ProfitCascade":          "Profit & Tax",
    "Profit":                 "Profit & Tax",
    "Attribution":            "Attribution",
    "OCI":                    "Other Comprehensive Income",
    "ShareCapital":           "Share Capital & Reserves",
    "EPS":                    "Earnings Per Share",
    "Ratios":                 "Financial Ratios",
    "NoncurrentAssets":       "Non-Current Assets",
    "CurrentAssets":          "Current Assets",
    "BSTotal":                "Totals",
    "Equity":                 "Equity",
    "NoncurrentLiabilities":  "Non-Current Liabilities",
    "CurrentLiabilities":     "Current Liabilities",
    "OperatingActivities":    "Cash Flow from Operating Activities",
    "InvestingActivities":    "Cash Flow from Investing Activities",
    "FinancingActivities":    "Cash Flow from Financing Activities",
    "CashReconciliation":     "Net Cash Flow",
    "Other":                  "Other (Unmapped)",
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


# Helpers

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


def _element_sort_key(elem: str, group_order: dict = _GROUP_ORDER) -> tuple:
    if elem in _SYNTHETIC_SORT:
        s, g, pos = _SYNTHETIC_SORT[elem]
        return (_STMT_ORDER.get(s, 99), group_order.get(g, 99), pos, elem)
    entry = TAXONOMY_MAP.get(elem)
    if entry:
        s, g, _ = entry
        pos = PRESENTATION_ORDER.get(elem, 999)
        return (_STMT_ORDER.get(s, 99), group_order.get(g, 99), pos, elem)
    return (99, 99, 999, elem)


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


_STMT_LABELS = {
    "IS": "Income Statement",
    "BS": "Balance Sheet",
    "CF": "Cash Flow Statement",
}

_EXCLUDED_GROUPS = {"Ratios"}

# Groups that get 1 blank row before their header
_GROUP_SPACER_1 = {
    "Expenses", "ProfitCascade", "Profit", "EPS",
    "CurrentAssets", "Equity", "NoncurrentLiabilities", "CurrentLiabilities",
    "InvestingActivities", "FinancingActivities", "Other",
}

# Groups that get 2 blank rows before their header
_GROUP_SPACER_2: set = set()

# Statement inference: CF keywords checked first, then BS, else IS default
_CF_KEYWORDS = ("cashflow", "classifiedas",)
_BS_KEYWORDS = ("asset", "liabilit", "equity", "borrowing", "receivable", "payable", "inventor",)


def _infer_stmt(element: str) -> str:
    e = element.lower()
    if any(k in e for k in _CF_KEYWORDS):
        return "CF"
    if any(k in e for k in _BS_KEYWORDS):
        return "BS"
    return "IS"


# Synthetic element names for Other catch-all rows (one per statement)
_OTHER_ELEM = {"IS": "OtherUnmappedIS", "BS": "OtherUnmappedBS", "CF": "OtherUnmappedCF"}

# Reverse map used by _element_sort_key and _inject_headers
_SYNTHETIC_SORT: dict[str, tuple[str, str, int]] = {
    "BasicSharesOutstanding":   ("IS", "EPS",   48),
    "DilutedSharesOutstanding": ("IS", "EPS",   49),
    "OtherUnmappedIS":          ("IS", "Other",  0),
    "OtherUnmappedBS":          ("BS", "Other",  0),
    "OtherUnmappedCF":          ("CF", "Other",  0),
}

# Display labels for synthetic Other rows (checked before DISPLAY_LABEL)
_OTHER_DISPLAY = {
    "OtherUnmappedIS": "Other / Unclassified",
    "OtherUnmappedBS": "Other / Unclassified",
    "OtherUnmappedCF": "Other / Unclassified",
}


def _inject_headers(wide: pd.DataFrame) -> pd.DataFrame:
    """
    - Drops Ratios and EPS rows (can't be crore-scaled alongside P&L figures).
    - Inserts a statement header row + 3 blank spacer rows before each new statement.
    - Inserts a group header row before each new group within a statement.
    - Inserts 1 blank row before most group headers and 2 blank rows before
      Non-Current Assets and Cash Flow from Operating Activities.
    """
    period_cols = [c for c in wide.columns if c not in ("element", "statement", "group")]

    wide = wide.copy()
    wide.insert(3, "is_subtotal",
                wide["element"].map(lambda e: TAXONOMY_MAP.get(e, (None, None, False))[2]))

    # Drop excluded groups
    wide = wide[~wide["group"].isin(_EXCLUDED_GROUPS)].reset_index(drop=True)

    def _blank(label, stmt, grp):
        row = {"element": label, "statement": stmt, "group": grp, "is_subtotal": None}
        row.update({c: None for c in period_cols})
        return row

    rows = []
    prev_stmt  = None
    prev_group = None

    for _, row in wide.iterrows():
        stmt  = row["statement"]
        group = row["group"]

        if stmt != prev_stmt:
            # 3 blank spacer rows between statements (skip before the very first)
            if prev_stmt is not None:
                for _ in range(3):
                    rows.append(_blank("", stmt, group))
            # Statement header
            rows.append(_blank(_STMT_LABELS.get(stmt, stmt), stmt, group))
            prev_stmt  = stmt
            prev_group = None

        if group != prev_group:
            # Blank spacer rows before group header
            n_blanks = 2 if group in _GROUP_SPACER_2 else (1 if group in _GROUP_SPACER_1 else 0)
            for _ in range(n_blanks):
                rows.append(_blank("", stmt, group))
            # Group header
            label = _GROUP_LABELS.get(group, group)
            rows.append(_blank(label, stmt, group))
            prev_group = group

        d = row.to_dict()
        d["element"] = _OTHER_DISPLAY.get(d["element"], DISPLAY_LABEL.get(d["element"], d["element"]))
        rows.append(d)

    result = pd.DataFrame(rows, columns=["element", "statement", "group", "is_subtotal"] + period_cols)
    return result.reset_index(drop=True)


def _append_share_counts(wide: pd.DataFrame, period_cols: list) -> pd.DataFrame:
    """
    Append two computed rows at the end of the EPS section:
        BasicSharesOutstanding   = ProfitLossForPeriod / BasicEPS  (continuing + discontinued)
        DilutedSharesOutstanding = ProfitLossForPeriod / DilutedEPS

    Values are in number of shares (raw rupee profit ÷ rupees-per-share).
    Rows are inserted directly after the last EPS row.
    """
    _PAT  = "ProfitLossForPeriod"
    _BEPS = "BasicEarningsLossPerShareFromContinuingAndDiscontinuedOperations"
    _DEPS = "DilutedEarningsLossPerShareFromContinuingAndDiscontinuedOperations"

    def _get_row(elem):
        mask = wide["element"] == elem
        if mask.any():
            return wide.loc[mask, period_cols].iloc[0]
        return None

    pat  = _get_row(_PAT)
    beps = _get_row(_BEPS)
    deps = _get_row(_DEPS)

    if pat is None or (beps is None and deps is None):
        return wide

    new_rows = []
    for label, eps_row in [("BasicSharesOutstanding", beps), ("DilutedSharesOutstanding", deps)]:
        if eps_row is None:
            continue
        pat_num  = pd.to_numeric(pat,     errors="coerce")
        eps_num  = pd.to_numeric(eps_row, errors="coerce")
        shares   = (pat_num / eps_num).where(eps_num != 0)
        row_data = {"element": label, "statement": "IS", "group": "EPS"}
        row_data.update(shares.to_dict())
        new_rows.append(row_data)

    if not new_rows:
        return wide

    # Find insertion point: after last EPS row
    eps_mask = wide["group"] == "EPS"
    if eps_mask.any():
        insert_after = eps_mask[eps_mask].index[-1]
        top    = wide.iloc[:insert_after + 1]
        bottom = wide.iloc[insert_after + 1:]
        new_df = pd.DataFrame(new_rows, columns=wide.columns)
        wide   = pd.concat([top, new_df, bottom], ignore_index=True)
    else:
        wide = pd.concat([wide, pd.DataFrame(new_rows, columns=wide.columns)], ignore_index=True)

    return wide


def _build_other_rows(unmapped: pd.DataFrame, period_cols: list[str]) -> pd.DataFrame:
    """
    Aggregate unmapped elements into one catch-all row per statement.

    For each element, statement is inferred from its name (CF > BS > IS).
    Canonical period selection is then applied using that inferred statement
    so the value chosen matches the period kept for mapped rows in the same
    statement.  Numeric values are summed per (statement, period column).

    Returns rows with columns [element, statement, group, *period_cols] —
    one row per statement that has at least one non-null unmapped value.
    """
    if unmapped.empty:
        return pd.DataFrame(columns=["element", "statement", "group"] + period_cols)

    df = unmapped.copy()
    df["statement"] = df["element"].map(_infer_stmt)
    df = _resolve_canonical(df)
    df["_col"] = df.apply(_col_label, axis=1)
    df["_val"] = pd.to_numeric(df["value"], errors="coerce")

    rows = []
    for stmt, stmt_df in df.groupby("statement"):
        if stmt not in _OTHER_ELEM:
            continue
        agg = stmt_df.groupby("_col")["_val"].sum()
        row = {"element": _OTHER_ELEM[stmt], "statement": stmt, "group": "Other"}
        for col in period_cols:
            v = agg.get(col)
            row[col] = None if (v is None or pd.isna(v)) else v
        if all(row.get(c) is None for c in period_cols):
            continue
        rows.append(row)

    if not rows:
        return pd.DataFrame(columns=["element", "statement", "group"] + period_cols)
    return pd.DataFrame(rows, columns=["element", "statement", "group"] + period_cols)


def _pivot(df: pd.DataFrame, group_order: dict = _GROUP_ORDER, unmapped: pd.DataFrame | None = None) -> pd.DataFrame:
    """
    Pivot long df → wide (elements × periods), ordered and metadata-tagged.

    group_order controls row ordering and group assignment.  Pass
    _TEMPLATE_GROUP_ORDER to use BSE-template-aligned group names instead.

    unmapped: long-format rows whose statement == "unmapped".  When provided,
    these are aggregated into one catch-all "Other" row per statement and
    appended at the end of each statement's section.
    """
    use_template = group_order is _TEMPLATE_GROUP_ORDER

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
    wide = wide.loc[sorted(wide.index, key=lambda e: _element_sort_key(e, group_order))]

    def _group_label(e):
        entry = TAXONOMY_MAP.get(e, (None, None, None))
        if use_template:
            return TEMPLATE_GROUP.get(e, entry[1])
        return entry[1]

    wide.insert(0, "group",     wide.index.map(_group_label))
    wide.insert(0, "statement", wide.index.map(lambda e: TAXONOMY_MAP.get(e, (None, None, None))[0]))
    wide = wide.reset_index()

    # Drop rows that are entirely NaN across all period columns
    period_cols = [c for c in wide.columns if c not in ("element", "statement", "group")]
    wide = wide.dropna(subset=period_cols, how="all").reset_index(drop=True)

    # Append derived share-count rows
    wide = _append_share_counts(wide, period_cols)

    # Append Other (unmapped) aggregate rows
    if unmapped is not None and not unmapped.empty:
        other_df = _build_other_rows(unmapped, period_cols)
        if not other_df.empty:
            wide = pd.concat([wide, other_df], ignore_index=True)

    # Re-sort all rows — _element_sort_key handles synthetic rows via _SYNTHETIC_SORT
    wide = wide.loc[sorted(wide.index, key=lambda i: _element_sort_key(wide.at[i, "element"], group_order))]
    wide = wide.reset_index(drop=True)

    # Inject section headers and is_subtotal column
    wide = _inject_headers(wide)

    return wide


# Main

def stitch(raw_dir: str, symbol: str, statements: list[str] | str = "all") -> list[str]:
    """
    Concatenate, deduplicate, resolve canonical periods, and pivot processed
    CSVs into 4 wide tables:
        AR_Standalone | AR_Consolidated | QR_Standalone | QR_Consolidated

    statements: "all" (default) or a list subset of ["IS", "BS", "CF"].
    When not "all", only rows for the requested statements are included in each
    output file.  XBRL files always bundle all statements — this filter applies
    at the stitching stage only and does not affect what is downloaded.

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

    # 1. Load & concatenate ───────
    frames = []
    for fname in csv_files:
        frames.append(pd.read_csv(os.path.join(processed_dir, fname)))
        print(f"  [read]  {fname}  ({len(frames[-1])} rows)")

    long_df = pd.concat(frames, ignore_index=True)
    print(f"\n  Total long rows : {len(long_df)}")

    # 2. Separate mapped financial rows from unmapped
    financial = long_df[long_df["statement"] != "unmapped"].copy()
    unmapped  = long_df[long_df["statement"] == "unmapped"].copy()
    print(f"  Financial rows  : {len(financial)}")
    print(f"  Unmapped rows   : {len(unmapped)}")

    # 3. Deduplicate (aggregate context > sub-item breakdown)
    financial = _dedup(financial)
    unmapped  = _dedup(unmapped)
    print(f"  After dedup     : {len(financial)}  (financial)  {len(unmapped)}  (unmapped)")

    # 4. Resolve canonical period for mapped rows
    # (canonical resolution for unmapped is deferred to _build_other_rows,
    #  which infers statement per element before applying _CANONICAL)
    financial = _resolve_canonical(financial)
    print(f"  After canonical : {len(financial)}\n")

    # 5. Split into 4 cuts and pivot each
    written = []
    for split_name, criteria in _SPLITS.items():
        scope = criteria["scope"]
        rtype = criteria["report_type"]

        if rtype == "AR":
            mask          = (financial["scope"] == scope) & (financial["report_type"] == "AR")
            unmapped_mask = (unmapped["scope"]   == scope) & (unmapped["report_type"]  == "AR")
        else:
            mask          = (financial["scope"] == scope) & (financial["report_type"].isin(_QR_TYPES))
            unmapped_mask = (unmapped["scope"]   == scope) & (unmapped["report_type"].isin(_QR_TYPES))

        subset          = financial[mask]
        unmapped_subset = unmapped[unmapped_mask]

        # Apply statement filter if not "all"
        if statements != "all":
            stmt_set        = set(statements)
            subset          = subset[subset["statement"].isin(stmt_set)]
            unmapped_subset = unmapped_subset[
                unmapped_subset["element"].map(_infer_stmt).isin(stmt_set)
            ]

        if subset.empty:
            print(f"  [{split_name}]  no data — skipped")
            continue

        wide      = _pivot(subset, unmapped=unmapped_subset)
        drop_cols = [c for c in ("statement", "group", "is_subtotal", "is_header") if c in wide.columns]
        wide.drop(columns=drop_cols, inplace=True)
        out_path = os.path.join(symbol_dir, f"{symbol}_{split_name}.csv")
        wide.to_csv(out_path, index=False)
        print(f"  [{split_name}]  {wide.shape[0]} rows × {wide.shape[1]} cols  →  {os.path.basename(out_path)}")
        written.append(out_path)

    return written


# Dev test

if __name__ == "__main__":
    import sys

    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
        "~/Documents/financials/XBRLs/RELIANCE/raw"
    )
    symbol = sys.argv[2] if len(sys.argv) > 2 else "RELIANCE"

    print(f"Stitching: {raw_dir}/processed/\n")
    stitch(raw_dir, symbol)
