# Oracle Ticker Data

## BSE Addresses
- BSE_Data: https://www.bseindia.com/BSEDATA
- BSE_Domain: https://api.bseindia.com
- BSE_Domain_APIUrl: https://api.bseindia.com/BseIndiaAPI/api
- BSE_Domain_RealtimeUrl: https://api.bseindia.com/RealTimeBseIndiaAPI/api
- BSE_India: https://www.bseindia.com
- BSE_Orgin: https://beta.bseindia.com
- BSE_SocketURL: https://bnotification.bseindia.com

## Retrieving the List of Available Securities
---

###### BSE User Accessable Link: 
https://www.bseindia.com/corporates/list_scrips

###### API Search Parameters

| Params | Optionality | UI Acceptable Values | API Acceptable Values |
| --- | --- | --- | --- |
| Segment | Mandatory | `Equity T+1`, `Equity T+0`, `MF/ETF`, `Hybrid Security`, `Municipal Bonds`, `Preference Shares`, `Debentures and Bonds`, `Equity - Institutional Series`, `Commercial Papers`, `SSE` | `Equity`, `EQT0`, `MF/ETF`, `Hybrid Security`, `Municipal Bonds`, `Preference Shares`, `Debentures and Bonds`, `Equity - Institutional Series`, `Commercial Papers`, `SSE` |
| Status | Optional | `Active`, `Suspended`, `Delisted` | `Active`, `Suspended`, `Delisted` |
| Security Name | Optional | Enter security name / code / ID / ISIN | string |
| Groups | Optional | `A`, `B`, `E`, `F`, `FC`, `GC`, `I`, `IF`, `IP`, `M`, `MS`, `MT`, `P`, `R`, `SE`, `T`, `TS`, `W`, `X`, `XD`, `XT`, `Y`, `Z`, `ZP`, `ZY` | `A`, `B`, `E`, `F`, `FC`, `GC`, `I`, `IF`, `IP`, `M`, `MS`, `MT`, `P`, `R`, `SE`, `T`, `TS`, `W`, `X`, `XD`, `XT`, `Y`, `Z`, `ZP`, `ZY` |

The `get_tickers.py` script downloads the list of active BSE securities and saves the consolidated dataset to `bse_securities_master.csv`.


How it works:

- Uses the BSE list-of-scrip API endpoint at `https://api.bseindia.com/BseIndiaAPI/api/ListofScripData/w`
- Requests data for the configured segments in `SEGMENTS` (`Equity` and `EQT0`)
- Converts each segment response into a `pandas.DataFrame`
- Appends a `source_segment` column to preserve which segment the row came from
- Concatenates the segment dataframes into one combined dataset
- Detects the available security code column from possible names like `SCRIP_CD`, `SC_CODE`, `SecurityCode`, `scripcode`, or `Scripcode`
- Drops duplicate securities by the security code column
- Saves the final output to `bse_securities_master.csv`

Run the script with:

```bash
python get_tickers.py
```

The resulting file is:

- `bse_securities_master.csv`: master list of BSE securities pulled from the API

## Retrieve the list of companies on basis of keyword search
---

###### Smart Search API Endpoint:
https://api.bseindia.com/BseIndiaAPI/api/ListScripSmartSearch_ng/w

###### Smart Search Parameters

| Params | Optionality | Values |
| --- | --- | --- |
| searchString | Mandatory | string |
| segment_filter | Optional | integer or `None` (client-side SEGMENT filter) |

The `bse_smart_search.py` script performs BSE smart search queries and returns a filtered list of matching securities.

How it works:

- Uses the BSE smart search endpoint at `https://api.bseindia.com/BseIndiaAPI/api/ListScripSmartSearch_ng/w`
- Sends the `searchString` parameter from user input
- Filters returned results by `SEGMENT` if a segment filter is enabled
- Maps each result to a simplified structure with `Symbol`, `Security`, `Code`, and `ISIN`
- If the input exactly matches an `ID` after uppercasing both the input and returned IDs, returns only the matched `scripcode`

Run the script with:

```bash
python bse_smart_search.py
```
