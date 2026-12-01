"""Domain lexicon for BizScout AI.

Two pieces of business knowledge live here:

1. CONCEPTS - canonical terms so that "cartons", "boxes" and "corrugated" all map to
   the same TF-IDF feature ("packaging"). This is lightweight NLP normalisation.
2. COMPLEMENTS - which industries naturally trade with each other along a value chain
   (supplier <-> buyer, producer <-> distributor, ...). This drives the
   "complementary business relationship" logic.
"""

CONCEPTS: dict[str, list[str]] = {
    "packaging": ["carton", "cartons", "box", "boxes", "corrugated", "pouch", "pouches", "wrapper", "wrappers",
                  "bottle", "bottles", "container", "containers", "packing", "label", "labels", "packaging"],
    "logistics": ["transport", "transportation", "freight", "shipping", "shipment", "trucking", "courier",
                  "delivery", "warehouse", "warehousing", "fleet", "cargo", "distribution", "supply chain"],
    "software": ["software", "app", "apps", "application", "applications", "saas", "erp", "crm", "platform",
                 "website", "web", "mobile", "portal", "dashboard", "automation", "cloud"],
    "marketing": ["marketing", "seo", "branding", "advertising", "ads", "social media", "campaign",
                  "campaigns", "promotion", "digital marketing", "content"],
    "food": ["food", "snack", "snacks", "beverage", "beverages", "grocery", "dairy", "bakery", "juice",
             "spices", "rice", "grain", "grains", "flour", "edible", "processed food"],
    "agri": ["farm", "farms", "farming", "crop", "crops", "produce", "vegetables", "fruits", "organic",
             "harvest", "agriculture", "agricultural", "fertilizer", "seeds", "paddy"],
    "textile": ["fabric", "fabrics", "cotton", "yarn", "textile", "textiles", "silk", "linen", "weaving",
                "garment", "garments", "denim", "knitwear"],
    "apparel": ["apparel", "clothing", "clothes", "fashion", "uniform", "uniforms", "tshirt", "shirts",
                "dresses", "readymade"],
    "electronics": ["electronic", "electronics", "circuit", "circuits", "pcb", "sensor", "sensors", "iot",
                    "semiconductor", "led", "battery", "batteries", "wiring"],
    "manufacturing": ["manufacturing", "fabrication", "machining", "cnc", "moulding", "molding", "assembly",
                      "components", "parts", "tooling", "casting", "industrial"],
    "construction": ["construction", "building", "civil", "cement", "steel", "bricks", "concrete",
                     "contractor", "contracting", "infrastructure", "interior", "interiors"],
    "energy": ["solar", "renewable", "wind", "energy", "inverter", "inverters", "power", "photovoltaic"],
    "health": ["health", "healthcare", "clinic", "hospital", "medical", "diagnostic", "diagnostics",
               "pharma", "pharmaceutical", "medicine", "medicines", "wellness"],
    "finance": ["finance", "financial", "loan", "loans", "lending", "accounting", "audit", "tax",
                "insurance", "payments", "payment", "bookkeeping", "credit"],
    "education": ["education", "training", "course", "courses", "learning", "school", "tutoring",
                  "coaching", "upskilling", "elearning"],
    "hospitality": ["hotel", "hotels", "restaurant", "restaurants", "catering", "tourism", "travel",
                    "resort", "cafe", "cafes", "hospitality"],
    "retail": ["retail", "store", "stores", "shop", "shops", "outlet", "outlets", "supermarket",
               "ecommerce", "e-commerce", "marketplace", "wholesale"],
    "printing": ["printing", "print", "offset", "flexo", "digital printing", "stationery"],
    "chemical": ["chemical", "chemicals", "resin", "polymer", "plastics", "plastic", "adhesive",
                 "adhesives", "dyes", "coating", "coatings", "solvent"],
    "furniture": ["furniture", "wooden", "wood", "timber", "carpentry", "modular", "cabinets"],
    "automotive": ["automotive", "vehicle", "vehicles", "auto", "car", "cars", "ev", "motor", "motors"],
}

_CONCEPT_LOOKUP: dict[str, str] = {}
for _concept, _terms in CONCEPTS.items():
    for _t in _terms:
        _CONCEPT_LOOKUP[_t.lower()] = _concept


def concept_for(term: str) -> str | None:
    return _CONCEPT_LOOKUP.get(term.lower())


# Industries are normalised via keyword -> canonical industry.
INDUSTRY_ALIASES: dict[str, str] = {
    "food and beverage": "food", "food & beverage": "food", "food processing": "food",
    "fmcg": "food", "food": "food", "beverage": "food", "dairy": "food",
    "agriculture": "agriculture", "agri": "agriculture", "farming": "agriculture", "agritech": "agriculture",
    "packaging": "packaging", "printing": "printing", "publishing": "printing",
    "manufacturing": "manufacturing", "industrial": "manufacturing", "engineering": "manufacturing",
    "logistics": "logistics", "transport": "logistics", "transportation": "logistics",
    "supply chain": "logistics", "warehousing": "logistics",
    "retail": "retail", "wholesale": "retail", "e-commerce": "ecommerce", "ecommerce": "ecommerce",
    "it services": "it", "information technology": "it", "it": "it", "technology": "it",
    "software": "software", "saas": "software",
    "textiles": "textiles", "textile": "textiles", "apparel": "apparel", "fashion": "apparel",
    "garments": "apparel",
    "healthcare": "healthcare", "health": "healthcare", "medical": "healthcare",
    "pharmaceuticals": "pharma", "pharma": "pharma",
    "construction": "construction", "real estate": "realestate", "property": "realestate",
    "education": "education", "edtech": "education",
    "marketing": "marketing", "advertising": "marketing", "digital marketing": "marketing",
    "finance": "finance", "fintech": "finance", "banking": "finance", "insurance": "finance",
    "hospitality": "hospitality", "tourism": "hospitality", "travel": "hospitality",
    "automotive": "automotive", "electronics": "electronics",
    "renewable energy": "energy", "energy": "energy", "solar": "energy",
    "chemicals": "chemicals", "chemical": "chemicals", "furniture": "furniture",
}

# Pairs of canonical industries that trade along a value chain. Symmetric.
_PAIRS = [
    ("agriculture", "food"), ("food", "packaging"), ("food", "retail"), ("food", "logistics"),
    ("food", "hospitality"), ("food", "ecommerce"), ("agriculture", "logistics"),
    ("agriculture", "retail"), ("agriculture", "chemicals"), ("agriculture", "energy"),
    ("packaging", "manufacturing"), ("packaging", "printing"), ("packaging", "ecommerce"),
    ("packaging", "retail"), ("packaging", "pharma"), ("packaging", "chemicals"),
    ("packaging", "logistics"),
    ("logistics", "ecommerce"), ("logistics", "retail"), ("logistics", "manufacturing"),
    ("textiles", "apparel"), ("apparel", "retail"), ("apparel", "ecommerce"),
    ("textiles", "chemicals"), ("textiles", "manufacturing"), ("textiles", "printing"),
    ("software", "healthcare"), ("software", "finance"), ("software", "education"),
    ("software", "retail"), ("software", "logistics"), ("software", "hospitality"),
    ("software", "ecommerce"), ("software", "manufacturing"),
    ("it", "education"), ("it", "healthcare"), ("it", "finance"), ("it", "retail"),
    ("it", "manufacturing"), ("it", "logistics"),
    ("construction", "realestate"), ("construction", "manufacturing"), ("construction", "furniture"),
    ("construction", "energy"), ("construction", "chemicals"),
    ("furniture", "realestate"), ("furniture", "hospitality"), ("furniture", "retail"),
    ("healthcare", "pharma"), ("pharma", "chemicals"), ("pharma", "retail"),
    ("electronics", "manufacturing"), ("electronics", "automotive"), ("electronics", "energy"),
    ("automotive", "manufacturing"), ("automotive", "logistics"), ("automotive", "chemicals"),
    ("energy", "manufacturing"), ("energy", "realestate"),
    ("finance", "realestate"), ("finance", "retail"), ("finance", "manufacturing"),
    ("hospitality", "realestate"), ("education", "marketing"),
]
COMPLEMENTS: set[frozenset] = {frozenset(p) for p in _PAIRS}

# Horizontal service industries are useful to almost everybody.
HORIZONTAL = {"marketing", "it", "software", "finance", "logistics"}


def canonical_industry(name: str) -> str:
    n = (name or "").strip().lower().replace("&", "and")
    if n in INDUSTRY_ALIASES:
        return INDUSTRY_ALIASES[n]
    for key, canon in INDUSTRY_ALIASES.items():
        if key in n:
            return canon
    return n


def industry_relationship(a: str, b: str) -> tuple[float, str]:
    """Return (score 0..1, label) for two industry names."""
    ca, cb = canonical_industry(a), canonical_industry(b)
    if not ca or not cb:
        return 0.3, "unknown"
    if frozenset((ca, cb)) in COMPLEMENTS:
        return 1.0, "complementary"
    if ca == cb:
        return 0.5, "same"
    if ca in HORIZONTAL or cb in HORIZONTAL:
        return 0.6, "horizontal"
    return 0.15, "unrelated"
