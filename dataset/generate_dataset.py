"""Reproducible sample-data generator for BizScout AI.

Usage:  python generate_dataset.py [total=400]

Keeps the 37 hand-written businesses in `handwritten_businesses.csv` and adds generated ones until the
total is reached. Offerings and needs are drawn from industry pools whose needs point at *other* industries'
offerings, so the dataset contains real supplier -> customer chains for the matching and value-chain engines.
The data is synthetic (names, contacts and figures are invented).
"""
import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 2026

CITIES = [
    ("Bengaluru", "Karnataka"), ("Mysuru", "Karnataka"), ("Hubballi", "Karnataka"), ("Mangaluru", "Karnataka"),
    ("Chennai", "Tamil Nadu"), ("Coimbatore", "Tamil Nadu"), ("Tiruppur", "Tamil Nadu"), ("Madurai", "Tamil Nadu"),
    ("Hyderabad", "Telangana"), ("Warangal", "Telangana"), ("Kochi", "Kerala"), ("Thiruvananthapuram", "Kerala"),
    ("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Nagpur", "Maharashtra"), ("Nashik", "Maharashtra"),
    ("Ahmedabad", "Gujarat"), ("Surat", "Gujarat"), ("Vadodara", "Gujarat"), ("Rajkot", "Gujarat"),
    ("Delhi", "Delhi"), ("Gurugram", "Haryana"), ("Noida", "Uttar Pradesh"), ("Lucknow", "Uttar Pradesh"),
    ("Jaipur", "Rajasthan"), ("Indore", "Madhya Pradesh"), ("Kolkata", "West Bengal"), ("Bhubaneswar", "Odisha"),
    ("Visakhapatnam", "Andhra Pradesh"), ("Ludhiana", "Punjab"),
]
STATE_WEIGHT_CITIES = ["Bengaluru"] * 4 + ["Chennai"] * 2 + ["Mumbai"] * 2 + ["Pune"] * 2 + ["Hyderabad"] * 2

# industry -> (name stems, name suffixes, products, services, needs, description templates)
I = {
 "Agriculture": (["Green Field", "Harvest", "Agro", "Krishi", "Sunrise", "Kisan", "Fresh Roots", "Terra"],
   ["Farms", "Agri Collective", "Growers", "Produce Co", "Agri Inputs"],
   ["organic vegetables", "millets and grains", "fresh fruits", "paddy", "spices", "pulses", "seeds", "organic fertilizer", "bio-pesticides"],
   ["farm advisory", "soil testing", "contract farming", "farm to market supply"],
   ["cold chain delivery logistics", "eco-friendly packaging bags", "farm management software", "drip irrigation equipment", "solar pumps", "buyers for produce such as food processors and retailers", "transport trucks", "agri finance and crop insurance"],
   ["{n} grows and supplies {p} to processors and retailers.", "{n} is a farm business supplying {p} with traceable sourcing."]),
 "Apparel": (["Urban", "Weave", "Thread", "Style", "Loom", "Fashion", "Stitch", "Cotton"],
   ["Apparel", "Garments", "Clothing Co", "Fashion House", "Knitwear"],
   ["t-shirts", "uniforms", "denim", "dresses", "knitwear", "kidswear", "sportswear"],
   ["garment stitching", "private label apparel", "embroidery", "bulk uniform supply"],
   ["cotton fabric and yarn", "garment packaging bags and cartons", "e-commerce website development", "courier logistics", "fabric dyeing services", "retail shelf space and online marketplaces", "digital marketing"],
   ["{n} designs and manufactures {p} for retail and corporate buyers.", "{n} is a garment maker producing {p}."]),
 "Automotive": (["Auto", "Motor", "Drive", "Torque", "Veloce", "Gear", "Ever Charge"],
   ["Components", "Auto Parts", "Mobility", "Engineering", "EV Systems"],
   ["brake parts", "motor components", "EV battery housings", "wiring harness assemblies", "engine castings", "suspension parts"],
   ["component machining", "vehicle testing", "assembly line services"],
   ["steel and aluminium castings", "electronic sensors and control units", "industrial packaging cartons", "logistics and freight transport", "paint and coating chemicals", "cnc machining capacity"],
   ["{n} supplies {p} to two-wheeler and EV makers.", "{n} manufactures {p} for vehicle OEMs."]),
 "Chemicals": (["Chem", "Poly", "Resin", "Colour", "Pure", "Synth", "Nano"],
   ["Chemicals", "Polymers", "Dyes", "Coatings", "Plastics"],
   ["plastic resin", "textile dyes", "adhesives", "industrial coatings", "pigments", "plastic bottles and containers", "solvents"],
   ["chemical testing", "custom formulation", "injection moulding"],
   ["raw chemical intermediates", "drum and container packaging", "bulk freight transport", "polymer additives", "customers in textiles, packaging and pharma"],
   ["{n} produces {p} for industrial customers.", "{n} is a specialty chemicals maker supplying {p}."]),
 "Construction": (["Build", "Infra", "Civil", "Skyline", "Concrete", "Urban Nest", "Foundation"],
   ["Constructions", "Infra Projects", "Builders", "Contractors", "Developers"],
   ["residential buildings", "commercial buildings", "roads and civil works"],
   ["civil construction", "interior fit-out", "project management", "structural engineering"],
   ["cement and steel supply", "modular furniture", "solar installation for buildings", "paint and coatings", "electrical wiring and electronics", "finance and project loans", "construction machinery rental"],
   ["{n} delivers {p} projects.", "{n} is a contractor handling {p}."]),
 "E-commerce": (["Click", "Bazaar", "Kart", "Shop", "Cart", "Mart", "Deal"],
   ["Online", "Marketplace", "Commerce", "Direct", "Hub"],
   ["online marketplace platform", "direct-to-consumer storefront", "subscription boxes"],
   ["seller onboarding", "order fulfilment", "digital storefronts", "cash on delivery"],
   ["courier logistics and parcel delivery", "sustainable packaging cartons and bubble wrap", "digital marketing services", "quality products from manufacturers and artisans", "payment gateway software", "warehouse space"],
   ["{n} runs an online platform for {p}.", "{n} sells through its own e-commerce platform offering {p}."]),
 "Education": (["Skill", "Learn", "Brain", "Edu", "Gurukul", "Scholar", "Bright"],
   ["Academy", "Institute", "Learning", "Tutors", "Campus"],
   ["online courses", "training modules", "certification programs", "e-learning content"],
   ["corporate training", "placement support", "coaching", "upskilling workshops"],
   ["learning management software", "digital marketing and branding", "classroom furniture", "printed study material", "partner companies that hire trainees", "laptops and electronics"],
   ["{n} provides {p} to students and companies.", "{n} is a training provider offering {p}."]),
 "Electronics": (["Volt", "Circuit", "Techno", "Nano", "Spark", "Silicon", "Pulse"],
   ["Electronics", "Systems", "Devices", "Microsystems", "Components"],
   ["circuit boards", "sensors", "LED drivers", "wiring harness", "batteries", "iot devices", "power supplies"],
   ["electronics assembly", "prototyping", "embedded firmware"],
   ["semiconductor chips", "protective packaging and cartons", "freight transport", "plastic enclosures and moulded parts", "customers in automotive, energy and healthcare", "software for device management"],
   ["{n} manufactures {p}.", "{n} designs and builds {p} for industrial customers."]),
 "Finance": (["Trust", "Capital", "Fin", "Ledger", "Prime", "Wealth", "Secure"],
   ["Advisors", "Finance", "Credit Services", "Consultants", "Partners"],
   ["business loans", "working capital finance", "insurance plans"],
   ["accounting", "tax filing", "audit", "loan advisory", "bookkeeping"],
   ["accounting and billing software", "marketing services", "small businesses as clients", "secure IT infrastructure", "office space"],
   ["{n} provides {p} for small and medium businesses.", "{n} offers financial services including {p}."]),
 "Food & Beverage": (["Tasty", "Fresh", "Spice", "Golden", "Annapurna", "Nutri", "Sweet"],
   ["Foods", "Snacks", "Beverages", "Dairy", "Kitchens"],
   ["snacks", "packaged grains", "spices and masalas", "juices", "dairy products", "bakery items", "ready to eat meals", "pickles and condiments"],
   ["private label food production", "bulk catering supply", "contract processing"],
   ["food-grade packaging pouches, bottles and labels", "cold chain delivery logistics", "organic raw materials such as grains, fruits and vegetables", "retail shelf space and distribution partners", "billing and ERP software", "refrigerated transport"],
   ["{n} produces {p}.", "{n} is a food processor making {p}."]),
 "Furniture": (["Wood", "Nest", "Oak", "Heritage", "Teak", "Modern", "Craft"],
   ["Furniture", "Interiors", "Woodworks", "Modular", "Home Decor"],
   ["modular kitchens", "office furniture", "wooden cabinets", "sofas and beds", "hospitality furniture"],
   ["interior design", "furniture installation", "custom carpentry"],
   ["timber and laminates", "adhesives and polish", "packaging materials and cartons", "marketing services", "builders and hotels as customers", "freight transport"],
   ["{n} makes {p}.", "{n} designs and builds {p} for homes and offices."]),
 "Healthcare": (["Care", "Life", "Medi", "Wellness", "Health", "Cure", "Vital"],
   ["Clinics", "Hospitals", "Diagnostics", "Health", "Care Centre"],
   ["diagnostic tests", "health checkup packages", "outpatient consultation", "physiotherapy"],
   ["outpatient care", "diagnostics", "telemedicine", "pharmacy services"],
   ["medicines and pharma supply", "hospital management software", "medical equipment and electronics", "digital marketing", "medical waste logistics", "insurance and finance partners"],
   ["{n} runs healthcare facilities offering {p}.", "{n} is a healthcare provider with {p}."]),
 "Hospitality": (["Spice Route", "Royal", "Lake", "Coastal", "Heritage Stay", "Comfort", "Palm"],
   ["Hotels", "Resorts", "Hospitality", "Caterers", "Restaurants"],
   ["hotel rooms", "restaurant meals", "event hosting", "catering services", "tourism packages"],
   ["event catering", "banquet", "guest services"],
   ["fresh vegetables, grains and dairy products", "hotel and kitchen furniture", "digital marketing and booking software", "food packaging for takeaway", "linen from textile suppliers", "solar power and energy"],
   ["{n} operates {p}.", "{n} is a hospitality business offering {p}."]),
 "IT Services": (["Cloud", "Byte", "Cyber", "Net", "Data", "Code", "Infra"],
   ["IT Services", "Technologies", "Systems", "Solutions", "Infotech"],
   ["cloud servers", "security software", "managed hosting"],
   ["IT support", "cloud migration", "cybersecurity audit", "network setup", "web development"],
   ["marketing services", "accounting software", "client referrals from industries needing IT", "electronics and networking hardware", "interns from engineering colleges"],
   ["{n} provides {p} for businesses.", "{n} is an IT provider offering {p}."]),
 "Logistics": (["Swift", "Cargo", "Fleet", "Move", "Express", "Road", "Link"],
   ["Logistics", "Freight", "Carriers", "Cold Chain", "Couriers"],
   ["refrigerated trucks", "warehousing space", "courier bags"],
   ["cold chain delivery logistics", "freight transport", "last mile delivery", "warehousing", "supply chain consulting"],
   ["fleet management software and GPS tracking", "vehicle fuel and tyres", "packaging materials for repacking", "customers such as manufacturers, farms and e-commerce sellers", "driver training"],
   ["{n} provides {p}.", "{n} is a transport operator offering {p}."]),
 "Manufacturing": (["Vertex", "Prime", "Precision", "Steel", "Metal", "Alpha", "Forge"],
   ["Industries", "Machine Works", "Fabrication", "Engineering", "Tooling"],
   ["machined components", "steel fabrication", "tooling", "castings", "structural steel and cement"],
   ["cnc machining", "welding", "assembly", "bulk material delivery"],
   ["steel and raw metal supply", "industrial packaging", "cloud ERP software", "freight transport", "customers from automotive, electronics and construction", "working capital finance"],
   ["{n} is a fabrication business producing {p}.", "{n} manufactures {p}."]),
 "Marketing": (["Ad", "Brand", "Pixel", "Buzz", "Viral", "Spark", "Reach"],
   ["Marketing", "Digital", "Media", "Creatives", "Branding"],
   ["social media packages", "brand identity kits"],
   ["SEO", "social media marketing", "branding", "content creation", "ad campaigns"],
   ["analytics software", "printing of brochures and banners", "photography equipment", "small businesses needing marketing", "freelance designers"],
   ["{n} helps businesses grow through {p}.", "{n} is a marketing agency offering {p}."]),
 "Packaging": (["Eco", "Pack", "Box", "Wrap", "Carton", "Pouch", "Green"],
   ["Packaging", "Packers", "Containers", "Pack Solutions", "Cartons"],
   ["biodegradable pouches", "corrugated cartons", "food-grade bottles", "custom printed labels", "shipping boxes", "bubble wrap", "glass jars"],
   ["packaging design", "custom printing"],
   ["kraft paper rolls", "printing inks", "adhesives", "plastic resin", "freight transport for deliveries", "customers in food, pharma, e-commerce and retail", "machinery maintenance"],
   ["{n} makes {p}.", "{n} is a packaging maker supplying {p}."]),
 "Pharmaceuticals": (["Medi", "Pharma", "Bio", "Cura", "Vita", "Rx", "Gen"],
   ["Pharma", "Lifesciences", "Laboratories", "Remedies", "Biotech"],
   ["tablets", "capsules", "syrups", "generic medicines", "nutraceuticals"],
   ["contract pharma manufacturing", "quality testing"],
   ["pharma blister packaging and cartons", "chemical raw materials", "cold chain transport", "ERP software", "hospitals, clinics and pharmacies as customers"],
   ["{n} manufactures {p}.", "{n} is a pharmaceutical company making {p}."]),
 "Printing": (["Print", "Ink", "Offset", "Press", "Colour", "Type", "Graphic"],
   ["Printers", "Offset", "Print Hub", "Press", "Graphics"],
   ["printed labels", "brochures", "folding cartons", "stationery", "banners"],
   ["offset printing", "flexo printing", "graphic design"],
   ["printing inks and chemicals", "paper and board", "packaging orders from brands", "printing machinery maintenance", "marketing agencies as clients"],
   ["{n} is a printing press offering {p}.", "{n} prints {p}."]),
 "Real Estate": (["Estate", "Home", "Prime", "Urban", "Landmark", "Green Grid", "Nest"],
   ["Estates", "Developers", "Properties", "Realty", "Layouts"],
   ["residential plots", "apartments", "commercial spaces"],
   ["property consulting", "project marketing", "property management"],
   ["construction contractors", "solar installation", "interior design and furniture", "finance partners and loans", "digital marketing"],
   ["{n} develops {p}.", "{n} is a real estate developer offering {p}."]),
 "Renewable Energy": (["Sun", "Solar", "Eco Volt", "Green Grid", "Bright", "Wind", "Power"],
   ["Renewables", "Solar", "Energy", "Power Systems", "Green Energy"],
   ["solar panels", "inverters", "batteries", "wind turbines"],
   ["solar installation", "energy audit", "maintenance contracts"],
   ["electronics components and inverters", "steel mounting structures", "customers in factories, farms and commercial buildings", "finance for installations", "freight transport"],
   ["{n} installs {p}.", "{n} is a renewable energy company providing {p}."]),
 "Retail": (["Fresh", "Mega", "Daily", "Value", "City", "Family", "Smart"],
   ["Retail", "Supermarket", "Stores", "Mart", "Bazaar"],
   ["grocery retail", "packaged food retail", "apparel retail", "home delivery"],
   ["private label retail", "home delivery", "store franchising"],
   ["organic snacks, dairy and fresh vegetables from producers", "eco-friendly packaging", "delivery logistics", "e-commerce software", "garments and consumer goods from manufacturers"],
   ["{n} is a retailer selling {p}.", "{n} runs stores offering {p}."]),
 "Software": (["Pixel", "Cloud", "Logic", "Soft", "Quantum", "Nimbus", "App"],
   ["Software", "Labs", "Technologies", "Studio", "Systems"],
   ["ERP software", "CRM platform", "mobile apps", "fleet management software", "hospital management software", "billing software"],
   ["web development", "cloud hosting", "software maintenance", "implementation and training"],
   ["digital marketing services", "customers in healthcare, logistics, retail and manufacturing", "cloud hosting infrastructure", "office furniture", "interns from engineering colleges"],
   ["{n} builds {p}.", "{n} is a software company offering {p}."]),
 "Textiles": (["Weave", "Loom", "Silk", "Cotton", "Fabric", "Yarn", "Handloom"],
   ["Textiles", "Mills", "Weavers", "Fabrics", "Spinning"],
   ["cotton fabric", "silk fabric", "linen", "yarn", "denim fabric", "technical textiles"],
   ["fabric dyeing", "bulk fabric supply", "weaving"],
   ["cotton and raw fibre", "textile dyes and chemicals", "freight transport", "export packaging", "garment makers as customers", "printing and embroidery"],
   ["{n} produces {p}.", "{n} is a textile maker supplying {p}."]),
}

REQ = ["", "", "", "minimum 2 years operating", "minimum 3 years operating", "minimum 5 years operating",
       "located in {state}", "minimum 3 years operating, located in {state}", "medium or large business", "small business welcome"]
SIZES = [("micro", 1, 4, 20, 80), ("small", 2, 9, 80, 400), ("medium", 6, 18, 400, 1800), ("large", 12, 35, 1800, 6000)]
SIZE_P = [0.15, 0.40, 0.33, 0.12]


def pick(rng, pool, lo, hi):
    return ", ".join(rng.sample(pool, k=min(len(pool), rng.randint(lo, hi))))


def generate(total):
    rng = random.Random(SEED)
    rows = list(csv.DictReader(open(HERE / "handwritten_businesses.csv", encoding="utf-8-sig")))
    cols = list(rows[0].keys())
    seen = {(r["name"].lower(), r["city"].lower()) for r in rows}
    industries = sorted(I)
    i = 0
    guard = 0
    while len(rows) < total and guard < total * 50:
        guard += 1
        ind = industries[i % len(industries)]
        i += 1
        stems, suffixes, products, services, needs, descs = I[ind]
        name = f"{rng.choice(stems)} {rng.choice(suffixes)}"
        if rng.random() > 0.35:
            city, state = rng.choice(CITIES)
        else:
            hub = rng.choice(STATE_WEIGHT_CITIES)
            city, state = next(c for c in CITIES if c[0] == hub)
        if (name.lower(), city.lower()) in seen:
            name = f"{name} {rng.choice(['India', 'Group', 'Pvt', 'Co', city])}"
            if (name.lower(), city.lower()) in seen:
                continue
        seen.add((name.lower(), city.lower()))
        size, ylo, yhi, rlo, rhi = rng.choices(SIZES, SIZE_P)[0]
        p = pick(rng, products, 2, 4)
        row = {
            "name": name, "industry": ind,
            "description": rng.choice(descs).format(n=name, p=p.split(", ")[0] + " and more"),
            "products_offered": p, "services_offered": pick(rng, services, 1, 2),
            "needs": pick(rng, needs, 2, 3),
            "requirements": rng.choice(REQ).format(state=state),
            "city": city, "state": state, "country": "India", "business_size": size,
            "years_operating": rng.randint(ylo, yhi), "annual_revenue_lakhs": rng.randint(rlo, rhi),
            "website": f"https://{name.lower().replace(' ', '').replace('&', '')}.example.com",
            "contact_email": f"info@{name.lower().replace(' ', '').replace('&', '')}.example.com",
            "contact_phone": f"+91 9{rng.randint(100000000, 999999999)}",
        }
        rows.append(row)
    return cols, rows


if __name__ == "__main__":
    total = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    cols, rows = generate(total)
    with open(HERE / "sample_businesses.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} businesses to sample_businesses.csv")
