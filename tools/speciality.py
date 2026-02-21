from bs4 import BeautifulSoup
import os

def get_specialities(file_path="input/home.html"):
    if not os.path.exists(file_path):
        return []

    with open(file_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")
    
    # Target the specific drawer container
    drawer = soup.find("div", {"data-test": "drawer-content", "id": "6EHRkkD"})
    if not drawer:
        return []

    specialties = []
    # Find all labels within the checkbox components
    labels = drawer.find_all("label", {"data-test": True})
    
    for label in labels:
        data_attr = label["data-test"] # e.g., "checkbox-SPECIALTY:Addiction..."
        if data_attr.startswith("checkbox-SPECIALTY:"):
            # Strip the prefix to get the raw specialty value
            clean_value = data_attr.replace("checkbox-SPECIALTY:", "")
            specialties.append(clean_value)
                
    return specialties

if __name__ == "__main__":
    specs = get_specialities()
    print(f"Extracted {len(specs)} raw specialty values.")
    if specs:
        for s in specs:
            print(f"{s}")