import os
import requests
import pandas as pd

# Configuration
BASE_URL = "https://api.bseindia.com/BseIndiaAPI/api/ListofScripData/w"
SEGMENTS = ["Equity", "EQT0"]
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://www.bseindia.com/",
    "Accept": "application/json"
}

def fetch_segment(segment):
    params = {
        "Group": "",
        "Scripcode": "",
        "segment": segment,
        "status": "Active"
    }

    print(f"Fetching: {segment}")

    r = requests.get(
        BASE_URL,
        params=params,
        headers=HEADERS,
        timeout=30
    )

    r.raise_for_status()
    
    data = r.json()
    
    if isinstance(data, dict) and "Table" in data:
        data = data["Table"]
    
    print(f"Rows received: {len(data)}")
    return pd.DataFrame(data)


def get_bse_securities_master(save_output=False, output_path="artifacts/bse_securities_master.csv"):
    all_dfs = []

    for segment in SEGMENTS:
        df = fetch_segment(segment)
        df["source_segment"] = segment
        all_dfs.append(df)

    # Merge
    combined_df = pd.concat(
        all_dfs,
        ignore_index=True
    )

    print(f"\nTotal rows before dedupe: {len(combined_df)}")
    print("\nRaw data sample (first 10 rows):")
    print(combined_df.head(10).to_string(index=False))
    
    possible_cols = [
        "SCRIP_CD",
        "SC_CODE",
        "SecurityCode",
        "scripcode",
        "Scripcode"
    ]
    
    security_col = None
    
    for col in possible_cols:
        if col in combined_df.columns:
            security_col = col
            break
    
    if security_col is None:
        raise Exception(
            "Could not find security code column.\n"
            f"Columns found:\n{combined_df.columns.tolist()}"
        )

    # Deduplicate
    combined_df = combined_df.drop_duplicates(
        subset=[security_col]
    )
    
    print(f"Total rows after dedupe: {len(combined_df)}")
    
    if save_output:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        combined_df.to_csv(
            output_path,
            index=False
        )
    
        print("\nSaved:")
        print(f" - {output_path}")
    
    print("\nColumns:")
    print(combined_df.columns.tolist())
    return combined_df

df = get_bse_securities_master(save_output=True)

print(df.head())