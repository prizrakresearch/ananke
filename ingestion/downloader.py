"""
downloader.py — fetches and saves XBRL files from BSE given a filtered DataFrame.
"""

import os
import requests
import pandas as pd

BSE_BASE     = "https://www.bseindia.com"
FILINGS_ROOT = os.path.expanduser("~/Documents/financials/XBRLs")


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


def _fetch_file(link: str, dest: str) -> bool:
    r = requests.get(f"{BSE_BASE}{link}", headers=HEADERS, timeout=30)
    if r.status_code == 200:
        with open(dest, "wb") as f:
            f.write(r.content)
        return True
    return False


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

    - Tracks filename → link in manifest.csv to detect link changes across runs.
    - If a file exists and its link matches the manifest → skip.
    - If a file exists but the link differs → save as [!Duplicate]<filename> and warn.

    Returns {"saved": [...], "skipped": [...], "failed": [...], "duplicates": [...]}.
    """
    os.makedirs(output_dir, exist_ok=True)

    if registry_df is not None:
        symbol_dir = os.path.dirname(output_dir)  # one level up from raw/
        os.makedirs(symbol_dir, exist_ok=True)
        _save_registry(registry_df, symbol_dir, symbol)
        print()

    manifest = _load_manifest(output_dir)
    saved, skipped, failed, duplicates = [], [], [], []

    for _, row in df.iterrows():
        link = row["Link"]
        item = row["Item"]

        if not link:
            print(f"  [no link]  {item}")
            failed.append(item)
            continue

        filename = f"{item}.xml"
        dest = os.path.join(output_dir, filename)

        if os.path.exists(dest):
            existing_link = manifest.get(filename)
            if existing_link is None:
                # File exists but predates the manifest — register and skip
                manifest[filename] = link
                print(f"  [skip]     {filename}  (registered in manifest)")
                skipped.append(filename)
                continue
            elif existing_link == link:
                print(f"  [skip]     {filename}")
                skipped.append(filename)
                continue
            else:
                # Same filename, different source — download as duplicate
                dup_filename = f"[!Duplicate]{filename}"
                dup_dest = os.path.join(output_dir, dup_filename)
                print(f"  [!DUPLICATE] {filename}  ← link changed, saving as {dup_filename}")
                if _fetch_file(link, dup_dest):
                    manifest[dup_filename] = link
                    duplicates.append({
                        "original": filename,
                        "duplicate": dup_filename,
                        "original_link": existing_link,
                        "new_link": link,
                    })
                else:
                    print(f"               → FAILED to download duplicate")
                    failed.append(dup_filename)
                continue

        print(f"  [download] {filename}")
        if _fetch_file(link, dest):
            print(f"             → {os.path.getsize(dest):,} bytes")
            manifest[filename] = link
            saved.append(filename)
        else:
            print(f"             → FAILED")
            failed.append(filename)

    _save_manifest(manifest, output_dir)
    return {"saved": saved, "skipped": skipped, "failed": failed, "duplicates": duplicates}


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
