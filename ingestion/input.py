"""
input.py — CLI argument parser for the BSE XBRL pipeline.

Mandatory:
  --symbol RELIANCE         ticker symbol
  --code 500325            scrip code (alternative to --symbol)
  --period 2024-2026        filing period (see formats below)

Period formats:
  2024-2026                 FY ending 2024 → FY ending 2026 (all quarters)
  2024Q4-2026Q3             Q4 of FY24 → Q3 of FY26
  2020-2026Q2               FY20 (all) → Q2 of FY26

Filing type (default = both annual + quarterly):
  --a                       annual only
  --q                       quarterly only
  --aq                      annual + quarterly (explicit)

Scope (default = both):
  --s                       standalone only
  --c                       consolidated only
  --sc / --cs               standalone + consolidated (explicit)

Statements (default = all):
  --IS                      income statement
  --BS                      balance sheet
  --CF                      cash flow
  (combine freely: --IS --BS)
"""

import argparse
import re
import sys
from dataclasses import dataclass, field
from typing import Optional

from ingestion.bse_smart_search import return_code


# Data structures
@dataclass
class PeriodBound:
    fy: str                     # API-style "2023-2024"
    quarter: Optional[str]      # "Q1"–"Q4" or None (= all quarters)

    def __str__(self):
        return f"{self.fy}{'/' + self.quarter if self.quarter else ''}"

@dataclass
class InputConfig:
    symbol: str
    scrip_code: str
    period_start: PeriodBound
    period_end: PeriodBound
    filing_type: str            # "annual" | "quarterly" | "both"
    scope: str                  # "standalone" | "consolidated" | "both"
    statements: list[str]       # ["IS", "BS", "CF"] — empty means all


# Period parsing: Parse 'YYYY' or 'YYYYQn' into a PeriodBound.
#Year N maps to FY (N-1)–N, e.g.: 
# 2024   → "2023-2024", no quarter filter
# 2026Q3 → "2025-2026", Q3
def _parse_bound(token: str) -> PeriodBound:
    m = re.fullmatch(r"(\d{4})(Q[1-4])?", token.strip())
    if not m:
        raise argparse.ArgumentTypeError(
            f"Bad period token '{token}'. Expected YYYY or YYYYQn (e.g. 2026Q3)."
        )
    year = int(m.group(1))
    quarter = m.group(2)
    return PeriodBound(fy=f"{year - 1}-{year}", quarter=quarter)

# Validate and split --period into (PeriodBound, PeriodBound).
def _parse_period(value: str):
    m = re.fullmatch(r"(\d{4}(?:Q[1-4])?)-(\d{4}(?:Q[1-4])?)", value.strip())
    if not m:
        raise argparse.ArgumentTypeError(
            f"Invalid --period '{value}'. "
            "Use YYYY-YYYY, YYYYQn-YYYYQn, or YYYY-YYYYQn."
        )
    start = _parse_bound(m.group(1))
    end   = _parse_bound(m.group(2))
    if start.fy > end.fy:
        raise argparse.ArgumentTypeError(
            f"Period start ({start.fy}) is after end ({end.fy})."
        )
    return start, end


# Symbol resolution: Resolve a ticker symbol into a BSE scrip code.
def _resolve_symbol(symbol: str) -> str:    
    code = return_code(symbol)

    if not code:
        print(
            f"Error: could not resolve symbol '{symbol}' "
            "to a BSE scrip code.",
            file=sys.stderr
        )
        sys.exit(1)
    return str(code)


# Scope resolution
def _resolve_scope(args) -> str:
    if args.sc or (args.s and args.c) or (not args.s and not args.c and not args.sc):
        return "both"
    if args.s:
        return "standalone"
    return "consolidated"


# Filing type resolution
def _resolve_filing_type(args) -> str:
    if args.aq or (args.a and args.q) or (not args.a and not args.q and not args.aq):
        return "both"
    if args.a:
        return "annual"
    return "quarterly"


# Argument parser
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="bse-xbrl",
        description="Download BSE XBRL filings for a company.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Mandatory
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--symbol", metavar="TICKER", help="BSE ticker symbol, e.g. RELIANCE.")
    src.add_argument("--code", metavar="SCRIP_CODE", help="BSE scrip code, e.g. 500325.")
    
    p.add_argument("--period", required=True, type=_parse_period, metavar="PERIOD",
                   help="Filing period, e.g. 2024-2026 or 2024Q4-2026Q3.")

    # Filing type — --a and --q can be combined; --aq is shorthand for both
    p.add_argument("--a",  action="store_true", help="Include annual filings.")
    p.add_argument("--q",  action="store_true", help="Include quarterly filings.")
    p.add_argument("--aq", action="store_true", help="Annual + quarterly (default).")

    # Scope — --s and --c can be combined; --sc/--cs is shorthand for both
    p.add_argument("--s",          action="store_true", help="Include standalone.")
    p.add_argument("--c",          action="store_true", help="Include consolidated.")
    p.add_argument("--sc", "--cs", action="store_true", dest="sc",
                   help="Standalone + consolidated (default).")

    # Scope (mutually exclusive)
    # Financial statements
    p.add_argument("--IS", dest="statements", action="append_const", const="IS",
                   help="Income statement.")
    p.add_argument("--BS", dest="statements", action="append_const", const="BS",
                   help="Balance sheet.")
    p.add_argument("--CF", dest="statements", action="append_const", const="CF",
                   help="Cash flow statement.")

    return p


# Public entry point
def parse_args(argv=None) -> InputConfig:
    parser = build_parser()
    args = parser.parse_args(argv)

    period_start, period_end = args.period

    if args.symbol:
        symbol = args.symbol.upper()
        scrip_code = _resolve_symbol(symbol)

    else:
        symbol = f"BSE_{args.code}"
        scrip_code = str(args.code)

    return InputConfig(
        symbol=symbol,
        scrip_code=scrip_code,
        period_start=period_start,
        period_end=period_end,
        filing_type=_resolve_filing_type(args),
        scope=_resolve_scope(args),
        statements=("all"
                    if not args.statements or set(args.statements) == {"IS", "BS", "CF"}
                    else args.statements),
    )


# Dev test
if __name__ == "__main__":
    cfg = parse_args()
    print(f"Symbol      : {cfg.symbol} ({cfg.scrip_code})")
    print(f"Period      : {cfg.period_start}  →  {cfg.period_end}")
    print(f"Filing type : {cfg.filing_type}")
    print(f"Scope       : {cfg.scope}")
    print(f"Statements  : {cfg.statements if cfg.statements else 'all'}")
