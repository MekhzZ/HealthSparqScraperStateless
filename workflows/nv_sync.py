import os, json, time, random
from tools.no_cookie_login import get_authenticated_session
from tools.scraper import fetch_shard_raw
from tools.speciality import get_specialities

def sync():
    session, token = get_authenticated_session()
    specialties = get_specialities()
    base_dir = "output/nevada"

    for spec in specialties:
        safe_spec = "".join([c if c.isalnum() else "_" for c in spec]).strip("_")
        spec_dir = os.path.join(base_dir, safe_spec)
        if os.path.exists(spec_dir) and len(os.listdir(spec_dir)) > 0:
                    print(f"[-] Skipping {spec} (Already processed)")
                    continue
        os.makedirs(spec_dir, exist_ok=True)

        for page in range(1, 4):
            file_path = os.path.join(spec_dir, f"{page}.json")
            if os.path.exists(file_path): continue

            print(f"[*] Fetching: {spec} | Page {page}...")
            raw_data = fetch_shard_raw(session, token, spec, page=page)
            
            if raw_data is None or "errorCode" in str(raw_data):
                print("[!] Session invalidated. Refreshing token...")
                time.sleep(random.uniform(5, 8))
                session, token = get_authenticated_session()
                raw_data = fetch_shard_raw(session, token, spec, page=page)

            if not raw_data: break

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(raw_data, f, indent=4)

            results = raw_data.get('providerResults', [])
            print(f"  Fetched {len(results)} providers for {spec} page {page}.")
            if len(results) < 100: break
            
            time.sleep(random.uniform(3.0, 5.0))

        time.sleep(random.uniform(5.0, 8.0))

if __name__ == "__main__":
    sync()