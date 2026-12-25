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

# ===== ALL KEYS REGISTRY - PUBLIC / FILTERED / AGGREGATE / PRIVATE =====
KEY_REGISTRY = {
 'ai_knowledge.json':'public','billboard.json':'public','coin_config.json':'public','hero_stories.json':'public','shop_packages.json':'public',
 'live_streams.json':'filtered','offers.json':'filtered','promotions.json':'filtered','sannlas_agents.json':'filtered','shops.json':'filtered','wants.json':'filtered',
 'carts.json':'aggregate','follows.json':'aggregate','live_comments.json':'aggregate','orders.json':'aggregate','orders_v2.json':'aggregate','promo_clicks.json':'aggregate','spins.json':'aggregate','users.json':'aggregate',
 'chat_unlocks.json':'private','chats.json':'private','coin_config':'private','coin_transactions.json':'private','contacts.json':'private','kassag_info.json':'private','kassag_members.json':'private','kassag_payments.json':'private','notifications.json':'private','password_resets.json':'private','products_backup.json':'private','push_subs.json':'private','sannlas_calls.json':'private','sannlas_commissions.json':'private','sannlas_permissions.json':'private','sannlas_profit.json':'private','sellers.json':'private','share_transactions.json':'private','shop_payments.json':'private','social_tokens.json':'private','support_ideas.json':'private','withdraws.json':'private',
}
SAFE_KEYS = {k for k, v in KEY_REGISTRY.items() if v in ('public', 'filtered')}

def get_safe_kv(key):
    if key not in SAFE_KEYS:
        return None
    try:
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key=%s LIMIT 1", (key,))
        row = cur.fetchone(); cur.close(); conn.close()
        if not row:
            return None
        d = row[0]
        return json.loads(d) if isinstance(d, str) else d
    except Exception:
        return None

def get_count(key):
    if KEY_REGISTRY.get(key) != 'aggregate':
        return None
    try:
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT CASE WHEN jsonb_typeof(data)='array' THEN jsonb_array_length(data) WHEN jsonb_typeof(data)='object' THEN (SELECT count(*) FROM jsonb_object_keys(data)) ELSE 0 END FROM kv_store WHERE key=%s", (key,))
        row = cur.fetchone(); cur.close(); conn.close()
        return int(row[0]) if row else 0
    except Exception:
        return None

def clean(v):
    import re
    s = str(v or '').strip()
    s = re.sub(r'\S+@\S+', '', s)
    s = re.sub(r'\b0\d{9}\b', '', s)
    return s[:120]

def active_items(key):
    d = get_safe_kv(key)
    if not isinstance(d, list):
        return []
    return [x for x in d if isinstance(x, dict) and str(x.get('status', 'active')).lower() in ('active', 'approved', 'live', 'open', '')]

def live_answer(query):
    q = query.lower().strip()

    if any(w in q for w in ['password','otp','reset code','nin','token','secret','private','phone number of','email of','address of','profit','withdraw','kassag member','kassag payment','chat of','messages of']):
        return "That's private information, I can't give you that. If it's your account, login and check your account page, or contact Sannlas support."

    if any(w in q for w in ['how to sell','how do i sell','create shop','open shop','okutunda']):
        return "Tap SELL, upload a clear photo, add name, price and location, then post. You can start with a 14-day free trial if you have not used it before. Check Shop Packages for paid plans."

    if any(w in q for w in ['how to buy','how do i buy','okugula']):
        return "Search for a product, tap it, add it to cart, then checkout. Payment and delivery options are shown at checkout."

    if 'want' in q:
        items = active_items('wants.json')[:5]
        names = [clean(x.get('title') or x.get('product') or x.get('name') or x.get('message')) for x in items]
        names = [n for n in names if n]
        base = "Open Wants page to see what buyers are looking for. Sellers can make an offer there."
        return base + ((" Latest: " + ", ".join(names) + ".") if names else " No open wants right now.")

    if 'how many' in q:
        for word, key, label in [('users','users.json','registered users'),('orders','orders_v2.json','orders'),('follow','follows.json','follows'),('cart','carts.json','carts')]:
            if word in q:
                n = get_count(key)
                if n is not None:
                    return f"Sannlas has {n:,} {label}."

    if 'shop' in q and any(w in q for w in ['have','sell','selling','with']):
        import re
        term = re.sub(r'\b(which|shops|shop|have|selling|sell|sells|with|do|does|in|uganda)\b', ' ', q)
        term = ' '.join(term.split()).strip(' ?')
        found = []
        for p in get_live_products():
            if term and (term in str(p.get('name','')).lower() or term in str(p.get('category','')).lower()):
                shop = clean(p.get('shop_name') or p.get('shop') or p.get('business') or p.get('seller_name') or '')
                loc = clean(p.get('location') or '')
                label = f"{shop} ({loc})" if shop and loc else (shop or loc)
                if label and label not in found:
                    found.append(label)
        if found:
            return f"Shops with {term}: " + ", ".join(found[:10]) + ". Search the product to see them."
        return f"I couldn't find shops with {term} right now. Try searching {term} on homepage."

    if any(w in q for w in ['package','selling free','sell free','is selling','shop price','cost to sell','trial','how much to sell']):
        pkgs = get_safe_kv('shop_packages.json') or []
        lines = ["You can start with a 14-day free trial, 20 products, if you have not used it before."]
        for p in pkgs if isinstance(pkgs, list) else []:
            if isinstance(p, dict) and p.get('active', True) and not p.get('custom'):
                lines.append(f"{clean(p.get('name'))}: UGX {int(float(p.get('price',0) or 0)):,} for {p.get('days',30)} days, {p.get('product_limit',0)} products.")
        lines.append("See Shop Packages page to choose.")
        return " ".join(lines)

    if any(w in q for w in ['coin','coins','upload cost','share profit']):
        cfg = get_safe_kv('coin_config.json') or {}
        return f"1 coin is UGX {int(cfg.get('price',599)):,}. Uploading costs {int(cfg.get('upload_cost',0))} coins. Sharing can earn {int(cfg.get('share_profit_coins',0))} coins (UGX {int(cfg.get('share_profit_ugx',0)):,}). See Coins page for packs."

    if any(w in q for w in ['announcement','billboard','news today']):
        b = get_safe_kv('billboard.json') or {}
        if isinstance(b, dict) and b.get('active') and b.get('text'):
            return clean(b.get('text'))
        return "No active announcement right now. Check homepage for latest offers."

    if any(w in q for w in ['live now','live stream','who is live','watch live']):
        items = active_items('live_streams.json')[:5]
        if not items:
            return "No one is live right now. Check Live page later."
        return "Live now: " + ", ".join(clean(x.get('title') or x.get('name') or x.get('shop_name') or 'Seller live') for x in items) + ". Open Live page to watch."

    if any(w in q for w in ['buyer requests','people want','wants page']):
        items = active_items('wants.json')[:5]
        names = [clean(x.get('title') or x.get('product') or x.get('name') or x.get('message')) for x in items]
        names = [n for n in names if n]
        return ("Buyers are looking for: " + ", ".join(names) + ". Open Wants page to make an offer.") if names else "No open buyer requests right now. Check Wants page."

    if any(w in q for w in ['promote','promotion','commission','earn by sharing','freelancer']):
        items = active_items('promotions.json')[:5]
        parts = [f"{clean(x.get('product_name'))} earns {x.get('commission_coins',0)} coins" for x in items if x.get('product_name')]
        return ("Active promotions: " + ", ".join(parts) + ".") if parts else "No active promotions right now. Check Promotions page to earn coins by sharing products."

    if any(w in q for w in ['shops on sannlas','list shops','which shops','how many shops']):
        items = get_safe_kv('shops.json')
        items = items if isinstance(items, list) else []
        names = [clean(x.get('name') or x.get('shop_name') or x.get('business')) for x in items if isinstance(x, dict)]
        names = [n for n in names if n][:8]
        return f"There are {len(items)} shops on Sannlas. Examples: {', '.join(names)}. Search Shops page for more." if names else None

    if any(w in q for w in ['agent','sannlas agent']):
        items = active_items('sannlas_agents.json')[:5]
        parts = [clean(x.get('name')) for x in items if x.get('name')]
        return ("Sannlas agents: " + ", ".join(parts) + ".") if parts else "No active Sannlas agents listed right now."

    if any(w in q for w in ['stories','hero story']):
        items = get_safe_kv('hero_stories.json')
        return "Check homepage stories for latest Sannlas highlights." if items else "No stories posted right now."

    return None

def find_brain_answer(query):
    q = query.lower().strip()
    live = live_answer(q)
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
        if item["key"] == "what_is_sannlas" and q.strip(' ?') not in ("what is sannlas", "about sannlas", "who are you"):
            continue
        if any(k in q for k in item["keywords"]):
            return item["answer"]
    return None

# ===== BRAIN CONTEXT - FACTS ONLY, AI WRITES ANSWER =====
_LLMS_CACHE = {"text": None}
def llms_facts(query):
    try:
        if _LLMS_CACHE["text"] is None:
            with open("llms.txt", encoding="utf-8") as f:
                _LLMS_CACHE["text"] = f.read()
        sections = _LLMS_CACHE["text"].split("\n## ")
        stop = {'what','are','how','the','can','you','tell','about','show','give','please','does','is','do','i','sannlas'}
        words = [w.strip('?.,!') for w in query.lower().split() if len(w.strip('?.,!')) > 1 and w.strip('?.,!') not in stop]
        scored = []
        for s in sections:
            sl = s.lower()
            score = sum(min(sl.count(w), 5) + (5 if w in sl.split('\n')[0] else 0) for w in words)
            if score >= 1:
                scored.append((score, s.strip()[:1200]))
        return [{"source":"llms.txt","section":s} for _, s in sorted(scored, key=lambda x: x[0], reverse=True)[:2]]
    except Exception:
        return []
def reels_fact():
    try:
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT count(*) FROM sannlas_reels WHERE status='published' AND is_hidden=0")
        total = cur.fetchone()[0]
        cur.execute("SELECT caption, shop_name, category, price FROM sannlas_reels WHERE status='published' AND is_hidden=0 ORDER BY id DESC LIMIT 5")
        latest = [{"caption":clean(r[0]),"shop":clean(r[1]),"category":clean(r[2]),"price":r[3]} for r in cur.fetchall()]
        cur.close(); conn.close()
        return {"source":"sannlas_reels table","total_published_reels":int(total),"latest_reels":latest,"page":"https://sannlas.store/reels"}
    except Exception:
        return None
def parse_budget(q):
    import re
    m = re.search(r'(\d[\d,]*)\s*(k|thousand)?', q.replace('ugx',''))
    if not m:
        return None
    n = int(m.group(1).replace(',',''))
    if m.group(2):
        n *= 1000
    return n if n >= 1000 else None
def orders_fact(user_email):
    if not user_email:
        return {"source":"orders","login_required":True,"message":"Login first to see your orders, then ask again."}
    mine = []
    for key in ('orders.json','orders_v2.json'):
        try:
            conn = get_conn(); cur = conn.cursor()
            cur.execute("SELECT data FROM kv_store WHERE key=%s LIMIT 1", (key,))
            row = cur.fetchone(); cur.close(); conn.close()
            d = json.loads(row[0]) if row and isinstance(row[0], str) else (row[0] if row else [])
            for o in d if isinstance(d, list) else []:
                if not isinstance(o, dict):
                    continue
                emails = [str(o.get(k,'')).lower() for k in ('buyer_email','customer_email','email','user_email','seller_email','seller')]
                if user_email.lower() in emails:
                    mine.append({"id":str(o.get('id') or o.get('order_id') or '')[-8:],"product":clean(o.get('product_name') or o.get('product') or o.get('name') or o.get('title') or ((o.get('items') or [{}])[0].get('name') or (o.get('items') or [{}])[0].get('title') if isinstance(o.get('items'),list) and o.get('items') and isinstance(o['items'][0],dict) else '') or o.get('shop_name')),"status":clean(o.get('status') or 'pending'),"total_ugx":o.get('total') or o.get('amount'),"role":"seller" if user_email.lower() in emails[4:] else "buyer"}) 
        except Exception:
            pass
    return {"source":"orders","total_my_orders":len(mine),"latest_orders":mine[-5:]}
def sales_fact():
    from collections import Counter
    prods, cats, shops = Counter(), Counter(), Counter()
    total = 0
    for key in ('orders.json','orders_v2.json'):
        try:
            conn = get_conn(); cur = conn.cursor()
            cur.execute("SELECT data FROM kv_store WHERE key=%s LIMIT 1", (key,))
            row = cur.fetchone(); cur.close(); conn.close()
            d = json.loads(row[0]) if row and isinstance(row[0], str) else (row[0] if row else [])
            for o in d if isinstance(d, list) else []:
                if not isinstance(o, dict) or str(o.get('status','')).lower() in ('cancelled','canceled','deleted','failed'):
                    continue
                items = o.get('items') if isinstance(o.get('items'), list) and o.get('items') else [o]
                for it in items:
                    if not isinstance(it, dict):
                        continue
                    total += 1
                    name = clean(it.get('name') or it.get('title') or it.get('product_name') or o.get('product_name') or o.get('product'))
                    cat = clean(it.get('category') or o.get('category'))
                    shop = clean(it.get('shop_name') or o.get('shop_name') or o.get('shop'))
                    if name: prods[name] += 1
                    if cat: cats[cat] += 1
                    if shop: shops[shop] += 1
        except Exception:
            pass
    return {"source":"orders aggregate only, no buyer details","total_order_items_counted":total,
            "most_ordered_products":prods.most_common(5),"most_ordered_categories":cats.most_common(5),
            "most_ordered_shops":shops.most_common(5),
            "note":"Ranking by order count in Sannlas orders data. If total is 0 or small, say data is still small, do not invent."}
def opportunity_fact():
    from collections import Counter
    supply = Counter(clean(p.get('category')) for p in get_live_products() if clean(p.get('category')))
    wants = [x for x in (get_safe_kv('wants.json') or []) if isinstance(x,dict) and str(x.get('status','')).lower() not in ('closed','completed','deleted')]
    want_titles = [clean(x.get('title') or x.get('product') or x.get('name') or x.get('message')) for x in wants[:10]]
    return {"source":"opportunity analysis","sales":sales_fact(),
            "products_listed_by_category":supply.most_common(8),
            "open_buyer_wants_count":len(wants),"latest_buyer_wants":[w for w in want_titles if w],
            "instruction":"Recommend what to sell using ONLY these facts: high orders or wants + low supply = opportunity. Give top 3 ideas with reason from numbers, warn if data small, never guarantee profit."}
def price_fact(query):
    q = query.lower()
    term = next((k for k, syns in SYNONYMS.items() if k in q or any(s in q for s in syns)), '')
    rows = []
    for p in get_live_products():
        if term and term not in str(p.get('category','')).lower() and not any(s in str(p.get('name','')).lower() for s in SYNONYMS.get(term,[term])):
            continue
        try:
            price = int(float(str(p.get('price',0)).replace(',','').replace('UGX','').strip()))
        except Exception:
            continue
        if price > 0:
            rows.append({"name":clean(p.get('name')),"price_ugx":price,"location":clean(p.get('location'))})
    rows.sort(key=lambda x: x['price_ugx'])
    if not rows:
        return {"source":"products price analysis","term":term,"result":"No priced products found for this term"}
    prices = [r['price_ugx'] for r in rows]
    return {"source":"products price analysis","term":term or "all products","count":len(rows),
            "cheapest":rows[:3],"most_expensive":rows[-3:][::-1],
            "average_ugx":round(sum(prices)/len(prices)),"median_ugx":prices[len(prices)//2],
            "instruction":"Answer price question using only these numbers. Name cheapest/most expensive with UGX price."}
def brain_context(query, user_email=None):
    q = query.lower().strip()
    if any(w in q for w in ['password','otp','reset code','nin','token','secret','phone number of','email of','address of','profit','withdraw','kassag member','kassag payment','chat of','messages of']):
        return {"private": True, "facts": [], "products": []}

    facts = []
    if any(w in q for w in ['most selling','best selling','top selling','most sold','popular on sannlas','trending on sannlas','top shop','best shop on sannlas']):
        facts.append(sales_fact())

    if any(w in q for w in ['what should i sell','make money on sannlas','business idea','what to sell','sell to make money']):
        facts.append(opportunity_fact())

    if any(w in q for w in ['cheapest','most expensive','average price','price range','how much are','prices of']):
        facts.append(price_fact(q))

    if q.strip(' ?.!') in ('hi','hello','hey','oli otya','habari','wasuze otya'):
        facts.append({"greeting": True})

    if any(w in q for w in ['package','sell','selling','trial','shop price','cost to sell']):
        pkgs = get_safe_kv('shop_packages.json') or []
        facts.append({"source":"shop_packages.json","trial":"14 days free, 20 products, if not used before",
                      "packages":[{"name":clean(p.get('name')),"price_ugx":p.get('price'),"days":p.get('days'),"product_limit":p.get('product_limit')} for p in pkgs if isinstance(p,dict) and p.get('active',True) and not p.get('custom')]})

    if any(w in q for w in ['coin','upload cost','share profit']):
        cfg = get_safe_kv('coin_config.json') or {}
        facts.append({"source":"coin_config.json","price_ugx":cfg.get('price'),"upload_cost_coins":cfg.get('upload_cost'),"share_profit_coins":cfg.get('share_profit_coins'),"share_profit_ugx":cfg.get('share_profit_ugx')})

    if 'want' in q:
        items = [x for x in (get_safe_kv('wants.json') or []) if isinstance(x,dict) and str(x.get('status','')).lower() not in ('closed','completed','deleted')][:8]
        facts.append({"source":"wants.json","total_open_wants":len([x for x in (get_safe_kv('wants.json') or []) if isinstance(x,dict) and str(x.get('status','')).lower() not in ('closed','completed','deleted')]),"page":"Wants page: buyers post what they need, sellers make offers",
                      "latest_wants":[{"title":clean(x.get('title') or x.get('product') or x.get('name') or x.get('message')),"budget":x.get('budget') or x.get('price'),"location":clean(x.get('location'))} for x in items]})

    if any(w in q for w in ['live now','live stream','who is live']):
        facts.append({"source":"live_streams.json","live":[{"title":clean(x.get('title') or x.get('name')),"shop":clean(x.get('shop_name'))} for x in active_items('live_streams.json')[:8]]})

    if any(w in q for w in ['promot','commission','earn by sharing']):
        facts.append({"source":"promotions.json","promotions":[{"product":clean(x.get('product_name')),"commission_coins":x.get('commission_coins')} for x in active_items('promotions.json')[:8]]})

    if any(w in q for w in ['announcement','billboard','news']):
        b = get_safe_kv('billboard.json') or {}
        facts.append({"source":"billboard.json","active":bool(b.get('active')),"text":clean(b.get('text')) if b.get('active') else ""})

    if 'how many' in q:
        for word,key in [('users','users.json'),('orders','orders_v2.json'),('follow','follows.json')]:
            if word in q:
                facts.append({"source":key,"total_count_only":get_count(key)})

    if 'reel' in q:
        rf = reels_fact()
        if rf:
            facts.append(rf)

    if any(w in q for w in ['my order','my orders','where is my order','order status','track my order']):
        facts.append(orders_fact(user_email))

    # Admin knowledge = your taught facts, top matches only
    scored = []
    for item in get_live_admin_knowledge():
        qw = {w.strip('?.,!') for w in q.split()}
        score = sum(2 for w in str(item.get('question','')).lower().split() if len(w.strip('?.,!'))>2 and w.strip('?.,!') in qw)
        score += sum(2 for kw in (item.get('keywords') or []) if len(str(kw))>2 and str(kw).lower() in qw)
        if item.get('source_name') and item.get('verified_at') and score >= 8:
            score += 10
        if score >= 4:
            import datetime
            if item.get('status','approved')!='approved': continue
            if item.get('expires_at') and item['expires_at'] < datetime.date.today().isoformat(): continue
            scored.append((score, {"source_name":item.get('source_name','ai_knowledge.json'),"source_url":item.get('source_url',''),"department":item.get('department',''),"verified_at":item.get('verified_at',''),"question":clean(item.get('question')),"answer":str(item.get('answer',''))[:800]}))
    facts.extend([f for _,f in sorted(scored, key=lambda x: x[0], reverse=True)[:3]])
    facts.extend(llms_facts(q))

    for item in BRAIN_KNOWLEDGE:
        if item["key"] == "what_is_sannlas" and q.strip(' ?') not in ("what is sannlas", "about sannlas", "who are you"):
            continue
        if any(k in q for k in item["keywords"]):
            facts.append({"source":"static_knowledge","topic":item["key"],"fact":item["answer"]})

    budget = parse_budget(q)
    blocked = any(w in q for w in ['how many','package','coin','password','announcement','thank','hello','oli otya','webale','asante','order','cheapest','most expensive','average price','price range','most selling','best selling','top shop','what should i sell','make money','meaning of']) or q.strip(' ?.!') in ('hi','ok','okay','bye')
    products = [] if blocked else search_brain(query, max_price=budget).get("products", [])
    if budget and not products and not blocked:
        closest = sorted(search_brain(query).get("products", []), key=lambda p: int(float(str(p.get('price',0)).replace(',','') or 0)))[:3]
        facts.append({"source":"products","budget_ugx":budget,"result":"No matching product under budget","closest_above_budget":closest})
        products = closest
    elif products:
        facts.append({"source":"products","budget_ugx":budget,"matching_products":products})

    return {"private": False, "facts": facts, "products": products}
