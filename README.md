# HealthSparq Provider Data Extraction & Sharding

## Overview
This repository contains a data synchronization engine designed to aggregate provider information from the HealthSparq Nevada Medicaid portal. The project successfully navigated a high-security environment (Imperva WAF) to retrieve **3,865** unique provider records, bypassing the platform's 300-result visibility cap through advanced sharding and stateless authentication.

## Thinking Process & Architecture Decisions

1. **The "Stateless" Shift** : Early analysis revealed that traditional cookie-based sessions were volatile and heavily monitored by the (Web Application Firewall)WAF.

    - Decision: I implemented a Stateless Token Handshake.

    - Execution: The system programmatically extracts a Subject-Token and performs a backend "activation" via the HPNSHL_I insurer gateway. This token is then used as a primary authentication header, providing a more stable and higher-throughput connection than a standard browser session.

2. **Overcoming the 300-Result Cap (Specialty Sharding)** : The HealthSparq API enforces a hard index limit; it will not serve more than 300 results for a single search query regardless of pagination.

    - Decision: To capture the complete dataset of 3,865 records, I implemented Specialty-Based Sharding.

    - Execution: By extracting all 129 internal specialty codes and running them as individual shards, the engine ensures each query stays below the 300-limit, making 100% of the database visible.

3. **Preserving Product-Specific Identity** : The requirement to maintain affinity with the UnitedHealthcare HPN Medicaid line was treated as a core constraint.

    - Execution: The identifiers ```insurerCode=HPNSHL_I```, ```brandCode=HPNMED```, and ```productCode=UHCHPNMedicaid``` were hardcoded into both the authentication handshake and the search payloads. This ensures the data collected is strictly filtered to the relevant insurance network.

## Project Structure

```
    .
    ├── input
    │   └── home.html                               # source file for speciality extraction
    ├── logs
    │   └── sample.log                              # log file of running code
    ├── output
    │   ├── final_output.jsonl                      # final output fulfilling required schema
    │   └── nevada/{speciality}/{page}.json         # realtime file saved
    ├── README.md
    ├── requirements.txt
    ├── run_transform.py                            # calls tools/transform.py
    ├── tools
    │   ├── __init__.py                             # for tools initiation
    │   ├── no_cookie_login.py                      # stateless token exchange
    │   ├── scraper.py                              # API data extraction with 100 per req
    │   ├── speciality.py                           # extracts speciality from html DOM
    │   └── transform.py                            # deduplicate raw jsons into final output 
    ├── validate.py                                 # validates output/final_output.jsonl over schema
    └── workflows
        ├── __init__.py
        └── nv_sync.py                              # orchestrates tools except transform
```

## Optimization & Respectful Scraping
To ensure longevity and respect server resources, the following "Polite Scraping" features were integrated:

- **Linear Backoff with Jitter:** Randomized delays between requests (3–12 seconds) to avoid robotic signatures.

- **Reactive Re-authentication:** Instead of hitting the server with "health checks," the system only refreshes the token if a request is challenged (401/440).

- **Resume Capability:** The orchestrator checks for existing directories. If the process stops, it skips completed specialties, saving bandwidth and time.

## Setup & Installation
The project utilizes curl_cffi to mimic a legitimate browser TLS fingerprint (Chrome 120), which is critical for bypassing modern WAFs. This project is built in python 3.12.3 (linux). Virtual environment should be make based on the user OS.

```
    python3.12 -m venv .env
    source .env/bin/activate                        # follows linux
    pip install -r requirements.txt
    export PYTHONPATH=$PYTHONPATH:.
    python workflows/nv_sync.py
```

## Output
- **Data Integrity:** Data is saved in real-time as raw JSON shards, preserving all backend metadata.

- **Unique Count:** 3,865 Providers.

- **Verification Logic:** While the portal counts "Provider-at-Location" instances (~4.5k), this engine de-duplicates by the unique Provider ID to ensure a clean, analysis-ready dataset.
