# sannlas_ai.py - 5 LANGUAGES UGANDA + SMART C + ONE BRAIN
from flask import Blueprint, request, jsonify, session
import os, json, re
from sannlas_brain import search_brain, find_brain_answer, get_live_products, brain_context
import requests 

ai_bp = Blueprint('sannlas_ai', __name__)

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

def load_admin_knowledge():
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

TRANSLATIONS = {
    "shoes": {"en": "shoes", "lg": "engatto", "sw": "viatu", "nyn": "engatto", "lus": "engatto"},
    "watches": {"en": "watches", "lg": "saawa", "sw": "saa", "nyn": "saawa", "lus": "saawa"},
    "bags": {"en": "bags", "lg": "ensawo", "sw": "mifuko", "nyn": "ensawo", "lus": "ensawo"},
    "phones": {"en": "phones", "lg": "essimu", "sw": "simu", "nyn": "essimu", "lus": "essimu"},
    "groceries": {"en": "groceries", "lg": "ebyokulya", "sw": "vyakula", "nyn": "ebyokulya", "lus": "ebyokulya"},
}

SMART_SYNONYMS = {
    "shoes": ["shoes", "shoe", "foot wear", "footwear", "sneakers", "sneaker", "kicks", "boots", "heels", "chunky", "trainers", "loafers", "engatto", "viatu"],
    "watches": ["watches", "watch", "timepiece", "clock", "wristwatch", "saawa", "saa"],
    "bags": ["bags", "bag", "handbag", "backpack", "purse", "luggage", "tote", "ensawo", "mifuko"],
    "phones": ["phones", "phone", "mobile", "smartphone", "cellphone", "cell phone", "iphone", "samsung", "tecno", "infinix", "essimu", "simu"],
    "clothes": ["clothes", "dress", "shirt", "cloth", "fashion", "apparel", "wear"],
    "groceries": ["groceries", "grocery", "food", "royco", "flour", "rice", "maize", "tiv", "cooking", "seasoning", "ebyokulya", "vyakula"],
    "price": ["price", "cost", "how much", "rate", "amount", "fee", "charge", "sente meka", "sente zingahi", "bei gani"],
    "buy": ["buy", "purchase", "order", "get", "want", "need", "shop", "acquire", "okugula", "kununua", "nsaba", "njagala"],
    "sell": ["sell", "selling", "sale", "vendor", "shop", "post", "list", "okutunda", "kuuza"],
    "delivery": ["delivery", "deliver", "ship", "shipping", "transport", "bring", "send", "okutwala"],
    "location": ["location", "where", "place", "area", "kampala", "kawempe", "wakiso"],
    "hello": ["hello", "hi", "hey", "hola", "kale", "ssebo", "oli otya", "howdy", "habari", "orire ota", "wasuze otya"],
}

def detect_language(text):
    tl = text.lower()
    if any(w in tl for w in ["oli otya", "engatto", "ensawo", "sente meka", "ssebo", "kale", "nsaba", "njagala", "wasuze"]):
        return "lg"
    if any(w in tl for w in ["habari", "viatu", "bei gani", "simu", "mifuko", "karibu", "bei"]):
        return "sw"
    if any(w in tl for w in ["orire ota", "sente zingahi"]):
        return "nyn"
    if "lusoga" in tl:
        return "lus"
    return "en"

MULTI_REPLIES = {
    "greeting": {
        "en": "Hi Boss! Welcome to Sannlas! What do you want to buy today? Try: shoes, phones, watches, bags, Royco...",
        "lg": "Wasuze otya Boss! Karibu ku Sannlas! Oyagala kugula ki leero? Gezaako: engatto, essimu, saawa, Royco...",
        "sw": "Habari Boss! Karibu Sannlas! Unataka kununua nini leo? Jaribu: viatu, simu, saa, Royco...",
        "nyn": "Oririre ota Boss! Karibu Sannlas! Noki orikwenda kushara hati? Gezaako: engatto, essimu, saawa...",
        "lus": "Oli otya Boss! Karibu ku Sannlas! Oyenda kugula ki? Gezaako: engatto, essimu, saawa..."
    },
    "found": {
        "en": "Found {count} {product} for you!",
        "lg": "Nzudde {count} {product} gyo!",
        "sw": "Nimepata {count} {product} kwako!",
        "nyn": "Nayine {count} {product} ahabwawe!",
        "lus": "Nzudde {count} {product} gyo!"
    }
}

def expand_with_synonyms(text):
    text = text.lower()
    expanded = text
    found_keywords = []
    for main_word, syn_list in SMART_SYNONYMS.items():
        for syn in syn_list:
            if syn in text:
                if main_word not in found_keywords:
                    found_keywords.append(main_word)
                expanded += " " + main_word
                break
    return expanded.lower(), found_keywords

def find_from_admin_knowledge(msg):
    # KEPT for backup - Brain also uses same logic now
    return find_brain_answer(msg)

def load_products(search="", max_price=None, location="", limit=6):
    try:
        search_expanded, found_syns = expand_with_synonyms(search.lower())
        actual_search = search
        for main_word in found_syns:
            if main_word in ["shoes", "watches", "bags", "phones", "groceries", "clothes"]:
                actual_search = main_word
                break
        conn = get_conn()
        if not conn:
            return []
        cur = conn.cursor()
        if actual_search:
            synonyms_to_search = SMART_SYNONYMS.get(actual_search.lower(), [actual_search.lower()])
            like_conditions = " OR ".join(["LOWER(data::text) LIKE %s" for _ in synonyms_to_search])
            params = [f"%{syn}%" for syn in synonyms_to_search] + [limit * 3]
            cur.execute(f"SELECT data FROM products WHERE {like_conditions} ORDER BY id DESC LIMIT %s", params)
        else:
            cur.execute("SELECT data FROM products ORDER BY id DESC LIMIT %s", (limit * 3,))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        result = []
        for r in rows:
            d = r[0]
            if isinstance(d, str):
                try:
                    d = json.loads(d)
                except:
                    continue
            if not isinstance(d, dict):
                continue
            try:
                price = int(float(str(d.get('price', 0)).replace(',', '').replace('UGX', '').strip()))
                if max_price and price > max_price:
                    continue
            except:
                pass
            if location and location.lower() not in str(d.get('location', '')).lower():
                continue
            result.append({"name": d.get("name"), "price": d.get("price"), "location": d.get("location", "Kampala"), "image": d.get("image", "")})
            if len(result) >= limit:
                break
        return result
    except Exception as e:
        print(f"load_products error {e}")
        return []

def parse_price(text):
    m = re.search(r'(under|below|budget|max)\s*(\d+)\s*k', text.lower())
    if m:
        return int(m.group(2)) * 1000
    m2 = re.search(r'(\d+)\s*k', text.lower())
    if m2 and any(w in text.lower() for w in ['under', 'below', 'less', 'cheap', 'sente', 'bei']):
        return int(m2.group(1)) * 1000
    m3 = re.search(r'(?:budget|under|below|max|ugx)\D{0,10}([\d,]{5,})', text.lower())
    if m3:
        return int(m3.group(1).replace(',', ''))
    return None

def ask_gemini(msg, ctx, lang, web=False, history=None):
    key = os.environ.get('GEMINI_API_KEY','')
    if not key:
        return None
    prompt = f"""You are Sannlas AI, Uganda marketplace assistant. Reply in same language as user ({lang}: en/lg/sw/nyn/lus), short and helpful.
For Sannlas, products, prices, steps use ONLY facts below, never invent. If facts do not answer and question is general or outside Sannlas, answer from your general knowledge. If current or unsure, say so.If web search results are available, use them only for outside-Uganda-market, trending, news or competitor questions, name the source, and Sannlas FACTS always win over web.
Only refuse private if FACTS private is exactly true. Greetings are never private.
You cover 30 departments: general, business, economics, ecommerce, marketing, technology, AI, science, health, agriculture, engineering, law, education, careers, transport, real estate, environment, media, retail, trade, tourism, government, security, sports, fashion, personal finance, culture, current affairs, creativity, future forecasting, plus Uganda intelligence. Answer in that department style, practical for Uganda first. For health, law, finance give general information only and advise professional/official source. Never claim Sannlas verified it unless in FACTS.
If FACTS facts contain source_name and verified_at, use that approved fact FIRST before general knowledge, answer from its question and answer fields, and end reply exactly: Source: source_name, verified verified_at. Use actual values. If approved fact is only a headline, say that clearly and do not invent details beyond it.
Plain text only, no markdown ** or #. If products in facts, write only short intro like Here are shoes in Kampala, product cards below show names and prices, do not list them in text.
If facts contain budget result No matching product under budget, say clearly: No matching product under UGX budget, closest options are above budget, cards below show closest. Never say you don't have information when facts contain products or budget result.
If facts products is empty, never say cards below or here are options. In your own warm words say no matching products are listed on Sannlas yet, suggest posting on Wants page or trying shoes, watches, bags or clothes. Never copy this instruction.
If facts contain location_no_match=true, in your own warm words say no matching product in requested_location yet, closest alternatives are in cards below, and ask if delivery is okay. Never copy this instruction. Never dead-end. Always format money with commas, example UGX 52,000.
If facts contain memory_recommendation, start reply with: Based on what I remember Boss, you like interest under UGX budget in location, so here are options. Use actual values from facts.
If facts contain greeting=true, greet warmly and ask what they want to buy.
{"WEB MODE OVERRIDE: Ignore unsure rule. You MUST use Google Search now and give the actual result with source name. Never say unsure, never say check a bank. If search gives a rate, state it." if web else ""}
HISTORY (previous messages, use for follow-ups like cheapest one, what about Kawempe): {json.dumps((history or [])[-6:], ensure_ascii=False)[:2000]}
FACTS: {json.dumps(ctx, ensure_ascii=False)[:6000]}
USER: {msg}"""
    try:
        r = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
            headers={"x-goog-api-key": key, "Content-Type": "application/json"},
            json={"contents":[{"parts":[{"text":prompt}]}], **({"tools":[{"google_search":{}}]} if web else {})},
            timeout=20)
        print("Gemini status", r.status_code)
        if r.status_code != 200:
            print(r.text[:300])
            return ask_gemini(msg, ctx, lang, web=False) if web else None
        return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print("Gemini error", e); return None

def web_facts(ml):
    try:
        if any(w in ml for w in ['dollar','dolar','exchange']):
            d = requests.get('https://open.er-api.com/v6/latest/USD', timeout=8).json()
            return {'source':'ExchangeRate-API','usd_ugx':round(d['rates']['UGX']),'date':d.get('time_last_update_utc')}
        if 'weather' in ml:
            d = requests.get('https://wttr.in/Kampala?format=j1', timeout=8, headers={'User-Agent':'curl/8'}).json()
            c = d['current_condition'][0]
            return {'source':'wttr.in Kampala','temp_c':c['temp_C'],'condition':c['weatherDesc'][0]['value']}
        import xml.etree.ElementTree as ET, urllib.parse
        q = urllib.parse.quote('Uganda ' + ml if any(w in ml for w in ['news','trending','latest','president']) else ml)
        x = requests.get(f'https://news.google.com/rss/search?q={q}&hl=en-UG&gl=UG&ceid=UG:en', timeout=8).text
        items = ET.fromstring(x).findall('.//item')[:5]
        return {'source':'Google News','headlines':[i.findtext('title') for i in items]}
    except Exception as e:
        print('web_facts error', e)
    return None

def load_memory(email):
    if not email: return {}
    try:
        conn=get_conn(); cur=conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key=%s LIMIT 1", (f'ai_memory_{email}',))
        row=cur.fetchone(); cur.close(); conn.close()
        if not row: return {}
        d=row[0]
        return json.loads(d) if isinstance(d,str) else d if isinstance(d,dict) else {}
    except: return {}

def save_memory(email, mem):
    if not email: return
    try:
        conn=get_conn(); cur=conn.cursor()
        cur.execute("INSERT INTO kv_store(key,data) VALUES(%s,%s) ON CONFLICT(key) DO UPDATE SET data=EXCLUDED.data", (f'ai_memory_{email}', json.dumps(mem)))
        conn.commit(); cur.close(); conn.close()
    except Exception as e: print('memory error', e)

def handle_remaining(msg, ml, email, mem, lang, history):
    # Phase 5: explicit memory
    m = re.search(r'my name is ([a-z ]+)', ml)
    if m:
        mem['name'] = m.group(1).strip().title(); save_memory(email, mem)
        return f"Saved Boss, I will remember your name is {mem['name']}."
    m = re.search(r'i live in ([a-z ]+)', ml)
    if m:
        mem['location'] = m.group(1).strip().title(); save_memory(email, mem)
        return f"Saved Boss, your location is {mem['location']}."
    if 'what do you know about me' in ml:
        return f"I remember Boss: name {mem.get('name','not set')}, interest {mem.get('interest','not set')}, budget UGX {mem.get('budget',0):,}, location {mem.get('location','not set')}, visits {mem.get('visits',0)}. Say forget me to delete it."
    # Phase 6: Opportunity Engine
    if any(w in ml for w in ['what should i sell','business idea','opportunity','make money','grow my shop','seller advice']):
        from sannlas_brain import opportunity_fact
        ctx = {'private': False, 'facts': [opportunity_fact()], 'products': []}
        return ask_gemini(msg, ctx, lang, history=history) or "Data is still small Boss, check Wants page for buyer demand."
    # Phase 9: Digital Twin of my shop
    if any(w in ml for w in ['my shop twin','digital twin','analyse my shop','analyze my shop','how is my shop']):
        if not email:
            return "Login first Boss, then I can build your shop twin."
        from sannlas_brain import get_live_products
        mine = [p for p in get_live_products() if email.lower() in str(p).lower()]
        if not mine:
            return "I found no products linked to your email yet Boss. Post a product first, then ask again."
        prices = []
        for p in mine:
            try: prices.append(int(float(str(p.get('price',0)).replace(',',''))))
            except: pass
        no_img = sum(1 for p in mine if not p.get('image'))
        cats = {}
        for p in mine: cats[str(p.get('category','uncategorised'))] = cats.get(str(p.get('category','uncategorised')),0)+1
        avg = round(sum(prices)/len(prices)) if prices else 0
        return (f"Your shop twin Boss: {len(mine)} products, categories {cats}, average price UGX {avg:,}, "
                f"{no_img} without image. Fix missing images first, then ask: what should i sell, for growth ideas.")
    # Phase 10: Safe Actions, draft only, never auto-publish
    if ml.startswith('draft product'):
        if not email:
            return "Login first Boss, drafts are saved to your account."
        draft = {'text': msg, 'status': 'draft', 'email': email}
        mem['ai_draft'] = draft; save_memory(email, mem)
        return f"Draft saved Boss, NOT published: {msg}. Say approve draft when ready, or delete draft."
    if ml.strip() in ('approve draft','publish draft'):
        d = mem.get('ai_draft')
        if not d:
            return "No draft saved Boss. Say: draft product shoes 50000 Kawempe"
        d['status'] = 'approved'; mem['ai_draft'] = d; save_memory(email, mem)
        return f"Approved Boss: {d['text']}. Now tap SELL and post it with a photo, I never publish without your photo and final tap."
    if ml.strip() == 'delete draft':
        mem.pop('ai_draft', None); save_memory(email, mem)
        return "Draft deleted Boss."
    if ml.strip() in ('my draft','show draft'):
        d = mem.get('ai_draft')
        return f"Your draft ({d['status']}): {d['text']}" if d else "No draft saved Boss."
    return None
def _kv(key, default):
    try:
        conn=get_conn(); cur=conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key=%s LIMIT 1",(key,))
        row=cur.fetchone(); cur.close(); conn.close()
        if not row: return default
        d=row[0]; return json.loads(d) if isinstance(d,str) else d
    except: return default
def _kv_set(key, value):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("INSERT INTO kv_store(key,data) VALUES(%s,%s) ON CONFLICT(key) DO UPDATE SET data=EXCLUDED.data",(key,json.dumps(value)))
    conn.commit(); cur.close(); conn.close()
def _is_admin():
    admin = (os.environ.get('ADMIN_EMAIL') or '').strip().lower()
    candidates = [session.get('email'), session.get('user_email'), session.get('user'), session.get('username')]
    return bool(admin) and any(str(c).strip().lower() == admin for c in candidates if c)
@ai_bp.route('/api/ai/admin/candidates')
def admin_candidates():
    if not _is_admin(): return jsonify({'error':'admin only'}),403
    return jsonify({'candidates':[c for c in _kv('ai_candidates.json',[]) if c.get('status')=='pending'],'log':_kv('ai_fetch_log.json',{})})
@ai_bp.route('/api/ai/admin/candidate/<cid>/<action>', methods=['POST'])
def admin_candidate_action(cid, action):
    if not _is_admin(): return jsonify({'error':'admin only'}),403
    import datetime
    cands=_kv('ai_candidates.json',[]); know=_kv('ai_knowledge.json',[])
    for c in cands:
        if c.get('id')==cid and c.get('status')=='pending':
            c['status']='approved' if action=='approve' else 'rejected'
            if action=='approve':
                today=datetime.date.today()
                know.append({'question':c['title'],'answer':c['summary_draft'],'keywords':c['title'].lower().split()[:8],'department':c['department'],'source_name':c['source_name'],'source_url':c['source_url'],'verified_at':today.isoformat(),'expires_at':(today+datetime.timedelta(days=30)).isoformat(),'status':'approved'})
    _kv_set('ai_candidates.json',cands); _kv_set('ai_knowledge.json',know)
    return jsonify({'ok':True,'knowledge_count':len(know)})
@ai_bp.route('/api/ai/admin/candidate/<cid>/edit', methods=['POST'])
def admin_candidate_edit(cid):
    if not _is_admin(): return jsonify({'error':'admin only'}),403
    d=request.get_json(silent=True) or {}; cands=_kv('ai_candidates.json',[])
    for c in cands:
        if c.get('id')==cid and c.get('status')=='pending':
            if d.get('title'): c['title']=str(d['title'])[:200]
            if d.get('summary_draft'): c['summary_draft']=str(d['summary_draft'])[:800]
            if d.get('department'): c['department']=str(d['department'])[:50]
    _kv_set('ai_candidates.json',cands); return jsonify({'ok':True})
@ai_bp.route('/api/ai/feedback', methods=['POST'])
def ai_feedback():
    import time
    d=request.get_json(silent=True) or {}; msg=str(d.get('message',''))[:300]
    if not msg: return jsonify({'ok':False}),400
    cands=_kv('ai_candidates.json',[])
    cands.append({'id':f"fb{int(time.time())}",'title':msg,'summary_draft':str(d.get('reply',''))[:800],'department':'feedback','source_name':'User feedback','source_url':'','status':'pending'})
    _kv_set('ai_candidates.json',cands); return jsonify({'ok':True})
@ai_bp.route('/api/ai/chat', methods=['POST', 'OPTIONS', 'GET'])
def ai_chat():
    if request.method == 'GET':
        k = load_admin_knowledge()
        return jsonify({'status': f'AI LIVE - 5 LANGUAGES + ONE BRAIN - {len(k)} Q&A', 'languages': ['en', 'lg', 'sw', 'nyn', 'lus'], 'knowledge_count': len(k)})
    if request.method == 'OPTIONS':
        return jsonify({'ok': True}), 200
    try:
        data = request.get_json(silent=True) or {}
        msg = (data.get('message') or '').strip()
        ml = msg.lower()
        lang = detect_language(msg)
        if not msg:
            reply = MULTI_REPLIES["greeting"][lang]
            return jsonify({'reply': reply, 'products': [], 'detected_lang': lang})
        # ===== ONE BRAIN - CHECK ADMIN + STATIC FIRST =====
        max_price = parse_price(ml)
        location = "Kawempe" if 'kawempe' in ml else "Kampala" if 'kampala' in ml else ""
        history = data.get('history') or []
        prev_users = [h.get('content','') for h in history if isinstance(h,dict) and h.get('role')=='user' and h.get('content','').strip().lower() != ml]
        follow = any(w in ml.split() for w in ['cheapest','that','those','them','it','cheaper','same']) or 'what about' in ml or len(ml.split()) <= 3
        effective = (prev_users[-1] + ' ' + msg) if (prev_users and follow) else msg
        _mem = load_memory(session.get('email'))
        if 'recommend' in ml and _mem.get('interest'):
            effective = f"{_mem['interest']} under {_mem.get('budget', 80000)//1000}k in {_mem.get('location', 'Kampala')}"
        ctx = brain_context(effective, user_email=session.get('email'))
        if 'recommend' in ml and _mem.get('interest'):
            ctx['memory_recommendation'] = _mem
        email = session.get('email')
        mem = load_memory(email)
        _r = handle_remaining(msg, ml, email, mem, lang, history)
        if _r:
            return jsonify({'reply': _r, 'products': [], 'detected_lang': lang})
        if 'forget me' in ml or 'delete my memory' in ml:
            save_memory(email, {})
            return jsonify({'reply':'Done Boss, I have forgotten your saved memory.','products':[],'detected_lang':lang})
        if 'remember about me' in ml:
            if not mem.get('interest') and not mem.get('budget') and not mem.get('location'):
                return jsonify({'reply':'I have no saved memory about you yet Boss. Tell me what you like, your location and budget.','products':[],'detected_lang':lang})
            return jsonify({'reply':f"I remember Boss: interest {mem.get('interest','not set')}, budget UGX {mem.get('budget',0):,}, location {mem.get('location','not set')}, visits {mem.get('visits',0)}. Say forget me to delete it.",'products':[],'detected_lang':lang})
        if ml in ['hi','hello','hey','oli otya','wasuze otya','habari'] and mem.get('interest'):
            return jsonify({'reply':f"Welcome back Boss! Last time you were looking at {mem['interest']} under UGX {mem.get('budget',0):,} in {mem.get('location','Kampala')}. Say recommend and I will bring fresh options, or tell me something new.",'products':[],'detected_lang':lang})
        ctx['user_memory'] = mem
        mem.update({'lang':lang,'last_msg':msg,'visits':mem.get('visits',0)+1})
        if location: mem['location']=location
        if max_price: mem['budget']=max_price
        for p in ['shoes','phones','watches','bags','groceries','clothes']:
            if p in ml or p[:-1] in ml: mem['interest']=p
        save_memory(email, mem)
        if location and not ctx.get('products'):
            alt = brain_context(prev_users[-1] if prev_users else effective.replace(location, ''), user_email=session.get('email'))
            if alt.get('products'):
                ctx['requested_location'] = location
                ctx['location_no_match'] = True
                ctx['products'] = alt['products']
        if not ctx.get('products') and (max_price or 'recommend' in ml):
            _interest = mem.get('interest','')
            for p in ['shoes','phones','watches','bags','groceries','clothes']:
                if p in ml or p[:-1] in ml: _interest = p
            if _interest:
                ctx['products'] = sorted(search_brain(_interest).get('products', []), key=lambda p: int(float(str(p.get('price',0)).replace(',','') or 0)))[:6]
                ctx['closest_above_budget'] = True
        for _f in ctx.get('facts', []):
            if isinstance(_f, dict) and _f.get('source_name') and _f.get('verified_at') and _f.get('answer'):
                return jsonify({'reply': f"{_f['answer']} Source: {_f['source_name']}, verified {_f['verified_at']}.", 'products': [], 'detected_lang': lang})
        web = any(w in ml for w in ['news','trending','today','latest','current','weather','dollar','exchange','now','who is','president','tax','ura','ministry','hospital','university','job','tender','football','hotel','supplier','wholesale','import','customs'])
        if web:
            ctx['web_results'] = web_facts(ml)
        wr = ctx.get('web_results') or {}
        if wr.get('usd_ugx'):
            ai_reply = f"1 USD is about UGX {wr['usd_ugx']:,}. Source: {wr['source']}."
        elif wr.get('temp_c') is not None:
            ai_reply = f"Kampala is {wr['temp_c']}°C now. Source: {wr['source']}."
        elif 'weather' in ml:
            ai_reply = "I couldn't reach the weather service right now Boss, try again in a minute."
        else:
            ai_reply = ask_gemini(msg, ctx, lang, web=bool(web and not wr), history=history)
            if ai_reply and wr.get('source') and wr['source'] not in ai_reply:
                ai_reply += f" Source: {wr['source']}."
        print("CTX", ctx)
        print("AI_REPLY", ai_reply)
        if ai_reply:
            return jsonify({'reply': ai_reply, 'products': ctx.get('products', []), 'detected_lang': lang})
        ans = find_brain_answer(msg)
        if ans:
            return jsonify({'reply': ans, 'products': [], 'detected_lang': lang})
        result = search_brain(msg, max_price=max_price, location=location)
        if result["products"]:
            return jsonify({'reply': f"Found {len(result['products'])} for you!", 'products': result["products"], 'detected_lang': lang})
        # ===== YOUR OLD PRODUCT SEARCH - STILL HERE AS BACKUP =====
        ml_expanded, found_syns = expand_with_synonyms(ml)
        is_search = len(found_syns) > 0 or any(k in ml for k in ['show', 'find', 'search', 'looking', 'want', 'need', 'buy', 'price', 'sente', 'bei', 'nsaba', 'njagala'])
        product_type = ""
        for p_type in ["shoes", "watches", "bags", "phones", "groceries", "clothes"]:
            if p_type in found_syns:
                product_type = p_type
                break
        if not product_type:
            if any(k in ml for k in ['shoe', 'chunky', 'sneaker', 'footwear', 'kicks', 'boots', 'engatto', 'viatu']):
                product_type = 'shoes'
            elif any(k in ml for k in ['watch', 'timepiece', 'saawa', 'saa']):
                product_type = 'watches'
            elif any(k in ml for k in ['bag', 'handbag', 'backpack', 'ensawo', 'mifuko']):
                product_type = 'bags'
            elif any(k in ml for k in ['phone', 'mobile', 'smartphone', 'iphone', 'samsung', 'tecno', 'essimu', 'simu']):
                product_type = 'phones'
            elif any(k in ml for k in ['royco', 'flour', 'rice', 'tiv', 'food', 'grocery', 'ebyokulya', 'vyakula']):
                product_type = 'groceries'
        if is_search or product_type or 'shop' in ml:
            search_q = product_type if product_type else ml.split()[0] if ml.split() else ""
            products = load_products(search=search_q, max_price=max_price, location=location, limit=6)
            if products:
                prod_name = TRANSLATIONS.get(product_type, {}).get(lang, product_type or 'products') if product_type else 'products'
                base_reply = MULTI_REPLIES["found"][lang].format(count=len(products), product=prod_name)
                base_reply += f" (Understood '{msg}' as {prod_name}!)"
                return jsonify({'reply': base_reply, 'products': products[:6], 'detected_lang': lang})
            else:
                products = load_products(limit=4)
                return jsonify({'reply': MULTI_REPLIES["greeting"][lang], 'products': products[:4], 'detected_lang': lang})
        if any(k in ml_expanded for k in SMART_SYNONYMS['hello']) or any(k in ml for k in ['help', 'what']):
            products = load_products(limit=4)
            return jsonify({'reply': MULTI_REPLIES["greeting"][lang], 'products': products[:4], 'detected_lang': lang})
        search_term = product_type if product_type else (ml.split()[0] if ml.split() else "")
        products = load_products(search=search_term, limit=4)
        return jsonify({'reply': MULTI_REPLIES["greeting"][lang], 'products': products[:6], 'detected_lang': lang})
    except Exception as e:
        print(f"ERROR {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'reply': "Hi Boss! Welcome to Sannlas!", 'products': []}), 200
