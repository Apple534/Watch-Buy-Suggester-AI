# watches_db.py
"""
Expanded watch "database" with more entries per budget-tier.
Each watch has: name (full), model (model number), price (exact tier), category ("men"/"women").
filter_watches(budget, category) returns watches whose price == budget and category matches.
"""

WATCHES_BY_PRICE = {
    500: [
        {"name": "Timex Classic Mini", "model": "TMX-500-MN", "price": 500, "category": "men"},
        {"name": "Sonata Everyday 500", "model": "SON-500-MN", "price": 500, "category": "men"},
        {"name": "Fastrack Urban 500", "model": "FTR-500-MN", "price": 500, "category": "men"},
        {"name": "Fastrack Fashion 500", "model": "FTR-500-WM", "price": 500, "category": "women"},
        {"name": "Sonata Chic Lite 500", "model": "SONC-500-WM", "price": 500, "category": "women"},
        {"name": "Timex Easy 500", "model": "TMXE-500-MN", "price": 500, "category": "men"},
    ],
    1000: [
        {"name": "Sonata Elegant 1000", "model": "SON-1000-WM", "price": 1000, "category": "women"},
        {"name": "Casio Youth 1000", "model": "CAS-1000-MN", "price": 1000, "category": "men"},
        {"name": "Timex Weekender 1000", "model": "TMX-1000-MN", "price": 1000, "category": "men"},
        {"name": "Fossil Tailor 1000", "model": "FOS-1000-WM", "price": 1000, "category": "women"},
        {"name": "Sonata Neo 1000", "model": "SONN-1000-MN", "price": 1000, "category": "men"},
        {"name": "Casio Classic 1000", "model": "CASC-1000-WM", "price": 1000, "category": "women"},
    ],
    1500: [
        {"name": "Titan Neo 1500", "model": "TIT-1500-MN", "price": 1500, "category": "men"},
        {"name": "Fossil Minimal 1500", "model": "FOS-1500-WM", "price": 1500, "category": "women"},
        {"name": "Casio Analog 1500", "model": "CAS-1500-MN", "price": 1500, "category": "men"},
        {"name": "Timex Sport 1500", "model": "TMXS-1500-MN", "price": 1500, "category": "men"},
        {"name": "Sonata Glam 1500", "model": "SONG-1500-WM", "price": 1500, "category": "women"},
        {"name": "Fastrack Bold 1500", "model": "FTRB-1500-MN", "price": 1500, "category": "men"},
    ],
    2000: [
        {"name": "Titan Raga 2000", "model": "TIT-2000-WM", "price": 2000, "category": "women"},
        {"name": "Fossil Machine 2000", "model": "FOS-2000-MN", "price": 2000, "category": "men"},
        {"name": "Timex Expedition 2000", "model": "TMX-2000-MN", "price": 2000, "category": "men"},
        {"name": "Casio Enticer 2000", "model": "CAS-E2000-MN", "price": 2000, "category": "men"},
        {"name": "Sonata Urban 2000", "model": "SONU-2000-WM", "price": 2000, "category": "women"},
        {"name": "Fossil Neutra 2000", "model": "FOSN-2000-MN", "price": 2000, "category": "men"},
    ],
    2500: [
        {"name": "Casio Enticer 2500", "model": "CAS-2500-MN", "price": 2500, "category": "men"},
        {"name": "Sonata Chic 2500", "model": "SON-2500-WM", "price": 2500, "category": "women"},
        {"name": "Fossil Carlie 2500", "model": "FOS-2500-WM", "price": 2500, "category": "women"},
        {"name": "Titan Start 2500", "model": "TIT-S2500-MN", "price": 2500, "category": "men"},
        {"name": "Timex Classic 2500", "model": "TMX-2500-MN", "price": 2500, "category": "men"},
        {"name": "Casio Dress 2500", "model": "CASD-2500-WM", "price": 2500, "category": "women"},
    ],
    3000: [
        {"name": "Titan Edge 3000", "model": "TIT-3000-MN", "price": 3000, "category": "men"},
        {"name": "Casio Sheen 3000", "model": "CAS-3000-WM", "price": 3000, "category": "women"},
        {"name": "Timex Classic 3000", "model": "TMX-3000-MN", "price": 3000, "category": "men"},
        {"name": "Fossil Townsman 3000", "model": "FOST-3000-MN", "price": 3000, "category": "men"},
        {"name": "Sonata Luxe 3000", "model": "SONL-3000-WM", "price": 3000, "category": "women"},
        {"name": "Casio Urban 3000", "model": "CASU-3000-MN", "price": 3000, "category": "men"},
    ],
    3500: [
        {"name": "Fossil Grant 3500", "model": "FOS-3500-MN", "price": 3500, "category": "men"},
        {"name": "Titan Raga Premium 3500", "model": "TIT-3500-WM", "price": 3500, "category": "women"},
        {"name": "Casio Premium 3500", "model": "CAS-3500-MN", "price": 3500, "category": "men"},
        {"name": "Timex Voyager 3500", "model": "TMXV-3500-MN", "price": 3500, "category": "men"},
        {"name": "Fossil Preston 3500", "model": "FOSP-3500-MN", "price": 3500, "category": "men"},
        {"name": "Sonata Pearl 3500", "model": "SONP-3500-WM", "price": 3500, "category": "women"},
    ],
    4000: [
        {"name": "Fossil Townsman 4000", "model": "FOS-4000-MN", "price": 4000, "category": "men"},
        {"name": "Sonata Luxe 4000", "model": "SON-4000-WM", "price": 4000, "category": "women"},
        {"name": "Timex Mariner 4000", "model": "TMX-4000-MN", "price": 4000, "category": "men"},
        {"name": "Casio Edifice 4000", "model": "CAS-E4000-MN", "price": 4000, "category": "men"},
        {"name": "Titan Reserve 4000", "model": "TIT-R4000-MN", "price": 4000, "category": "men"},
        {"name": "Fossil Stella 4000", "model": "FOSS-4000-WM", "price": 4000, "category": "women"},
    ],
    4500: [
        {"name": "Casio Classic 4500", "model": "CAS-4500-MN", "price": 4500, "category": "men"},
        {"name": "Fossil Mini 4500", "model": "FOS-4500-WM", "price": 4500, "category": "women"},
        {"name": "Titan Elite 4500", "model": "TIT-4500-MN", "price": 4500, "category": "men"},
        {"name": "Timex Heritage 4500", "model": "TMXH-4500-MN", "price": 4500, "category": "men"},
        {"name": "Sonata Elegance 4500", "model": "SONE-4500-WM", "price": 4500, "category": "women"},
        {"name": "Casio Royale 4500", "model": "CASR-4500-MN", "price": 4500, "category": "men"},
    ],
    5000: [
        {"name": "Fossil Leather 5000", "model": "FOS-5000-MN", "price": 5000, "category": "men"},
        {"name": "Titan Luxe 5000", "model": "TIT-5000-WM", "price": 5000, "category": "women"},
        {"name": "Casio Gents 5000", "model": "CAS-5000-MN", "price": 5000, "category": "men"},
        {"name": "Timex Executive 5000", "model": "TMXE-5000-MN", "price": 5000, "category": "men"},
        {"name": "Fossil Jacqueline 5000", "model": "FOSJ-5000-WM", "price": 5000, "category": "women"},
        {"name": "Sonata Premium 5000", "model": "SONP-5000-WM", "price": 5000, "category": "women"},
    ],
}

# Flattened list (optional)
ALL_WATCHES = []
for tier_list in WATCHES_BY_PRICE.values():
    ALL_WATCHES.extend(tier_list)

def filter_watches(budget, category):
    """
    Return watches whose price == budget and category match.
    Example:
        filter_watches(500, "men")
    """
    try:
        budget_val = int(budget)
    except:
        return []

    cat = (category or "").strip().lower()
    if cat not in ("men", "women"):
        return []

    tier_list = WATCHES_BY_PRICE.get(budget_val, [])
    return [w.copy() for w in tier_list if w.get("category", "").lower() == cat]
