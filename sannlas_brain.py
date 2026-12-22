# sannlas_brain.py - ONE BRAIN FOR GOOGLE + SANNLAS AI
# Add product once -> Google knows + AI knows. AUTOMATIC!
import os, json

DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

def get_conn():
    if not DATABASE_URL:
        return None
    try:
        import psycopg
        return psycopg.connect(DATABASE_URL, sslmode='require', connect_timeout=8)
    except:
        try:
            import psycopg2
            return psycopg2.connect(DATABASE_URL, sslmode='require', connect_timeout=8)
        except:
            return None

# ===== STATIC KNOWLEDGE - What SANNLAS is =====
BRAIN_KNOWLEDGE = [
    {"key": "what_is_sannlas", "keywords": ["what is sannlas", "about sannlas", "who are you"],
     "answer": "Sannlas is Uganda's marketplace. Buy and sell products from shops around Uganda. Tell me what you are looking for."},
    {"key": "how_to_sell", "keywords": ["how to sell", "create shop", "open shop", "okutunda", "kuuza"],
     "answer": "Tap SELL, upload a clear photo, add name, price and location, then post. Check the Sell page for the current package."},
    {"key": "how_to_buy", "keywords": ["how to buy", "how do i buy", "okugula", "kununua"],
     "answer": "Search for a product, tap it, add it to cart, then checkout. Payment and delivery options are shown at checkout."},
    {"key": "payment", "keywords": ["payment", "momo", "mobile money"],
     "answer": "MTN Mobile Money, Airtel Money, and Cash on Delivery where the seller offers it."},
    {"key": "coins", "keywords": ["coins", "coin"],
     "answer": "Coins are rewards used for features like boosting products. Check your coin balance in your account."},
]
# ===== LIVE DATA - Reads your REAL database =====
def get_live_products(limit=1000):
    try:
        conn = get_conn()
        if not conn:
            return []
        cur = conn.cursor()
        cur.execute("SELECT data FROM products ORDER BY id DESC LIMIT %s", (limit,))
        out = []
        for r in cur.fetchall():
            d = r[0]
            if isinstance(d, str):
                try:
                    d = json.loads(d)
                except:
                    continue
            if isinstance(d, dict):
                out.append(d)
        cur.close()
        conn.close()
        return out
    except:
        return []

def get_live_shops(limit=500):
    try:
        conn = get_conn()
        if not conn:
            return []
        cur = conn.cursor()
        cur.execute("SELECT data FROM shops ORDER BY id DESC LIMIT %s", (limit,))
        out = []
        for r in cur.fetchall():
            d = r[0]
            if isinstance(d, str):
                try:
                    d = json.loads(d)
                except:
                    continue
            if isinstance(d, dict):
                out.append(d)
        cur.close()
        conn.close()
        return out
    except:
        return []

def get_live_admin_knowledge():
    try:
        conn = get_conn()
        if not conn:
            return []
        cur = conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key='ai_knowledge.json' LIMIT 1")
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return []
        d = row[0]
        if isinstance(d, str):
            try:
                d = json.loads(d)
            except:
                return []
        return d if isinstance(d, list) else []
    except:
        return []

# ===== SYNONYMS =====
SYNONYMS = {
    "shoes": ["shoes", "shoe", "sneakers", "kicks", "boots", "heels", "engatto", "viatu"],
    "phones": ["phones", "phone", "mobile", "smartphone", "iphone", "samsung", "tecno", "infinix", "essimu", "simu"],
    "laptops": ["laptop", "computer", "macbook", "hp", "dell"],
    "bags": ["bags", "bag", "handbag", "backpack", "ensawo", "mifuko"],
    "watches": ["watches", "watch", "saawa", "saa"],
    "furniture": ["furniture", "sofa", "chair", "table", "bed"],
    "hair": ["hair", "wig", "weave", "braids"],
    "groceries": ["groceries", "food", "royco", "rice", "flour", "ebyokulya"],
    "clothes": ["clothes", "dress", "shirt", "gomesi", "kitenge"],
}

def search_brain(query, max_price=None, location=""):
    q = query.lower()
    stop = {'do','you','have','i','want','need','looking','for','please','show','me','any','the','a','an','is','there','price','how','much','in','at','near'}
    words = [w.strip('?.,!') for w in q.split() if w.strip('?.,!') not in stop and len(w) > 2]
    terms = set(words)
    for main, syns in SYNONYMS.items():
        if main in words or any(s in words for s in syns):
            terms.update(syns)
    scored = []
    for p in get_live_products():
        name = str(p.get("name", "")).lower()
        cat = str(p.get("category", "")).lower()
        score = 0
        for t in terms:
            if t in name:
                score += 10
            elif t in cat:
                score += 3
        if not score:
            continue
        try:
            price = int(float(str(p.get("price", 0)).replace(",", "").replace("UGX", "").strip()))
            if max_price and price > max_price:
                continue
        except Exception:
            pass
        if location and location.lower() not in str(p.get("location", "")).lower():
            continue
        scored.append((score, {"name": p.get("name"), "price": p.get("price"), "location": p.get("location", "Kampala"), "image": p.get("image", "")}))
    scored.sort(key=lambda x: x[0], reverse=True)
    return {"answer": None, "products": [p for _, p in scored[:6]]}

# ===== SMART ADMIN - YOUR ADMIN Q&A IS BOSS HERE! =====
# This keeps your old find_from_admin_knowledge logic EXACTLY!
def package_answer(query):
    q = query.lower()
    if not any(w in q for w in ['package','selling free','sell free','is selling','shop price','cost to sell','trial','how much to sell']):
        return None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key='shop_packages.json' LIMIT 1")
        row = cur.fetchone()
        cur.close(); conn.close()
        pkgs = row[0] if row else []
        if isinstance(pkgs, str):
            pkgs = json.loads(pkgs)
    except Exception:
        pkgs = []
    lines = ["You can start with a 14-day free trial, 20 products, if you have not used it before."]
    for p in pkgs:
        if p.get('active', True) and not p.get('custom'):
            lines.append(f"{p.get('name')}: UGX {int(p.get('price',0)):,} for {p.get('days',30)} days, {p.get('product_limit',0)} products.")
    lines.append("See Shop Packages page to choose.")
    return " ".join(lines)
def find_brain_answer(query):
    q = query.lower().strip()
        live = package_answer(q)
    if live:
        return live
    admin_list = get_live_admin_knowledge()
    for item in admin_list:
        if str(item.get('question', '')).lower().strip() == q:
            return item.get('answer')
    best = None
    best_score = 0
    for item in admin_list:
        score = 0
        qq = str(item.get('question', '')).lower()
        for word in qq.split():
            w = word.strip('?.,!')
            if len(w) > 2 and w in q:
                score += 2
        for kw in item.get('keywords', []) or []:
            if str(kw).lower() in q:
                score += 2
        if score > best_score:
            best_score = score
            best = item.get('answer')
    if best_score >= 4:
        return best
    for item in BRAIN_KNOWLEDGE:
        if any(k in q for k in item["keywords"]):
            return item["answer"]
    return None
