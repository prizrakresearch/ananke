import requests
import json
from datetime import datetime
import pandas as pd

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.bseindia.com/",
}

def fetch_registry(company_code):
    session = requests.Session()

    session.get(
        "https://www.bseindia.com/",
        headers=HEADERS
        )
    
    r = session.get(
        "https://api.bseindia.com/BseIndiaAPI/api/Result_Arch_ng/w",
        params={"scrip_cd": company_code},
        headers=HEADERS,        
    )

    r.raise_for_status()

    data = r.json()
    rows = data["Table"]
    processed = []

    for row in rows:
        # FY Conversion: 2025-2026 -> FY26
        year_raw = row.get("Year", "") 
        fy = "FY" + year_raw[-2:] if year_raw else None

        # Report Type Identification: Consolidated / Standalone /unidentified
        quarter_raw = row.get("Quarter", "")
        item = quarter_raw
        
        q_lower = quarter_raw.lower()

        if q_lower.startswith("cons"):
            report_scope = "Consolidated"
        elif q_lower.startswith("stan"):
            report_scope = "Standalone"
        else:
            report_scope = "Unidentified"

        # Filing Date Formatting: DD-MM-YYYY, HH:MM:SS.sss
        filing_raw = row.get("Filing_Date_Time")
        filing_formatted = None

        if filing_raw:
            dt = datetime.fromisoformat(filing_raw)
            filing_formatted = dt.strftime("%d-%m-%Y, %H:%M:%S.%f")[:-4]
        
        # Report Type
        fq_name = row.get("Fld_QuarterName") or ""
        fq_lower = fq_name.lower()
        
        if fq_lower == "year":
            report_type = "AR"
        elif fq_lower == "quarter":
            report_type = "QR"
        elif fq_lower == "half year":
            report_type = "HY"
        else:
            report_type = "Unknown"
        
        #Quarterly Identification
        quarterly = "-"

        if report_type == "QR":
            item_parts = item.lower().split("-")
            if "mar" in item_parts:
                quarterly = "Q4"
            elif "dec" in item_parts:
                quarterly = "Q3"
            elif "sep" in item_parts:
                quarterly = "Q2"
            elif "jun" in item_parts:
                quarterly = "Q1"
            else:
                quarterly = "Unknown"
        
        # UID Creation
        if report_type in ["AR", "HY"]:
            UID = f"{company_code}-{report_type}-{report_scope[:1].upper()}-{fy}"
        elif report_type == "QR":
            UID = f"{company_code}-{quarterly}-{report_scope[:1].upper()}-{fy}"
        else:
            UID = f"{company_code}-UK-{report_scope[:1].upper()}-{fy}"
        
        # Link: prefer standalone, fall back to consolidated, empty string if neither
        # Empty string instead of None so pandas doesn't silently convert to float NaN
        link = row.get("stand_xbrl_link") or row.get("conso_xbrl_link") or ""

        # Final Output
        processed.append({
            "Item": UID,
            "Year": fy,
            "Report Type": report_type,
            "Quarterly": quarterly,
            "Scope": report_scope,        
            "Link": link,
            "Filing_Date_Time": filing_formatted
        })

    return pd.DataFrame(processed)


if __name__ == "__main__":
    import json
    df = fetch_registry(500325)
    print(json.dumps(df.to_dict(orient="records"), indent=2))