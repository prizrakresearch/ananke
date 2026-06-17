"""
downloader.py — fetches and saves XBRL files from BSE given a filtered DataFrame.

File layout
-----------
XMLs land directly in raw/Raw XMLs/ at download time — never in raw/ itself.
Skips any file that already exists in raw/Raw XMLs/.
"""

import os
import random
import time

import pandas as pd
import requests

BSE_BASE     = "https://www.bseindia.com"
FILINGS_ROOT = os.environ.get(
    "ANANKE_OUTPUT_DIR",
    os.path.expanduser("~/Documents/financials/XBRLs"),
)

RAW_XML_SUBDIR = "Raw XMLs"


def xbrl_output_dir(symbol: str) -> str:
    """Returns ~/Documents/financials/XBRLs/<symbol>/raw"""
    return os.path.join(FILINGS_ROOT, symbol, "raw")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "*/*",
    "Referer": f"{BSE_BASE}/",
}


MANIFEST_FILE = "manifest.csv"

# Randomised delay between downloads: uniform [MIN, MAX] seconds
_DELAY_MIN = 0.5
_DELAY_MAX = 3.0


# XBRL mandate: BSE required XBRL filings from July 1, 2017.
# FY17 = Apr 2016–Mar 2017  → entirely pre-mandate
# FY18 Q1 = Apr–Jun 2017    → pre-mandate (mandate kicks in Jul 2017)
# FY18 Q2 onwards           → should have XBRL
_XBRL_MANDATE_FY   = 18   # FY18
_XBRL_MANDATE_QTR  = "Q1" # Q1 FY18 is still pre-mandate


def _no_xbrl_reason(item: str) -> str:
    """
    Return a human-readable reason why an item has no XBRL link.
    item format: 500325-AR-S-FY17  |  500325-Q1-C-FY18
    """
    parts = item.split("-")
    fy_str  = parts[3] if len(parts) >= 4 else ""
    qtr     = parts[1] if len(parts) >= 2 else ""

    if fy_str.startswith("FY") and fy_str[2:].isdigit():
        fy_num = int(fy_str[2:])
        if fy_num < _XBRL_MANDATE_FY:
            return f"pre-mandate filing ({fy_str} — XBRL required on BSE from Jul 2017)"
        if fy_num == _XBRL_MANDATE_FY and qtr == _XBRL_MANDATE_QTR:
            return f"pre-mandate filing ({fy_str} Q1 — XBRL required on BSE from Jul 2017)"

    return "no XBRL link in BSE registry"


def _is_missing(value) -> bool:
    """True if value is None, NaN, empty string, or the literal string 'nan'."""
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass
    return str(value).strip().lower() in ("", "nan", "none")


def _fetch_file(link: str, dest: str) -> str | None:
    """
    Download link to dest. Returns None on success, or a failure reason string.
    """
    try:
        r = requests.get(f"{BSE_BASE}{link}", headers=HEADERS, timeout=30)
    except requests.exceptions.ConnectionError as e:
        return f"connection error — {e}"
    except requests.exceptions.Timeout:
        return "timed out (30s)"
    except requests.exceptions.RequestException as e:
        return f"request error — {e}"

    if r.status_code != 200:
        return f"HTTP {r.status_code}"
    if len(r.content) == 0:
        return "empty response (0 bytes) — link exists but no XBRL file behind it"

    with open(dest, "wb") as f:
        f.write(r.content)
    return None


def _save_registry(registry_df: pd.DataFrame, output_dir: str, symbol: str) -> None:
    """Save the full XBRL registry for a scrip as a CSV mapping file."""
    path = os.path.join(output_dir, f"{symbol}_xbrl_registry.csv")
    registry_df.to_csv(path, index=False)
    print(f"  [registry] {os.path.basename(path)}  ({len(registry_df)} rows)")


def _load_manifest(output_dir: str) -> dict:
    """Load filename → link mapping from manifest.csv. Returns empty dict if none exists."""
    path = os.path.join(output_dir, MANIFEST_FILE)
    if not os.path.exists(path):
        return {}
    mf = pd.read_csv(path)
    return dict(zip(mf["filename"], mf["link"]))


def _save_manifest(manifest: dict, output_dir: str) -> None:
    """Persist the filename → link manifest to disk."""
    path = os.path.join(output_dir, MANIFEST_FILE)
    pd.DataFrame(
        [{"filename": f, "link": l} for f, l in manifest.items()]
    ).to_csv(path, index=False)


def download(df: pd.DataFrame, output_dir: str, registry_df: pd.DataFrame = None, symbol: str = "") -> dict:
    """
    Download all XBRL files in the filtered DataFrame.

    XMLs are saved directly to raw/Raw XMLs/ — never to raw/ itself.

    Skip rules (strict):
      - File already exists in raw/Raw XMLs/ AND link matches manifest → skip
      - File already exists in raw/Raw XMLs/ but link differs          → save as [!Duplicate] and warn
      - File does not exist anywhere                                    → download

    Returns {"saved": [...], "skipped": [...], "failed": [...], "duplicates": [...]}.
    """
    xml_dir = os.path.join(output_dir, RAW_XML_SUBDIR)
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(xml_dir, exist_ok=True)

    if registry_df is not None:
        symbol_dir = os.path.dirname(output_dir)  # one level up from raw/
        os.makedirs(symbol_dir, exist_ok=True)
        _save_registry(registry_df, symbol_dir, symbol)
        print()

    manifest = _load_manifest(output_dir)
    saved, skipped, failed, no_xbrl, duplicates = [], [], [], [], []

    for _, row in df.iterrows():
        link = row["Link"]
        item = row["Item"]

        if _is_missing(link):
            reason = _no_xbrl_reason(item)
            print(f"  [no xbrl]  {item}  — {reason}")
            no_xbrl.append(item)
            continue

        filename = f"{item}.xml"
        dest     = os.path.join(xml_dir, filename)

        if os.path.exists(dest):
            existing_link = manifest.get(filename)
            if existing_link is None:
                # File already on disk but not in manifest (downloaded before
                # manifest tracking was introduced) — register it now and skip.
                manifest[filename] = link
                print(f"  [skip]     {filename}  (already on disk — added to tracker)")
                skipped.append(filename)
            elif existing_link == link:
                print(f"  [skip]     {filename}")
                skipped.append(filename)
            else:
                # Same filename, different source link — flag as duplicate
                dup_filename = f"[!Duplicate]{filename}"
                dup_dest     = os.path.join(xml_dir, dup_filename)
                print(f"  [!DUPLICATE] {filename}  ← link changed, saving as {dup_filename}")
                err = _fetch_file(link, dup_dest)
                if err is None:
                    manifest[dup_filename] = link
                    duplicates.append({
                        "original": filename,
                        "duplicate": dup_filename,
                        "original_link": existing_link,
                        "new_link": link,
                    })
                else:
                    print(f"               → FAILED: {err}")
                    failed.append(dup_filename)
            continue

        delay = round(random.uniform(_DELAY_MIN, _DELAY_MAX), 1)
        print(f"  [download] {filename}  (delay {delay}s)")
        time.sleep(delay)

        err = _fetch_file(link, dest)
        if err is None:
            print(f"             → {os.path.getsize(dest):,} bytes  →  Raw XMLs/")
            manifest[filename] = link
            saved.append(filename)
        else:
            print(f"             → FAILED: {err}")
            failed.append(filename)

    _save_manifest(manifest, output_dir)
    return {"saved": saved, "skipped": skipped, "failed": failed, "no_xbrl": no_xbrl, "duplicates": duplicates}


def print_summary(result: dict, symbol: str, output_dir: str) -> None:
    """Print download summary and duplicate warnings."""
    duplicates = result.get("duplicates", [])

    print(f"\n{'─' * 50}")
    print(f"  Downloaded : {len(result['saved'])}")
    print(f"  Skipped    : {len(result['skipped'])}  (already existed, link unchanged)")
    print(f"  Failed     : {len(result['failed'])}")
    if duplicates:
        print(f"  Duplicates : {len(duplicates)}  ⚠️  link changed — verify contents!")
    print(f"{'─' * 50}")

    if duplicates:
        registry_csv = os.path.join(os.path.dirname(output_dir), f"{symbol}_xbrl_registry.csv")
        print(f"\n⚠️  WARNING — the following files have a new source link.")
        print(f"   Cross-reference with: {registry_csv}\n")
        for d in duplicates:
            print(f"   {d['original']}")
            print(f"     original link : {d['original_link']}")
            print(f"     new link      : {d['new_link']}")
            print(f"     saved as      : {d['duplicate']}")
    print()
