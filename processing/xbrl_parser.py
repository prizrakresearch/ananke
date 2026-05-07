"""
xbrl_parser.py — parses BSE XBRL (.xml) files into flat CSVs.

Reads from:  raw/Raw XMLs/           (XMLs land here directly from downloader)
Writes to:   raw/unprocessed/        (<stem>_unprocessed.csv)

Skip rule: if the output CSV already exists in raw/unprocessed/, the XML is
skipped entirely — no re-parsing.

Output CSV columns:
    element | value | context_id | period_type | start_date | end_date | instant_date
"""

import os
import xml.etree.ElementTree as ET
import pandas as pd

NS_XBRLI  = "http://www.xbrl.org/2003/instance"
NS_XBRLDI = "http://xbrl.org/2006/xbrldi"

RAW_XML_SUBDIR  = "Raw XMLs"    # XMLs live here permanently
UNPROCESSED_DIR = "unprocessed" # parsed CSVs go here


# Context parsing

def _parse_contexts(root: ET.Element) -> dict:
    """
    Returns a dict of context_id → {period_type, start_date, end_date, instant_date}.
    """
    contexts = {}
    for ctx in root.iter(f"{{{NS_XBRLI}}}context"):
        cid    = ctx.get("id")
        period = ctx.find(f"{{{NS_XBRLI}}}period")
        instant_el = period.find(f"{{{NS_XBRLI}}}instant")
        start_el   = period.find(f"{{{NS_XBRLI}}}startDate")
        end_el     = period.find(f"{{{NS_XBRLI}}}endDate")

        if instant_el is not None:
            contexts[cid] = {
                "period_type"  : "instant",
                "start_date"   : None,
                "end_date"     : None,
                "instant_date" : instant_el.text,
            }
        else:
            contexts[cid] = {
                "period_type"  : "duration",
                "start_date"   : start_el.text if start_el is not None else None,
                "end_date"     : end_el.text   if end_el   is not None else None,
                "instant_date" : None,
            }
    return contexts


# Data extraction

def parse_xbrl(xml_path: str) -> pd.DataFrame:
    """
    Parse a single XBRL XML file into a flat DataFrame.

    Returns columns:
        element, value, context_id, period_type, start_date, end_date, instant_date
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    contexts = _parse_contexts(root)
    rows = []

    for el in root.iter():
        ctx_id = el.get("contextRef")
        if not ctx_id or not el.text or not el.text.strip():
            continue

        local = el.tag.split("}")[-1] if "}" in el.tag else el.tag
        ctx   = contexts.get(ctx_id, {})

        rows.append({
            "element"      : local,
            "value"        : el.text.strip(),
            "context_id"   : ctx_id,
            "period_type"  : ctx.get("period_type"),
            "start_date"   : ctx.get("start_date"),
            "end_date"     : ctx.get("end_date"),
            "instant_date" : ctx.get("instant_date"),
        })

    return pd.DataFrame(rows)


# Batch processor

def process_all(raw_dir: str) -> list[str]:
    """
    Parse all .xml files in raw_dir/Raw XMLs/:
      - Skip if raw_dir/unprocessed/<stem>_unprocessed.csv already exists.
      - Write parsed CSV to raw_dir/unprocessed/.
      - XMLs stay in Raw XMLs/ permanently — nothing is moved.

    Returns list of CSV paths written.
    """
    xml_src  = os.path.join(raw_dir, RAW_XML_SUBDIR)
    csv_dest = os.path.join(raw_dir, UNPROCESSED_DIR)
    os.makedirs(xml_src,  exist_ok=True)
    os.makedirs(csv_dest, exist_ok=True)

    xml_files = [
        f for f in os.listdir(xml_src)
        if f.endswith(".xml") and not f.startswith("[!Duplicate]")
    ]

    if not xml_files:
        print("  No XML files found in Raw XMLs/ to parse.")
        return []

    written = []
    for fname in sorted(xml_files):
        xml_path = os.path.join(xml_src, fname)
        stem     = os.path.splitext(fname)[0]
        csv_path = os.path.join(csv_dest, f"{stem}_unprocessed.csv")

        if os.path.exists(csv_path):
            print(f"  [skip]   {fname}  (unprocessed CSV exists)")
            continue

        print(f"  [parse]  {fname}")
        try:
            df = parse_xbrl(xml_path)
            df.to_csv(csv_path, index=False)
            print(f"           → {len(df)} rows  →  unprocessed/{os.path.basename(csv_path)}")
            written.append(csv_path)
        except Exception as e:
            print(f"           → ERROR: {e}")

    return written


# Dev test

if __name__ == "__main__":
    import sys

    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
        "~/Documents/financials/XBRLs/RELIANCE/raw"
    )

    print(f"Processing XMLs in: {raw_dir}\n")
    csvs = process_all(raw_dir)
    print(f"\nDone — {len(csvs)} CSV(s) written.")
