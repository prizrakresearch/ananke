import requests
import json

BASE_URL = "https://api.bseindia.com/BseIndiaAPI/api/ListScripSmartSearch_ng/w"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://www.bseindia.com/",
    "Accept": "application/json"
}

def smart_search(search_string, segment_filter=1):
    params = {
        "searchString": search_string
    }
    
    print(f"Searching for: {search_string}")
    
    r = requests.get(
        BASE_URL,
        params=params,
        headers=HEADERS,
        timeout=30
    )
    
    r.raise_for_status()
    data = r.json()
    
    # Filter by segment if specified
    if segment_filter is not None:
        data = [item for item in data if item.get("SEGMENT") == segment_filter]
        print(f"\nFiltered results (Segment {segment_filter}):")
    else:
        print("\nResponse:")
    
    filtered_data = [
        {
            "Symbol": item.get("ID"),
            "Security": item.get("extra"),
            "Code": item.get("scripcode"),
            "ISIN": item.get("ISIN")
        }
        for item in data
    ]

    print(json.dumps(filtered_data, indent=2))
    
    return filtered_data

def return_code(search_string):
    params = {
        "searchString": search_string
    }
    
    print(f"Searching for: {search_string}")
    
    r = requests.get(
        BASE_URL,
        params=params,
        headers=HEADERS,
        timeout=30
    )
    
    r.raise_for_status()
    data = r.json()

    search_id = str(search_string or "").strip().upper()
    for item in data:
        item_id = item.get("ID")
        if isinstance(item_id, str) and item_id.strip().upper() == search_id:
            code = item.get("scripcode")
            print(f"Exact ID match found: {item_id} -> {code}")
            return code

    print("No exact ID match found; returning smart search results.")
    return smart_search(search_string)


print(return_code("RELIANCE"))