from curl_cffi import requests

def get_authenticated_session():
    session = requests.Session()
    AUTH_URL = "https://hsprov.healthsparq.com/api/healthsparq-public-login-service/v1/token"
    LOGIN_URL = "https://hsprov.healthsparq.com/healthsparq/public/service/login"
    
    auth_payload = {"brandCode": "HPNMED", "insurerCode": "HPNMED", "productCode": "UHCHPNMedicaid"}
    r1 = session.post(AUTH_URL, json=auth_payload, impersonate="chrome")
    token = r1.headers.get('Subject-Token')
    
    if not token:
        raise Exception("Auth Failed: No Token")

    # preserves the schema
    login_params = {"insurerCode": "HPNSHL_I", "brandCode": "HPNMED", "productCode": "UHCHPNMedicaid"}
    session.get(LOGIN_URL, params=login_params, headers={"Subject-Token": token}, impersonate="chrome")
    
    return session, token