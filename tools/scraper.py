from curl_cffi import requests

def fetch_shard_raw(session, token, specialty, page=1):
    SEARCH_URL = "https://hsprov.healthsparq.com/healthsparq/public/service/v4/search"
    headers = {
        "Subject-Token": token,
        "Content-Type": "application/json",
        "Referer": "https://hsprov.healthsparq.com/"
    }
    payload = {
        "clientCode": "HPNMED",
        "filters": [f"SPECIALTY:{specialty}"],
        "location": "Nevada, US",
        "page": page,
        "pageSize": 100, # 100 data points per page
        "productCode": "UHCHPNMedicaid",
        "radius": 25,
        "searchCategory": "GENERAL",
        "locationDetails": {
            "state": "Nevada", "stateCode": "NV",
            "latitude": 40.07112, "longitude": -116.598822, 
            "locationType": "STATE"
        }
    }
    try:
        resp = session.post(SEARCH_URL, json=payload, headers=headers, impersonate="chrome")
        return resp.json() if resp.status_code == 200 else None
    except Exception:
        return None