"""
pipeline.py — orchestrates the BSE XBRL download flow.

Run:
    python pipeline.py --symbol RELIANCE --period 2024-2026
    python pipeline.py --symbol RELIANCE --period 2024Q4-2026Q2 --q --c
    python pipeline.py --code 500325 --period 2024-2026 --a --sc
"""

from ingestion.input import parse_args
from ingestion.bse_xbrl_registry import fetch_registry
from ingestion.registry_filter import apply_filters
from ingestion.downloader import download, xbrl_output_dir, print_summary
from processing.xbrl_parser import process_all as parse_all
from processing.xbrl_pre_processor import process_all as processor_all
from processing.processor import process_all as filter_all
from processing.stitcher import stitch


def run(argv=None):
    # 1. Parse CLI input
    cfg = parse_args(argv)

    print(f"\n{'─' * 50}")
    print(f"  Symbol      : {cfg.symbol} ({cfg.scrip_code})")
    print(f"  Period      : {cfg.period_start}  →  {cfg.period_end}")
    print(f"  Filing type : {cfg.filing_type}")
    print(f"  Scope       : {cfg.scope}")
    print(f"  Statements  : {cfg.statements}")
    print(f"{'─' * 50}\n")

    # 2. Fetch full filing registry from BSE
    print(f"Fetching registry for {cfg.scrip_code}...")
    raw_df = fetch_registry(cfg.scrip_code)
    print(f"  {len(raw_df)} total filings found")

    # 3. Filter to requested period / type / scope
    filtered_df = apply_filters(raw_df, cfg)
    print(f"  {len(filtered_df)} filings match your criteria\n")

    if filtered_df.empty:
        print("Nothing to download.")
        return

    # 4. Download
    out_dir = xbrl_output_dir(cfg.symbol)
    print(f"Output dir  : {out_dir}\n")
    result = download(filtered_df, out_dir, registry_df=raw_df, symbol=cfg.symbol)

    # 5. Summary
    print_summary(result, cfg.symbol, out_dir)

    # 6. Parse any XMLs in raw/Raw XMLs/ → CSVs in unprocessed/
    print("Parsing XMLs...\n")
    parse_all(out_dir)
    print()

    # 7. Process unprocessed/ CSVs → tagged CSVs in processed/
    print("Processing CSVs...\n")
    processor_all(out_dir)
    print()

    # 8. Apply filters → processed/
    print("Filtering CSVs...\n")
    filter_all(out_dir)
    print()

    # 9. Stitch all processed CSVs → <symbol>_<split>.csv
    print("Stitching...\n")
    stitch(out_dir, cfg.symbol, statements=cfg.statements)
    print()


if __name__ == "__main__":
    run()
