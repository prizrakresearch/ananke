import json

import requests

headers = {
    'accept': 'application/json, text/plain, */*',
    'accept-language': 'en-GB,en-US;q=0.9,en;q=0.8',
    'origin': 'https://www.bseindia.com',
    'priority': 'u=1, i',
    'referer': 'https://www.bseindia.com/',
    'sec-ch-ua': '"Google Chrome";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?1',
    'sec-ch-ua-platform': '"Android"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-site',
    'user-agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Mobile Safari/537.36',
}

params = {
    'scrip_cd': '500325',
}

response = requests.get('https://api.bseindia.com/BseIndiaAPI/api/Result_Arch_ng/w', params=params, headers=headers)

print(response.status_code)

data = response.json()

print(len(data["Table"]))

print(json.dumps(data["Table"][:5], indent=2))