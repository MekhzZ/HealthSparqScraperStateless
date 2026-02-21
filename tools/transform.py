import os
import json

class HealthSparqTransformer:
    def __init__(self):
        self.seen_providers = {}

    def get_attribute(self, attributes, key):
        for attr in attributes:
            if attr.get('key') == key:
                return attr.get('value')
        return None

    def parse_name(self, provider_obj, p_type, item):
        degrees = item.get('degreeCredentials', [])
        return {
            "unparsed_name": provider_obj.get('fullName', 'Unknown'),
            "gender": None,
            "provider_type": p_type,
            "npi": None,
            "license_number": None,
            "facility_name": provider_obj.get('fullName') if p_type == "organization" else None,
            "first_name": provider_obj.get('firstName') if p_type == "individual" else None,
            "middle_name": provider_obj.get('middleName') if p_type == "individual" else None,
            "last_name": provider_obj.get('lastName') if p_type == "individual" else None,
            "title": ", ".join(degrees) if degrees else None,
            "suffix": None,
            "rating": { "score": None, "scale": None }
        }

    def transform(self, raw_dir, output_file):
        for root, _, files in os.walk(raw_dir):
            for file in files:
                if not file.endswith('.json'): continue
                with open(os.path.join(root, file), 'r', encoding='utf-8') as f:
                    try: data = json.load(f)
                    except: continue

                    for item in data.get('providerResults', []):
                        attrs = item.get('attributes', [])
                        
                        # Get NPI for deduplication
                        npi_val = self.get_attribute(attrs, "CCA_GROUP_KEY_NPI")
                        npi = npi_val[0] if isinstance(npi_val, list) and npi_val else None
                        if not npi: continue

                        p_type = "organization" if item.get('providerCategoryCode') == "O" else "individual"
                        provider_obj = item.get('provider', {})
                        location = item.get('location', {})
                        address = location.get('address', {})

                        # PCP ID Validation: null if blank
                        raw_pcp_id = self.get_attribute(attrs, "CLIENT_LOCATION_ID")
                        pcp_id = raw_pcp_id if raw_pcp_id and str(raw_pcp_id).strip() else None

                        # Group Affiliations Extraction (using your provided structure)
                        groups_raw = self.get_attribute(attrs, "GROUP_AFFILIATIONS") or []
                        group_list = []
                        if isinstance(groups_raw, list):
                            for g in groups_raw:
                                if isinstance(g, dict) and g.get('name'):
                                    group_list.append({"name": g['name']})

                        # Hospital Affiliations Extraction
                        hospitals_raw = self.get_attribute(attrs, "HOSPITAL_AFFILIATIONS") or []
                        hospital_list = []
                        if isinstance(hospitals_raw, list):
                            for h in hospitals_raw:
                                h_name = h.get('name') if isinstance(h, dict) else h
                                if h_name: hospital_list.append({"name": h_name})

                        l1, city, state = address.get('line1', ''), address.get('city', ''), address.get('state', '')
                        zip_c = str(address.get('zip', ''))[:5]
                        
                        phones = [{"type": "phone", "value": location.get('phone')}]
                        for c in (self.get_attribute(attrs, "CONTACT") or []):
                            if c.get('type') == 'fax' and c.get('values'):
                                phones.append({"type": "fax", "value": c['values'][0].get('display')})

                        record = {
                            "networks": [{"name": "UHC HPN Medicaid", "tier": None}],
                            "provider": {
                                **self.parse_name(provider_obj, p_type, item),
                                "npi": str(npi),
                                "gender": "M" if self.get_attribute(attrs, "GENDER") == "Male" else "F" if self.get_attribute(attrs, "GENDER") == "Female" else None
                            },
                            "addresses": [{
                                "street_line_1": l1,
                                "street_line_2": None,
                                "city": city,
                                "state": state,
                                "zip": zip_c,
                                "office_name": location.get('name'),
                                "address_string": f"{l1}, {city}, {state} {zip_c}",
                                "phones": phones,
                                "languages": [{"name": l, "type": "primary" if i == 0 else "secondary"} for i, l in enumerate(self.get_attribute(attrs, "PROVIDER_LANGUAGES") or ["English"])],
                                "pcp": location.get('pcp', {}).get('eligible', False),
                                "pcp_id": pcp_id,
                                "accepting_new_patients": "Accepting all" in str(item.get('elevatedAttributes', [])),
                                "external_id": None
                            }],
                            "group_affiliations": group_list,
                            "hospital_affiliations": hospital_list,
                            "specialties": [{"name": s} for s in self.get_attribute(attrs, "SPECIALTY") or []]
                        }
                        self.seen_providers[npi] = record

        with open(output_file, 'w', encoding='utf-8') as out:
            for entry in self.seen_providers.values():
                out.write(json.dumps(entry) + "\n")

def transform_data(raw_dir, final_output_file):
    transformer = HealthSparqTransformer()
    transformer.transform(raw_dir, final_output_file)