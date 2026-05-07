import requests
import json

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.bseindia.com/",
}

r = requests.get(
    "https://api.bseindia.com/BseIndiaAPI/api/Result_Arch_ng/w",
    params={"scrip_cd": "500325"},
    headers=HEADERS,
    timeout=15,
)

r.raise_for_status()

data = r.json()
#print(data)
rows = data["Table"]

output_fields = [
    "Year",
    "Quarter",
    "qtr",
    "stand_xbrl_link",
    "conso_xbrl_link",
    "Filing_Date_Time",
    "Fld_QuarterName"
]

filtered = [
    {k: row.get(k) for k in output_fields}
    for row in rows
]

pretty = json.dumps(filtered, indent=2)
print("\n".join(pretty.splitlines()[:200]))