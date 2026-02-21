import json
import os

def validate_output(file_path):
    required_root = ["networks", "provider", "addresses", "group_affiliations", "hospital_affiliations", "specialties"]
    required_provider = ["unparsed_name", "gender", "provider_type", "npi", "facility_name", "title", "rating"]
    required_address = ["street_line_1", "city", "state", "zip", "address_string", "phones", "languages", "pcp", "pcp_id"]

    total = 0
    failed = 0
    
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            total += 1
            errors = []
            try:
                record = json.loads(line)
                for key in required_root:
                    if key not in record: errors.append(f"Missing root key: '{key}'")
                
                provider = record.get("provider", {})
                for key in required_provider:
                    if key not in provider: errors.append(f"Missing provider field: '{key}'")
                
                addresses = record.get("addresses", [])
                if not addresses:
                    errors.append("Empty 'addresses' list")
                else:
                    addr = addresses[0]
                    for key in required_address:
                        if key not in addr: errors.append(f"Missing address field: '{key}'")
                    if addr.get("pcp_id") == "":
                        errors.append("pcp_id is a blank string (should be null)")

                if errors:
                    failed += 1
                    print(f"Line {i} Failed: {', '.join(errors)}")

            except json.JSONDecodeError:
                failed += 1
                print(f"Line {i} Error: Invalid JSON")

    print(f"\nTotal: {total} | Passed: {total - failed} | Failed: {failed}")

if __name__ == '__main__':
    validate_output('output/final_output.jsonl')
    