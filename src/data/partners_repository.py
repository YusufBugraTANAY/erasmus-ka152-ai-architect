import json
import os
import difflib

DATA_PATH = os.path.join(os.path.dirname(__file__), "partners.json")

def load_partners():
    """partners.json dosyasından partner listesini yükler."""
    if not os.path.exists(DATA_PATH):
        # Fallback to partners_data.py if json not found
        try:
            from partners_data import PARTNERS
            return PARTNERS
        except ImportError:
            return []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

PARTNERS = load_partners()
PARTNER_NAMES = [p["name"] for p in PARTNERS]

def find_partner_fuzzy(raw_search):
    """Excel veya arama metninden fuzzy matching ile en iyi partner eşleşmesini bulur."""
    if not raw_search:
        return None
    clean = raw_search.strip().strip('"').strip("'")
    if not clean:
        return None
        
    # Tam eşleşme
    for p in PARTNER_NAMES:
        if p.lower() == clean.lower():
            return p
            
    # Alt dize eşleşmesi
    for p in PARTNER_NAMES:
        if clean.lower() in p.lower() or p.lower() in clean.lower():
            return p
            
    # Difflib Fuzzy match (%55 barajı)
    matches = difflib.get_close_matches(clean, PARTNER_NAMES, n=1, cutoff=0.55)
    return matches[0] if matches else None

def get_partner_details(name):
    """Partner adına göre detay nesnesi döndürür."""
    for p in PARTNERS:
        if p["name"] == name:
            return p
    return None
