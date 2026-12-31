from flask import Flask, request, jsonify, render_template, Response, send_from_directory, session, redirect, make_response
import os, json, uuid, time, hashlib, base64, random, smtplib, threading, re, math, secrets, requests
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.utils import secure_filename
from flask_talisman import Talisman
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS
from functools import wraps
from flask import request
from flask_compress import Compress
from yottasrc_storage import save_image_to_yottasrc
from seo import register_seo
from push import save_sub, send_to_all, send_to_email

# ===== LIVEKIT - LIVE VIDEO =====
try:
    from livekit import api as livekit_api
    print("✅ LiveKit loaded")
except Exception as e:
    livekit_api = None
    print(f"LiveKit not installed: {e}")

app = Flask(__name__)
# ===== STAGING LOCK + NOINDEX =====
@app.before_request
def staging_lock():
    if os.environ.get('APP_ENV') != 'staging':
        return None
    if request.path in ('/health', '/ping', '/manifest.json', '/sw.js', '/icon-192.png', '/icon-512.png', '/favicon.ico'):
        return None
    password = os.environ.get('STAGING_PASSWORD', '')
    auth = request.authorization
    if not password or not auth or not secrets.compare_digest(auth.password or '', password):
        return Response('Staging login required', 401, {'WWW-Authenticate': 'Basic realm="Sannlas Staging"'})
    return None

@app.after_request
def staging_noindex(response):
    if os.environ.get('APP_ENV') == 'staging':
        response.headers['X-Robots-Tag'] = 'noindex, nofollow'
    return response
# ===== END STAGING LOCK =====
register_seo(app)

# ===== ONE BRAIN - GOOGLE USES BRAIN NOW! =====
from seo_auto import seo_auto_bp
app.register_blueprint(seo_auto_bp)

@app.route('/ping')
def ping():
    return "OK", 200

# --- SANNLAS PUSH ROUTES ---
@app.route('/vapid-public-key')
def vapid_key():
    return {"publicKey": os.getenv("VAPID_PUBLIC_KEY")}

@app.route('/save-subscription', methods=['POST'])
def save_subscription():
    data = request.get_json() or {}
    # NEW: {email, subscription} from index.html
    email = data.get('email', '')
    sub = data.get('subscription', data)
    # If email was inside sub, pull it out
    if not email and isinstance(sub, dict) and 'email' in sub:
        email = sub.pop('email')
    save_sub(email.lower().strip() if email else '', sub)
    return {"success": True, "email": email}

@app.route('/health')
def health():
    return "OK", 200

# ===== LIVEKIT TOKEN - FOR LIVE VIDEO =====
@app.route('/livekit-token')
def livekit_token():
    if not livekit_api:
        return {"error": "LiveKit not installed - add livekit-api to requirements.txt"}, 500
    room = request.args.get("room", "sannlas-live")
    name = request.args.get("name", "Guest")
    # Allow any room name - for private 1-to-1 calls too
    token = livekit_api.AccessToken(
        os.getenv("LIVEKIT_API_KEY"),
        os.getenv("LIVEKIT_API_SECRET")
    ).with_identity(name).with_name(name).with_grants(
        livekit_api.VideoGrants(room_join=True, room=room)
    ).to_jwt()
    return {"token": token, "url": os.getenv("LIVEKIT_URL"), "room": room, "name": name}
    
app.secret_key = os.environ.get('SECRET_KEY')
# ===== STEP 2 SPEED BOOST =====
Compress(app)

@app.after_request
def add_speed_headers(response):
    if request.path.startswith('/static/') or request.path.endswith(('.png','.jpg','.jpeg','.webp','.js','.css')):
        response.headers['Cache-Control'] = 'public, max-age=3600'
    elif request.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-cache'
    else:
        response.headers['Cache-Control'] = 'public, max-age=15'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Connection'] = 'keep-alive'
    response.headers['Permissions-Policy'] = 'camera=(self), microphone=(self), display-capture=(self)'
    response.headers['Feature-Policy'] = "camera 'self'; microphone 'self'"
    return response
# ===== TIKTOK LOGIN CONFIG =====
CLIENT_KEY = os.environ.get("TIKTOK_CLIENT_KEY")
CLIENT_SECRET = os.environ.get("TIKTOK_CLIENT_SECRET")
REDIRECT_URI = "https://sannlas.store/auth/tiktok/callback"

from broadcast import broadcast_bp
app.register_blueprint(broadcast_bp)

# ===== SANNLAS REELS - OWN FILE =====
from sannlas_reels import reels_bp
app.register_blueprint(reels_bp)

from sannlas_cart import cart_bp
app.register_blueprint(cart_bp)

from sannlas_orders import orders_bp
app.register_blueprint(orders_bp)

from sannlas_products import products_bp
app.register_blueprint(products_bp)

from shops import shops_bp
app.register_blueprint(shops_bp)

from sannlas_shop_basic import basic_bp
app.register_blueprint(basic_bp)

from sannlas_shop_business import business_bp
app.register_blueprint(business_bp)

from sannlas_shop_premium import premium_bp
app.register_blueprint(premium_bp)

from sannlas_shop_enterprise import enterprise_bp
app.register_blueprint(enterprise_bp)

from sannlas_shop_packages import shop_packages_bp
app.register_blueprint(shop_packages_bp)

from admin import admin_bp
app.register_blueprint(admin_bp)

from sannlas_transport import transport_bp
app.register_blueprint(transport_bp)

from sannlas_manufacturers import manufacturers_bp
app.register_blueprint(manufacturers_bp)

from sannlas_live import live_bp
app.register_blueprint(live_bp)

from sannlas_tv import sannlas_tv_bp
app.register_blueprint(sannlas_tv_bp)

from sannlas_calls import calls_bp
app.register_blueprint(calls_bp)

from sannlas_invite import invite_bp
app.register_blueprint(invite_bp)

from sannlas_wants import sannlas_wants_bp
app.register_blueprint(sannlas_wants_bp)

from sannlas_sell import sannlas_sell_bp
app.register_blueprint(sannlas_sell_bp)

from sannlas_follow import sannlas_follow_bp
app.register_blueprint(sannlas_follow_bp)

from sannlas_likes import sannlas_likes_bp
app.register_blueprint(sannlas_likes_bp)

from sannlas_messages import sannlas_messages_bp
app.register_blueprint(sannlas_messages_bp)

from sannlas_coins import sannlas_coins_bp
app.register_blueprint(sannlas_coins_bp)

from sannlas_delivery import sannlas_delivery_bp
app.register_blueprint(sannlas_delivery_bp)

from sannlas_balance import sannlas_balance_bp
app.register_blueprint(sannlas_balance_bp)

from sannlas_upload import sannlas_upload_bp
app.register_blueprint(sannlas_upload_bp)

# ===== 🔒 SANNLAS SECURITY - PROTECTION =====
from sannlas_security import sannlas_security_bp
app.register_blueprint(sannlas_security_bp)

#from sannlas_agents import sannlas_agents_bp
#app.register_blueprint(sannlas_agents_bp)

from sannlas_ai import ai_bp
app.register_blueprint(ai_bp)

from sannlas_ai_admin import admin_ai_bp
app.register_blueprint(admin_ai_bp)

from sannlas_ai_crawler import crawler_bp
app.register_blueprint(crawler_bp)

from shop import shop_bp
app.register_blueprint(shop_bp)

from sannlas_reels_centre import centre_bp
app.register_blueprint(centre_bp)

# === AUTO-ADD PRODUCTS DAILY - B) - ADDED BY BOSS ===
import threading
import time

def daily_product_sync():
    while True:
        try:
            time.sleep(86400)  # 24 hours = 86400 secs
            print("⏰ Daily sync: Adding new products Q&A...")
            from sannlas_ai_crawler import load_knowledge, save_knowledge, get_conn
            import json
            all_qa = load_knowledge()
            existing = set([k.get('question','').lower() for k in all_qa])
            conn = get_conn()
            if conn:
                cur = conn.cursor()
                cur.execute("SELECT data FROM products ORDER BY id DESC LIMIT 50")
                rows = cur.fetchall()
                cur.close()
                conn.close()
                added = 0
                for r in rows:
                    d = r[0]
                    if isinstance(d, str):
                        try: d = json.loads(d)
                        except: continue
                    if not isinstance(d, dict): continue
                    name = d.get('name','').strip()
                    if not name: continue
                    q = f"Do you have {name}?"
                    if q.lower() not in existing:
                        all_qa.append({
                            'id': len(all_qa)+1,
                            'question': q,
                            'answer': f"Yes! {name} - UGX {d.get('price','')} - {d.get('location','Kampala')}! 🛍️",
                            'category': 'products',
                            'keywords': name.lower().split()[:5],
                            'source': 'daily auto'
                        })
                        added += 1
                if added > 0:
                    save_knowledge(all_qa)
                    print(f"✅ Daily sync added {added} new products Q&A!")
        except Exception as e:
            print(f"Daily sync error {e}")
            time.sleep(3600)

# Start daily thread (only once)
print("Daily product Q&A sync disabled - live search used")
# === END AUTO-ADD DAILY ===

def get_smart_category(text):
    if not text:
        return "Other / Miscellaneous"
    t = text.lower().strip()

    # Build list of all matches with longest keyword first
    matches = []
    for cat, keywords in CATEGORY_MAP.items():
        for kw in sorted(keywords, key=len, reverse=True):
            if kw in t:
                matches.append((cat, kw, len(kw)))

    if not matches:
        return "Other / Miscellaneous"

    # If multiple matches, use priority
    for priority_cat in CATEGORY_PRIORITY:
        for cat, kw, l in matches:
            if cat == priority_cat:
                return cat

    # Otherwise return longest keyword match
    matches.sort(key=lambda x: x[2], reverse=True)
    return matches[0][0]
def expand_search_query(q):
    # Simple synonym expansion for Uganda
    if not q: return ""
    synonyms = {
        "phone": "phone smartphone mobile",
        "bike": "bike bicycle motorcycle electric bike",
        "tv": "tv television",
        "fridge": "fridge freezer",
    }
    q_lower = q.lower()
    expanded = q_lower
    for key, vals in synonyms.items():
        if key in q_lower:
            expanded += " " + vals
    return expanded
app.config['UPLOAD_FOLDER']='static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('data', exist_ok=True)
os.makedirs('static/billboards', exist_ok=True)

Talisman(app, content_security_policy=None, force_https=False, feature_policy={'camera': "'self'", 'microphone': "'self'", 'geolocation': "'self'"})
limiter = Limiter(get_remote_address, app=app, default_limits=["200 per 15 minutes"], storage_uri="memory://",)
CORS(app, origins=["https://sannlas.store"])
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

PRODUCTS_CACHE = {"data": None, "time": 0}
COIN_CONFIG_CACHE = {"data": None, "time": 0}
CACHE_TTL = 10
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '')

# === FORGOT PASSWORD SYSTEM CONFIG ===
OWNER_EMAIL = os.environ.get('OWNER_EMAIL', '')
EMAIL_FROM = os.environ.get('EMAIL_FROM', '')
EMAIL_APP_PASSWORD = os.environ.get('EMAIL_APP_PASSWORD', '')
OWNER_MOMO = "0795712326"
COIN_PRICE = 599
UPLOAD_COST = 0 # <-- CHANGED TO FREE! Was 3
ORDER_VIEW_COST = 2 # NEW - Seller pays 2 coins to see buyer
TOTAL_COINS = 1000000000
WITHDRAW_MIN_COINS = 50
COIN_PACKS = {"10":{"coins":10,"price":5990,"name":"Starter"},"30":{"coins":30,"price":17970,"name":"Popular"},"60":{"coins":60,"price":35940,"name":"Business"},"150":{"coins":150,"price":89850,"name":"Boss Pro"}}
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

def get_conn():
    if not DATABASE_URL:
        raise Exception("No DATABASE_URL")
    try:
        import psycopg
        return psycopg.connect(DATABASE_URL, sslmode='require', connect_timeout=10)
    except Exception as e:
        try:
            import psycopg2
            return psycopg2.connect(DATABASE_URL, sslmode='require', connect_timeout=10)
        except Exception as e2:
            print("DB connect error:", e, e2)
            raise Exception("DB connection failed")

def ensure_tables():
    if not DATABASE_URL: return
    try:
        conn = get_conn(); cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS products (id SERIAL PRIMARY KEY, data JSONB NOT NULL);")
        cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB NOT NULL);")
        conn.commit(); cur.close(); conn.close()
    except Exception as e: 
        print("ensure_tables:", e)

# ===== ADD HERE - SOCIAL TOKENS FOR ALL USERS - NO SQL TABLE NEEDED =====
# Works with your kv_store system - stores in social_tokens.json
def get_social_tokens(email):
    all_tokens = load_db('social_tokens.json', [])
    return [t for t in all_tokens if t.get('user_email','').lower() == email.lower()]

def save_social_token(user_email, platform, handle, access_token, refresh_token=None, extra_data=None):
    all_tokens = load_db('social_tokens.json', [])
    # Remove old entry for same user+platform
    all_tokens = [t for t in all_tokens if not (t.get('user_email','').lower()==user_email.lower() and t.get('platform')==platform.lower())]
    # Add new
    all_tokens.append({
        "user_email": user_email.lower(),
        "platform": platform.lower(),
        "handle": handle or f"@{user_email.split('@')[0]}",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "extra_data": extra_data or "",
        "connected_at": time.time()
    })
    save_db('social_tokens.json', all_tokens)
    print(f"✅ SAVED {platform} for {user_email} handle={handle}")
    return True

def get_all_tokens_for_user(email):
    return get_social_tokens(email)
# ===== END SOCIAL TOKENS =====
def load_db(file, default):
    try:
        if DATABASE_URL:
            conn = get_conn()
            try:
                from psycopg.rows import dict_row
                cur = conn.cursor(row_factory=dict_row)
                if file == 'products.json':
                    cur.execute("SELECT data FROM products ORDER BY id ASC"); rows = cur.fetchall(); cur.close(); conn.close()
                    result=[]
                    for r in rows:
                        d=r['data']
                        if isinstance(d,str):
                            try: d=json.loads(d)
                            except: pass
                        result.append(d)
                    return result
                else:
                    cur.execute("SELECT data FROM kv_store WHERE key=%s", (file,)); row = cur.fetchone(); cur.close(); conn.close()
                    if not row: return default
                    d=row['data']
                    if isinstance(d,str):
                        try: d=json.loads(d)
                        except: pass
                    return d
            except:
                try:
                    import psycopg2.extras
                    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
                    if file == 'products.json':
                        cur.execute("SELECT data FROM products ORDER BY id ASC"); rows = cur.fetchall(); cur.close(); conn.close()
                        result=[]
                        for r in rows:
                            d=r['data']
                            if isinstance(d,str):
                                try: d=json.loads(d)
                                except: pass
                            result.append(d)
                        return result
                    else:
                        cur.execute("SELECT data FROM kv_store WHERE key=%s", (file,)); row = cur.fetchone(); cur.close(); conn.close()
                        if not row: return default
                        d=row['data']
                        if isinstance(d,str):
                            try: d=json.loads(d)
                            except: pass
                        return d
                except:
                    try: conn.close()
                    except: pass
                    return default
        else:
            path=f'data/{file}'
            if os.path.exists(path):
                try: return json.load(open(path))
                except: return default
            return default
    except: return default

def save_db(file, data):
    global PRODUCTS_CACHE
    if file in ('products.json','users.json','shops.json'):
        PRODUCTS_CACHE["data"] = None
    if DATABASE_URL:
        try:
            ensure_tables(); conn = get_conn(); cur = conn.cursor()
            try:
                from psycopg.types.json import Jsonb
                if file == 'products.json':
                    cur.execute("DELETE FROM products")
                    for item in data: cur.execute("INSERT INTO products (data) VALUES (%s)", [Jsonb(item)])
                else:
                    cur.execute("INSERT INTO kv_store (key, data) VALUES (%s, %s) ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data", (file, Jsonb(data)))
            except ImportError:
                import json as js
                if file == 'products.json':
                    cur.execute("DELETE FROM products")
                    for item in data: cur.execute("INSERT INTO products (data) VALUES (%s)", [js.dumps(item)])
                else:
                    cur.execute("INSERT INTO kv_store (key, data) VALUES (%s, %s) ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data", (file, js.dumps(data)))
            conn.commit(); cur.close(); conn.close(); return
        except Exception as e: print(e)
    json.dump(data, open(f'data/{file}','w'), indent=2)

def hash_pwd(p): return hashlib.sha256(p.encode()).hexdigest()

# ================= KASSAG SEPARATE ADMIN - NEW! =================
KASSAG_ADMIN_PASSWORD = os.environ.get('KASSAG_ADMIN_PASSWORD', '')

def kassag_admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        # Allow BOTH main admin AND kassag admin
        if session.get('is_admin') or session.get('is_kassag_admin'):
            return f(*args, **kwargs)
        if request.path.startswith('/api/kassag/admin'):
            return jsonify({'success': False, 'message': 'KASSAG admin login required'}), 401
        return redirect('/kassag/admin/login')
    return decorated

@app.route('/kassag/admin/login', methods=['GET','POST'])
def kassag_admin_login():
    if request.method == 'GET':
        return '''
        <html><head><meta name="viewport" content="width=device-width, initial-scale=1">
        <style>body{background:#f8fafc;display:flex;justify-content:center;align-items:center;min-height:100vh;font-family:Arial}
        .box{background:white;padding:30px;border-radius:20px;box-shadow:0 4px 20px rgba(0,0,0,0.1);width:350px;text-align:center;border:2px solid #FFCC02}
        input{width:90%;padding:14px;border:1px solid #ddd;border-radius:12px;margin:10px 0}
        button{width:95%;padding:14px;background:#FFCC02;border:2px solid #000;border-radius:12px;font-weight:900;cursor:pointer}
        </style></head><body>
        <div class="box">
        <h2>🏦 KASSAG ADMIN</h2><p style="color:#666;font-size:13px">Private - Treasurer/Secretary Only</p>
        <form method="POST"><input type="password" name="password" placeholder="KASSAG Password" required>
        <button type="submit">Unlock KASSAG 👑</button></form>
        <p style="margin-top:15px;font-size:12px"><a href="/kassag" style="color:#666">← Back to Group</a></p>
        </div></body></html>
        '''
    pwd = request.form.get('password','')
    if pwd == KASSAG_ADMIN_PASSWORD:
        session['is_kassag_admin'] = True
        return redirect('/kassag/admin')
    return '<h3 style="text-align:center;margin-top:100px">❌ Wrong Password! <a href="/kassag/admin/login">Retry</a></h3>'

@app.route('/kassag/admin/logout')
def kassag_admin_logout():
    session.pop('is_kassag_admin', None)
    return redirect('/kassag/admin/login')

def get_coin_config():
    cfg = load_db('coin_config.json', None)
    if not cfg:
        cfg = {"total": TOTAL_COINS, "remaining": TOTAL_COINS, "sold": 0, "price": COIN_PRICE, "upload_cost": UPLOAD_COST}
        save_db('coin_config.json', cfg)
    # Force free upload
    cfg['upload_cost'] = 0
    return cfg

def save_coin_config(cfg): save_db('coin_config.json', cfg)

# === NEW HELPER FOR 2 COINS UNLOCK ===
def get_user_coins_balance(email, phone):
    users = load_db('users.json', [])
    u = next((x for x in users if (email and str(x.get('email','')).lower()==email.lower()) or (phone and str(x.get('phone',''))==phone)), None)
    if not u: return 0, None
    bought = int(u.get('bought',0))
    earned = int(u.get('earned',0))
    spent = int(u.get('spent',0))
    total = bought + earned - spent
    if total<0: total=0
    return total, u

def deduct_coins_balance(email, phone, amount):
    users = load_db('users.json', [])
    for u in users:
        if (email and str(u.get('email','')).lower()==email.lower()) or (phone and str(u.get('phone',''))==phone):
            u['spent'] = int(u.get('spent',0)) + amount
            u['coins'] = int(u.get('bought',0)) + int(u.get('earned',0)) - int(u.get('spent',0))
            if u['coins']<0: u['coins']=0
            save_db('users.json', users)
            return True, u
    return False, None

def get_billboard_config():
    cfg = load_db('billboard.json', None)
    if not cfg:
        cfg = {"active": False, "type": "image", "media_url": "", "text": "Welcome to Sannlas - Shop Smart, Sell Faster", "link": "", "created": time.time(), "expires_at": None}
        save_db('billboard.json', cfg)
        return cfg
    media = cfg.get('media_url','')
    if media.startswith('data:') and len(media) > 300000:
        print("HUGE billboard - auto disabling to prevent 502")
        cfg['active'] = False
        cfg['media_url'] = ""
        save_db('billboard.json', cfg)
    exp = cfg.get('expires_at')
    if exp and cfg.get('active'):
        try:
            exp_dt = datetime.fromisoformat(exp) if isinstance(exp, str) else datetime.fromtimestamp(float(exp))
            if datetime.now() > exp_dt:
                cfg['active'] = False
                save_db('billboard.json', cfg)
        except: pass
    return cfg

def get_hero_stories():
    return load_db('hero_stories.json', [])

def save_hero_stories(stories):
    save_db('hero_stories.json', stories)

os.makedirs('static/uploads/hero', exist_ok=True)

@app.route('/')
def home():
    ref = request.args.get('ref')
    promo = request.args.get('promo','')
    product = request.args.get('product','')

    # ⚡ INSTANT FIX - Don't wait for DB! Send HTML immediately!
    # Products load via JavaScript after page shows
    resp = make_response(render_template('index.html', first_products=[]))
    if ref:
        resp.set_cookie('ref_code', ref, max_age=30*24*60*60, httponly=False, samesite='Lax')

    # Promo click - do in background so it doesn't slow homepage!
    if promo and product:
        def save_click():
            try:
                clicks = load_db('promo_clicks.json',[])
                clicks.append({'product_id':product,'promo':promo,'ref':ref,'time':time.time(),'ip':request.remote_addr})
                save_db('promo_clicks.json', clicks)
            except:
                pass
        threading.Thread(target=save_click, daemon=True).start()
    return resp
    
@app.route('/api/billboard')
def get_billboard(): return jsonify(get_billboard_config())

@app.route('/api/hero-stories')
def api_hero_stories():
    stories = get_hero_stories()
    stories = sorted(stories, key=lambda x: x.get('order', 0))
    return jsonify(stories)
        
    
@app.route('/api/sales/summary')
def sales_summary():
    email = request.args.get('email','').lower().strip()
    phone = request.args.get('phone','').strip()
    orders = load_db('orders.json', [])
    products = load_db('products.json', [])
    promo_spent=0
    for p in products:
        if (email and (p.get('seller_email','').lower()==email)) or (phone and p.get('phone')==phone):
            promo_spent += int(p.get('promo_commission',0)) * int(p.get('sold',0))
    import datetime
    now = datetime.datetime.now()
    today=0; week=0; year=0
    my_orders=[]
    for o in orders:
        if (email and str(o.get('seller_email','')).lower()==email) or (phone and str(o.get('seller_phone',''))==phone) or (email and str(o.get('seller','')).lower()==email):
            my_orders.append(o)
    for o in my_orders:
        amt = o.get('total', o.get('amount',0))
        try:
            t = o.get('time',0)
            d = datetime.datetime.fromtimestamp(float(t)) if isinstance(t,(int,float)) else now
        except:
            d=now
        if d.date()==now.date(): today+=amt
        if (now - d).days <7: week+=amt
        if d.year==now.year: year+=amt
    return jsonify({"today":today,"week":week,"year":year,"orders":len(my_orders),"promo_coins_spent":promo_spent})

@app.route('/api/register', methods=['POST'])
def register():
    data=request.json
    email=data.get('email','').lower().strip()
    phone=data.get('phone','').strip()
    pwd=data.get('password','')
    biz=data.get('business','')
    ref_code = data.get('ref') or request.args.get('ref') or request.cookies.get('ref_code') or ''
    if not email or not phone or not pwd:
        return jsonify({'success':False,'message':'Fill all'}),400
    users=load_db('users.json',[])
    if any(u['email']==email for u in users):
        return jsonify({'success':False,'message':'Email exists - Login'}),400
    import random, string
    my_ref_code = f"SANN-{phone[-4:]}-{''.join(random.choices(string.ascii_uppercase+string.digits, k=4))}"
    user={'id':int(time.time()*1000),'email':email,'phone':phone,'password':hash_pwd(pwd),'business':biz,'created':time.time(),'plan':'none','plan_name':'No Package','subscription_expires':0,'paid':False,'verified':False,'followers':0,'total_likes':0,'total_stars':0,'coins':10,'bought':0,'earned':10,'spent':0,'bought_coins':0,'earned_coins':10,'trial_given':True,'referral_code':my_ref_code,'invited_by':ref_code}
    users.append(user)
    if ref_code:
        for ru in users:
            if ru.get('referral_code')==ref_code:
                ru['earned'] = int(ru.get('earned',0)) + 1
                ru['earned_coins'] = ru['earned']
                ru['coins'] = int(ru.get('bought',0)) + int(ru.get('earned',0)) - int(ru.get('spent',0))
                txs = load_db('coin_transactions.json', [])
                txs.append({'id': int(time.time()*1000), 'email': ru.get('email'), 'phone': ru.get('phone'), 'coins': 1, 'price': 0, 'momo_code': f'INVITE-{uuid.uuid4().hex[:6].upper()}', 'reason': f'Invite bonus - {phone} joined', 'time': time.time(), 'status': 'invite_bonus', 'invited_phone': phone})
                save_db('coin_transactions.json', txs)
                break
    coin_cfg = load_db("coin_config.json", {"total":1000000000, "remaining":1000000000, "sold":0, "rate":599})
    bonus = 10
    coin_cfg["remaining"] = max(0, coin_cfg.get("remaining", 1000000000) - bonus)
    coin_cfg["sold"] = coin_cfg.get("sold",0) + bonus
    save_db("coin_config.json", coin_cfg)
    save_db('users.json',users)
    try:
        from shop import ensure_shop_for_user
        shop = ensure_shop_for_user(user)
    except:
        shop = None
    safe={k:v for k,v in user.items() if k!='password'}
    if shop:
        safe['shop']=shop
    session['email']=email
    session['phone']=phone
    return jsonify({'success':True,'user':safe})
    
@app.route('/api/account/set-password', methods=['POST'])
def set_password_api():
    try:
        data=request.json or {}
        email=data.get('email','').strip().lower()
        phone=data.get('phone','').strip()
        pwd=data.get('password','')
        if len(pwd)<4:
            return jsonify({"success":False,"message":"Password too short! Min 4 chars Boss!"})
        from werkzeug.security import generate_password_hash
        users = load_db('users.json', [])
        found=False
        for u in users:
            if (u.get('email','').lower()==email) or (phone and u.get('phone')==phone):
                u['password_hash']=generate_password_hash(pwd)
                u['password']=hash_pwd(pwd)
                u['has_password']=True
                found=True
                break
        if not found:
            return jsonify({"success":False,"message":"User not found"})
        save_db('users.json', users)
        return jsonify({"success":True,"message":"🔒 Password saved! Your account is now protected Boss!"})
    except Exception as e:
        return jsonify({"success":False,"message":str(e)})
        
@app.route('/api/forgot-password', methods=['POST'])
@limiter.limit("5 per minute")
def forgot_password_api():
    data = request.get_json() or {}
    email = data.get('email','').lower().strip()
    if not email: return jsonify({"success": False, "message": "Enter email"}), 400
    users = load_db('users.json', [])
    user = next((u for u in users if u.get('email','').lower()==email), None)
    if not user:
        return jsonify({"success": False, "message": "Email not found - Check your email Boss!"}), 404
    resets = load_db('password_resets.json', {})
    if email in resets:
        del resets[email]
    otp = str(random.randint(100000, 999999))
    expires_at = time.time() + 10*60
    resets[email] = {"otp": otp, "expires": expires_at, "tries": 0, "created": time.time()}
    save_db('password_resets.json', resets)
    threading.Thread(target=send_reset_email, args=(email, otp, user.get('business','Boss'))).start()
    return jsonify({"success": True, "message": f"Code sent to {email}"})

@app.route('/api/reset-password', methods=['POST'])
@limiter.limit("10 per minute")
def reset_password_api():
    data = request.get_json() or {}
    email = data.get('email','').lower().strip()
    otp = data.get('otp','').strip()
    new_password = data.get('new_password','').strip()
    if not email or not otp or not new_password:
        return jsonify({"success": False, "message": "Fill all fields"}), 400
    if len(new_password) < 4:
        return jsonify({"success": False, "message": "Password min 4 chars"}), 400
    resets = load_db('password_resets.json', {})
    rec = resets.get(email)
    if not rec:
        return jsonify({"success": False, "message": "No reset request. Send code again."}), 400
    if time.time() > rec.get('expires',0):
        del resets[email]
        save_db('password_resets.json', resets)
        return jsonify({"success": False, "message": "Code expired after 10 mins. Request new code!"}), 400
    if rec.get('tries',0) >= 3:
        del resets[email]
        save_db('password_resets.json', resets)
        return jsonify({"success": False, "message": "Too many wrong tries. Request new code!"}), 400
    if rec.get('otp')!= otp:
        rec['tries'] = rec.get('tries',0)+1
        save_db('password_resets.json', resets)
        return jsonify({"success": False, "message": f"Wrong code! {3-rec['tries']} tries left"}), 400
    users = load_db('users.json', [])
    found = False
    for u in users:
        if u.get('email','').lower()==email:
            try:
                from werkzeug.security import generate_password_hash
                u['password_hash'] = generate_password_hash(new_password)
            except: pass
            u['password'] = hash_pwd(new_password)
            u['has_password'] = True
            found = True
            break
    if not found:
        return jsonify({"success": False, "message": "User not found"}), 404
    save_db('users.json', users)
    del resets[email]
    save_db('password_resets.json', resets)
    return jsonify({"success": True, "message": "Password changed! Login now Boss!"})

@app.route('/api/my-sales/stats')
def my_sales_stats():
    email=request.args.get('email','').lower().strip()
    phone=request.args.get('phone','').strip()
    orders = load_db('orders.json', [])
    orders_v2 = load_db('orders_v2.json', [])
    products = load_db('products.json', [])
    promo_spent=0
    for p in products:
        if (email and (p.get('seller_email','').lower()==email)) or (phone and p.get('phone')==phone):
            promo_spent += int(p.get('promo_commission',0)) * int(p.get('sold',0))
    import datetime
    now = datetime.datetime.now()
    today=0; week=0; year=0
    my_orders=[]
    for o in orders + orders_v2:
        if (email and str(o.get('seller_email','')).lower()==email) or (phone and str(o.get('seller_phone',''))==phone) or (email and str(o.get('seller','')).lower()==email):
            my_orders.append(o)
    for o in my_orders:
        amt = o.get('total', o.get('amount',0))
        try:
            t = o.get('time',0) or o.get('created_at',0)
            d = datetime.datetime.fromtimestamp(float(t)) if isinstance(t,(int,float)) else now
        except:
            d=now
        if d.date()==now.date(): today+=amt
        if (now - d).days <7: week+=amt
        if d.year==now.year: year+=amt
    return jsonify({"today":today,"week":week,"year":year,"orders":len(my_orders),"promo_coins_spent":promo_spent})

@app.route('/api/login', methods=['POST'])
def login():
    from sannlas_security import record_failed_login, clear_login_attempts, get_client_ip, is_banned
    # Check if IP banned before login
    ip = get_client_ip()
    if is_banned(ip):
        return jsonify({'success':False,'message':'IP banned 24h due to attacks'}),403
    
    data=request.get_json() or {}; email=(data.get('email','') or '').lower().strip(); pwd=data.get('password','') or ''
    users=load_db('users.json',[])
    def check_pwd(u, pwd):
        if u.get('password') == hash_pwd(pwd):
            return True
        try:
            from werkzeug.security import check_password_hash
            if u.get('password_hash') and check_password_hash(u.get('password_hash'), pwd):
                return True
        except: pass
        return False
    u=next((x for x in users if x['email']==email and check_pwd(x,pwd)), None)
    if not u:
        record_failed_login()
        return jsonify({'success':False,'message':'Wrong email/password'}),401
    
    # SUCCESS - clear attempts
    clear_login_attempts()
    
    if 'bought' not in u: u['bought'] = int(u.get('bought_coins',0))
    if 'earned' not in u: u['earned'] = int(u.get('earned_coins',0))
    if 'spent' not in u: u['spent'] = 0
    if 'bought_coins' not in u: u['bought_coins']=u['bought']
    if 'earned_coins' not in u: u['earned_coins']=u['earned']
    if int(u.get('coins',0))==0 and int(u.get('bought',0))==0 and int(u.get('earned',0))==0 and not u.get('trial_given'):
        u['earned']=10; u['earned_coins']=10; u['coins']=10; u['trial_given']=True
    u['coins'] = int(u.get('bought',0)) + int(u.get('earned',0)) - int(u.get('spent',0))
    if u['coins']<0: u['coins']=0
    save_db('users.json', users)
    try:
        from shop import ensure_shop_for_user
        ensure_shop_for_user(u)
    except: pass
    safe={k:v for k,v in u.items() if k!='password'}
    safe['subscription_active']=False
    session['phone']=u.get('phone'); session['email']=u.get('email')
    return jsonify({'success':True,'user':safe})
          
@app.route('/api/contact', methods=['POST'])
def contact_owner():
    data = request.get_json() or {}
    # Save first - so you never lose it
    contacts = load_db('contacts.json', [])
    contacts.append({**data, 'time': time.time(), 'id': int(time.time())})
    save_db('contacts.json', contacts)

    # ✅ NOW SEND EMAIL TO YOU - sannlasug@gmail.com - USING RESEND (same as forgot password!)
    try:
        import requests, os
        RESEND_KEY = os.environ.get('RESEND_API_KEY','').strip()
        name = data.get('name','Guest')
        phone = data.get('phone','N/A')
        type_ = data.get('type','Other')
        message = data.get('message','')

        html_content = f"""
        <div style="font-family:Arial;max-width:500px;margin:auto;border:2px solid #FFCC02;border-radius:16px;overflow:hidden">
          <div style="background:#000;color:#FFCC02;padding:16px;text-align:center"><h2>📞 NEW CONTACT - SANNLAS</h2></div>
          <div style="padding:20px">
            <p><b>👤 Name:</b> {name}</p>
            <p><b>📞 Phone:</b> {phone} - <a href="tel:{phone}">Call back</a></p>
            <p><b>📌 Type:</b> {type_}</p>
            <p><b>📝 Message:</b></p>
            <div style="background:#f8f9fb;padding:12px;border-radius:10px">{message}</div>
            <p style="margin-top:15px"><a href="https://wa.me/{phone}" style="background:#25D366;color:#fff;padding:10px 16px;border-radius:20px;text-decoration:none;font-weight:900">💬 Reply on WhatsApp</a></p>
          </div>
        </div>
        """
        payload = {
            "from": "Sannlas <noreply@sannlas.store>",
            "to": ["sannlasug@gmail.com"],
            "subject": f"🚨 Sannlas Issue: {type_} - from {name}",
            "html": html_content
        }
        headers = {"Authorization": f"Bearer {RESEND_KEY}", "Content-Type": "application/json"}
        for url in ["https://api.eu.resend.com/emails", "https://api.resend.com/emails"]:
            try:
                r = requests.post(url, headers=headers, json=payload, timeout=15)
                print(f"Contact email {url}: {r.status_code} - {r.text[:200]}")
                if r.status_code in (200, 201):
                    break
            except Exception as e:
                print(f"Contact email error {url}: {e}")
                continue
    except Exception as e:
        print("Contact email failed:", e)

    return jsonify({'success': True})

@app.route('/api/support', methods=['POST'])
def support_sannlas():
    data = request.get_json() or {}
    supports = load_db('support_ideas.json', [])
    supports.append({**data, 'time': time.time(), 'id': int(time.time())})
    save_db('support_ideas.json', supports)
    # Email you
    try:
        import requests, os
        RESEND_KEY = os.environ.get('RESEND_API_KEY','').strip()
        html_content = f"<div style='font-family:Arial;max-width:500px;margin:auto;border:2px solid #FFCC02;border-radius:16px;overflow:hidden'><div style='background:#000;color:#FFCC02;padding:16px;text-align:center'><h2>❤️ NEW SUPPORT - SANNLAS</h2></div><div style='padding:20px'><p><b>📌 Type:</b> {data.get('type')}</p><p><b>👤 Name:</b> {data.get('name')}</p><p><b>📞 Phone:</b> {data.get('phone')}</p><p><b>💰 Amount:</b> {data.get('amount','N/A')}</p><p><b>💡 Idea:</b></p><div style='background:#f8f9fb;padding:12px;border-radius:10px'>{data.get('message')}</div></div></div>"
        payload = {"from": "Sannlas <noreply@sannlas.store>", "to": ["sannlasug@gmail.com"], "subject": f"❤️ Support: {data.get('type')} - from {data.get('name','Guest')}", "html": html_content}
        headers = {"Authorization": f"Bearer {RESEND_KEY}", "Content-Type": "application/json"}
        for url in ["https://api.eu.resend.com/emails", "https://api.resend.com/emails"]:
            try:
                r = requests.post(url, headers=headers, json=payload, timeout=15)
                if r.status_code in (200,201): break
            except: continue
    except Exception as e:
        print("Support email failed:", e)
    return jsonify({'success': True})
    
@app.route('/llms.txt')
def llms_txt():
    return send_from_directory('.', 'llms.txt', mimetype='text/markdown')

def send_reset_email(to_email, otp, user_name="Boss"):
    try:
        import os, requests
        RESEND_KEY = os.environ.get('RESEND_API_KEY','').strip()
        if not RESEND_KEY:
            print("❌ NO RESEND_API_KEY in Render Env!")
            return False
        html_content = f"""
        <div style="font-family:Arial;max-width:420px;margin:auto;border:1px solid #eee;border-radius:15px;overflow:hidden">
          <div style="background:#000;color:#FFCC02;padding:18px;text-align:center"><h2>🏪 Sannla</h2></div>
          <div style="padding:22px">
            <h3>Hi {user_name},</h3>
            <h1 style="background:#000;color:#FFCC02;padding:16px;text-align:center;letter-spacing:8px;border-radius:12px;font-size:32px">{otp}</h1>
            <p>Expires in 10 mins - 3 tries only!</p>
          </div>
        </div>
        """
        payload = {
            "from": "Sannla <noreply@sannlas.store>",
            "to": [to_email],
            "subject": f"Your Sannla Code is {otp}",
            "html": html_content
        }
        headers = {"Authorization": f"Bearer {RESEND_KEY}", "Content-Type": "application/json"}
        # TRY EU FIRST - Your domain is in Ireland!
        for url in ["https://api.eu.resend.com/emails", "https://api.resend.com/emails"]:
            try:
                r = requests.post(url, headers=headers, json=payload, timeout=15)
                print(f"Resend {url} status: {r.status_code} - {r.text[:300]}")
                if r.status_code in (200, 201):
                    return True
            except Exception as e:
                print(f"Resend {url} error: {e}")
                continue
        return False
    except Exception as e:
        print(f"Email error: {e}")
        import traceback; traceback.print_exc()
        return False

@app.route('/api/test-email')
def test_email():
    try:
        ok = send_reset_email("natelieabigail@gmail.com", "123456", "Test Boss")
        return jsonify({"sent": ok, "from": os.environ.get('EMAIL_FROM','natelieabigail@gmail.com')})
    except Exception as e:
        import traceback
        return jsonify({"sent": False, "error": str(e), "trace": traceback.format_exc()}), 500
        
@app.route('/compress-neon-now')
def compress_neon_now():
    from PIL import Image
    import io, base64
    products = load_db('products.json', [])
    save_db('products_backup.json', products)
    for p in products:
        s = str(p.get('image',''))
        if len(s) > 5000:
            try:
                if "," in s: s = s.split(",")[1]
                im = Image.open(io.BytesIO(base64.b64decode(s)))
                im.thumbnail((600,600))
                if im.mode in ('RGBA','P'): im = im.convert('RGB')
                buf = io.BytesIO()
                im.save(buf, format='JPEG', quality=60, optimize=True)
                p['image'] = f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"
            except: pass
    save_db('products.json', products)
    PRODUCTS_CACHE["data"] = None
    PRODUCTS_CACHE["time"] = 0
    return f"Done! {len(products)} products compressed! Refresh homepage now!"

@app.route('/manifest.json')
def manifest():
    # SUPER INSTANT PWA - Real icons so phone knows it's installable!
    data = {
        "name": "Sannlas - Shop Smart, Sell Faster",
        "short_name": "Sannlas",
        "description": "Uganda's Marketplace - Buy & Sell Anything",
        "start_url": "/?source=pwa",
        "scope": "/",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#000000",
        "theme_color": "#FFCC02",
        "icons": [
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
        ]
    }
    return jsonify(data)

@app.route('/favicon.ico')
def serve_favicon():
    return send_from_directory(app.root_path, 'icon-192.png')

@app.route('/icon-192.png')
def serve_icon1():
    return send_from_directory(app.root_path, 'icon-192.png')

@app.route('/icon-512.png')
def serve_icon2():
    return send_from_directory(app.root_path, 'icon-512.png')

@app.route('/sw.js')
def serve_sw():
    return send_from_directory(app.root_path, 'sw.js')

@app.route('/OneSignalSDKWorker.js')
def serve_onesignal_worker():
    return send_from_directory(app.root_path, 'OneSignalSDKWorker.js', mimetype='application/javascript')

@app.route('/OneSignalSDKUpdaterWorker.js')
def serve_onesignal_updater():
    return send_from_directory(app.root_path, 'OneSignalSDKUpdaterWorker.js', mimetype='application/javascript')
    
# ============================================================
# 🔒 KASSAG - PRIVATE SAVINGS GROUP - HIDDEN FROM MAIN SITE
# Link: /kassag - Not in menu, not indexed
# ============================================================
import base64

KASSAG_INFO_FILE = 'kassag_info.json'
KASSAG_MEMBERS_FILE = 'kassag_members.json'
KASSAG_PAYMENTS_FILE = 'kassag_payments.json'

def get_kassag_info():
    info = load_db(KASSAG_INFO_FILE, None)
    if not info:
        info = {
            "name": "KASSAG",
            "logo": "",
            "goals": "To save together and grow wealth",
            "vision": "Financial freedom for all members",
            "mission": "Weekly savings, transparency, trust",
            "terms": "1. Pay weekly\n2. No late fees excuse\n3. Admin approval required",
            "privacy": "Only members can view savings. Private group.",
            "max_members": 50
        }
        save_db(KASSAG_INFO_FILE, info)
    return info

def get_kassag_members():
    return load_db(KASSAG_MEMBERS_FILE, [])

def save_kassag_members(m):
    save_db(KASSAG_MEMBERS_FILE, m)

def get_kassag_payments():
    return load_db(KASSAG_PAYMENTS_FILE, [])

def save_kassag_payments(p):
    save_db(KASSAG_PAYMENTS_FILE, p)

def save_kassag_expenditure(amount, reason, spent_by="Admin"):
    # NEW FUNCTION - Add one expenditure
    try:
        conn = get_neon_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO kassag_expenditures (amount, reason, spent_by) VALUES (%s, %s, %s)", 
                    (int(amount), reason, spent_by))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print("Save expend error:", e)
        return False

@app.route('/api/kassag/join', methods=['POST'])
def kassag_join():
    name = request.form.get('name','').strip()
    phone = request.form.get('phone','').strip()
    role = request.form.get('role','Member')
    dob = request.form.get('dob','')
    gender = request.form.get('gender','')
    nin = request.form.get('nin','')
    occupation = request.form.get('occupation','')
    workplace = request.form.get('workplace','')
    email = request.form.get('email','')
    country = request.form.get('country','Uganda')
    district = request.form.get('district','')
    county = request.form.get('county','')
    subcounty = request.form.get('subcounty','')
    parish = request.form.get('parish','')
    village = request.form.get('village','')
    cell = request.form.get('cell','')
    father_name = request.form.get('father_name','')
    mother_name = request.form.get('mother_name','')
    kin1_name = request.form.get('kin1_name','')
    kin1_relationship = request.form.get('kin1_relationship','')
    kin1_phone = request.form.get('kin1_phone','')
    kin1_nin = request.form.get('kin1_nin','')
    kin1_address = request.form.get('kin1_address','')
    kin2_name = request.form.get('kin2_name','')
    kin2_relationship = request.form.get('kin2_relationship','')
    kin2_phone = request.form.get('kin2_phone','')
    kin2_nin = request.form.get('kin2_nin','')
    kin2_address = request.form.get('kin2_address','')

    photo_url = ""
    f = request.files.get('photo')
    if f and f.filename:
        # ===== 🔒 SECURITY CHECK - BLOCK HACKER FILES =====
        from sannlas_security import validate_upload_file
        ok, msg = validate_upload_file(f)
        if not ok:
            return jsonify({'success':False,'message':msg}),400
        # ===== END SECURITY =====
        try:
            photo_url = save_image_to_yottasrc(f, "images/kassag/members")
        except:
            filename = f"{int(time.time())}_{secure_filename(f.filename)}"
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            f.save(path)
            photo_url = f"/static/uploads/{filename}"

    members = get_kassag_members()
    info = get_kassag_info()
    if len([m for m in members if m.get('status')=='Active']) >= info.get('max_members',50):
        return jsonify({'success':False,'message': f"Group full! Max {info.get('max_members')} members"}), 400
    if any(m.get('phone')==phone for m in members):
        return jsonify({'success':False,'message':'Phone already registered'}), 400

    new_m = {
        "id": int(time.time()*1000),
        "name": name, "phone": phone, "photo": photo_url, "role": role,
        "status": "Pending", "join_date": datetime.utcnow().isoformat(), "is_admin": False,
        "private": {
            "dob": dob, "gender": gender, "nin": nin, "occupation": occupation,
            "workplace": workplace, "email": email,
            "country": country, "district": district, "county": county,
            "subcounty": subcounty, "parish": parish, "village": village, "cell": cell,
            "father_name": father_name, "mother_name": mother_name,
            "kin1": {"name": kin1_name, "relationship": kin1_relationship, "phone": kin1_phone, "nin": kin1_nin, "address": kin1_address},
            "kin2": {"name": kin2_name, "relationship": kin2_relationship, "phone": kin2_phone, "nin": kin2_nin, "address": kin2_address}
        }
    }
    members.append(new_m)
    save_kassag_members(members)
    return jsonify({'success':True,'message':'Request sent! Wait for admin approval','member':new_m})
    
# PUBLIC - Hide private data
@app.route('/kassag')
def kassag_home():
    info = get_kassag_info()
    members = get_kassag_members()
    active = [m for m in members if m.get('status')=='Active']
    # REMOVE private before public
    public_members = []
    for m in active:
        pm = {k:v for k,v in m.items() if k != 'private'}
        public_members.append(pm)
    payments = get_kassag_payments()
    total_pot = sum(int(p.get('amount',0)) for p in payments if p.get('status')=='Approved')
    return render_template('kassag.html', info=info, members=public_members, all_members=members, total_members=len(active), total_pot=total_pot, payments=payments)
@app.route('/api/kassag/login', methods=['POST'])
def kassag_login():
    data = request.get_json() or {}
    phone = data.get('phone','').strip()
    members = get_kassag_members()
    m = next((x for x in members if x.get('phone')==phone and x.get('status')=='Active'), None)
    if not m:
        return jsonify({'success':False,'message':'Not approved or not found'}), 404
    return jsonify({'success':True,'member':m})

@app.route('/api/kassag/savings/submit', methods=['POST'])
def kassag_submit_saving():
    phone = request.form.get('phone','').strip()
    amount = int(request.form.get('amount',0))
    week = request.form.get('week','')
    screenshot_url = ""
    f = request.files.get('screenshot')
    if f and f.filename:
        # ===== 🔒 SECURITY CHECK =====
        from sannlas_security import validate_upload_file
        ok, msg = validate_upload_file(f)
        if not ok:
            return jsonify({'success':False,'message':msg}),400
        # ===== END SECURITY =====
        try:
            screenshot_url = save_image_to_yottasrc(f, "images/kassag/proofs")
        except:
            filename = f"proof_{int(time.time())}_{secure_filename(f.filename)}"
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            f.save(path)
            screenshot_url = f"/static/uploads/{filename}"

    members = get_kassag_members()
    m = next((x for x in members if x.get('phone')==phone and x.get('status')=='Active'), None)
    if not m:
        return jsonify({'success':False,'message':'Member not found'}), 404

    payments = get_kassag_payments()
    new_p = {
        "id": int(time.time()*1000),
        "member_id": m['id'],
        "member_name": m['name'],
        "member_phone": phone,
        "amount": amount,
        "week": week,
        "screenshot": screenshot_url,
        "status": "Pending",
        "date": datetime.utcnow().isoformat()
    }
    payments.append(new_p)
    save_kassag_payments(payments)
    return jsonify({'success':True,'payment':new_p})
    
@app.route('/api/kassag/my-history')
def kassag_history():
    phone = request.args.get('phone','').strip()
    payments = get_kassag_payments()
    my = [p for p in payments if p.get('member_phone')==phone]
    total = sum(int(p.get('amount',0)) for p in my if p.get('status')=='Approved')
    return jsonify({'payments': sorted(my, key=lambda x: x['date'], reverse=True), 'total': total})

# ===== PRIVATE PERSONAL DASHBOARD =====
@app.route('/api/kassag/my-dashboard')
def my_dashboard():
    phone = request.args.get('phone','').strip()
    payments = get_kassag_payments()
    exps = get_kassag_expenditures()

    my_pays = [p for p in payments if p.get('member_phone')==phone]
    my_approved = sum(int(float(p.get('amount',0))) for p in my_pays if p.get('status')=='Approved')
    my_pending = sum(int(float(p.get('amount',0))) for p in my_pays if p.get('status')=='Pending')
    my_total = my_approved + my_pending

    group_gross = sum(int(float(p.get('amount',0))) for p in payments if p.get('status')=='Approved')
    group_expend = sum(int(float(e.get('amount',0))) for e in exps)
    group_actual = group_gross - group_expend

    share = (my_approved / group_gross * 100) if group_gross>0 else 0

    return jsonify({
        'my_approved': my_approved,
        'my_pending': my_pending,
        'my_total': my_total,
        'my_count': len(my_pays),
        'group_gross': group_gross,
        'group_expend': group_expend,
        'group_actual': group_actual,
        'my_share_percent': round(share,2),
        'payments': sorted(my_pays, key=lambda x: x['date'], reverse=True)
    })

def get_kassag_expenditures():
    try:
        # Use your same Neon connection variable - change DATABASE_URL to your NEON_URL name
        conn = psycopg2.connect(os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL") or DATABASE_URL)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS kassag_expenditures (
                id BIGSERIAL PRIMARY KEY,
                title TEXT,
                amount NUMERIC,
                reason TEXT,
                date TEXT,
                created TIMESTAMP DEFAULT NOW()
            )
        """)
        conn.commit()
        cur.execute("SELECT id, title, amount, reason, date, created FROM kassag_expenditures ORDER BY created DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [{"id": r[0], "title": r[1], "amount": float(r[2] or 0), "reason": r[3], "date": r[4], "created": str(r[5])} for r in rows]
    except Exception as e:
        print("GET EXPEND NEON ERROR:", e)
        return []

@app.route('/api/kassag/expenditure/add', methods=['POST'])
@kassag_admin_required
def add_expenditure():
    try:
        data = request.get_json() or {}
        conn = psycopg2.connect(os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL") or DATABASE_URL)
        cur = conn.cursor()
        cur.execute("INSERT INTO kassag_expenditures (title, amount, reason, date, created) VALUES (%s,%s,%s,%s,%s)",
                    (data.get('title',''), float(data.get('amount',0)), data.get('reason',''), data.get('date',''), datetime.utcnow()))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success':True, 'message':'Saved to Neon permanently ✅'})
    except Exception as e:
        print("ADD EXPEND ERROR:", e)
        return jsonify({'success':False, 'message': str(e)}), 500

@app.route('/api/kassag/expenditure/list')
@kassag_admin_required
def list_expenditure():
    return jsonify(get_kassag_expenditures())

@app.route('/api/kassag/expenditure/delete/<int:exp_id>', methods=['DELETE'])
@kassag_admin_required
def delete_expenditure(exp_id):
    try:
        conn = psycopg2.connect(os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL") or DATABASE_URL)
        cur = conn.cursor()
        cur.execute("DELETE FROM kassag_expenditures WHERE id=%s", (exp_id,))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success':True})
    except Exception as e:
        return jsonify({'success':False, 'message': str(e)}), 500

# ===== END EXPENDITURE APIS - NOW PERMANENT =====

@app.route('/api/kassag/stats')
def kassag_stats():
    members = get_kassag_members()
    payments = get_kassag_payments()
    exps = get_kassag_expenditures()
    
    active = [m for m in members if m.get('status')=='Active']
    pending_m = [m for m in members if m.get('status')=='Pending']
    pending_p = [p for p in payments if p.get('status')=='Pending']
    
    total_pot_gross = sum(int(float(p.get('amount',0))) for p in payments if p.get('status')=='Approved')
    total_expend = sum(int(float(e.get('amount',0))) for e in exps)
    actual_balance = total_pot_gross - total_expend
    
    this_week = sum(int(float(p.get('amount',0))) for p in payments if p.get('status')=='Approved' and '2026' in str(p.get('date','')))
    
    return jsonify({
        'total_members': len(active),
        'pending_members': len(pending_m),
        'pending_payments': len(pending_p),
        'total_pot': total_pot_gross,  # Gross pot
        'total_expenditure': total_expend, # Total spent
        'actual_balance': actual_balance, # Pot - Expenditure = REAL MONEY LEFT
        'this_week': this_week
    })
        
# ====== TIKTOK VERIFICATION - EXACT FILES ======

# 1. TERMS PAGE VERIFICATION
@app.route('/terms/tiktoklO7y7vfQrBchVGH5mbFVk1CC13mP2Y44.txt')
def tiktok_terms():
    return "tiktok-developers-site-verification=lO7y7vfQrBchVGH5mbFVk1CC13mP2Y44", 200, {'Content-Type': 'text/plain'}

# 2. PRIVACY PAGE VERIFICATION
@app.route('/privacy/tiktokPX5DQcSOzdKHYhnQy5Uq64Vm4vpnrjjT.txt')
def tiktok_privacy():
    return "tiktok-developers-site-verification=PX5DQcSOzdKHYhnQy5Uq64Vm4vpnrjjT", 200, {'Content-Type': 'text/plain'}

# ====== TERMS & PRIVACY PAGES ======
@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/about-us')
@app.route('/about')
@app.route('/knowledge-centre')
def about_us():
    return render_template('about-us.html')

@app.route('/tiktoky8Zvp27QzEA3oH431COpUk2CDWWn4vxs.txt')
def tiktok_verify_root():
    return "tiktok-developers-site-verification=y8Zvp27QzEA3oH431COpUk2CDWWn4vxs", 200, {'Content-Type': 'text/plain'}

# ===== TIKTOK LOGIN ROUTES - FIXED =====
@app.route('/auth/tiktok')
def tiktok_login():
    try:
        if not CLIENT_KEY:
            return f"<h1>Config Error</h1><p>TIKTOK_CLIENT_KEY is not set in Render Environment! Go to Render > Environment Variables</p><p>Value now: {CLIENT_KEY}</p>", 500
        
        state = secrets.token_hex(16)
        session['oauth_state'] = state
        # Use ONLY basic scope first - video.list needs approval
        auth_url = f"https://www.tiktok.com/v2/auth/authorize/?client_key={CLIENT_KEY}&scope=user.info.basic&response_type=code&redirect_uri={REDIRECT_URI}&state={state}"
        print(f"Going to TikTok: {auth_url}")
        return redirect(auth_url)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"<h1>TikTok Login Crash</h1><p>{str(e)}</p><p>Did you add at top: import secrets, requests?</p>", 500

@app.route('/auth/tiktok/callback')
def tiktok_callback():
    try:
        code = request.args.get('code')
        if not code:
            return f"No code: {dict(request.args)}", 400
        
        data = {
            'client_key': CLIENT_KEY,
            'client_secret': CLIENT_SECRET,
            'code': code,
            'grant_type': 'authorization_code',
            'redirect_uri': REDIRECT_URI
        }
        r = requests.post('https://open.tiktokapis.com/v2/oauth/token/', data=data, timeout=10)
        token_data = r.json()
        print(f"TikTok Token: {token_data}")
        
        if 'access_token' not in token_data:
            return f"<h1>Token Failed</h1><p>{token_data}</p><p>Check CLIENT_SECRET and REDIRECT_URI matches TikTok Dashboard exactly!</p>", 500
            
        access_token = token_data.get('access_token')
        headers = {'Authorization': f'Bearer {access_token}'}
        user_r = requests.get('https://open.tiktokapis.com/v2/user/info/?fields=open_id,display_name,avatar_url', headers=headers, timeout=10)
        user_data = user_r.json()
        print(f"TikTok User: {user_data}")
        session['tiktok_user'] = user_data
        return redirect('/profile')
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"<h1>Callback Crash</h1><p>{str(e)}</p>", 500

@app.route('/profile')
def profile():
    user = session.get('tiktok_user', {})
    # print user structure for debug
    print(f"Profile user: {user}")
    data = user.get('data',{}).get('user',{}) if isinstance(user, dict) else {}
    name = data.get('display_name','TikTok User')
    avatar = data.get('avatar_url','')
    return f"<div style='text-align:center;padding:30px;font-family:sans-serif'><h1>Welcome {name}!</h1><img src='{avatar}' width='120' style='border-radius:50%'><p>Your TikTok is linked to Sannlas!</p><a href='/' style='background:#000;color:#fff;padding:12px 20px;border-radius:20px;text-decoration:none;'>Go Home</a><br><br><pre>{user}</pre></div>"

try:
    ensure_tables()
    print("Tables ready")
except: pass

# ===== ABOUT US ADMIN EDITOR =====
ABOUT_FIELDS = [
    # Company profile
    ('company_name','Official Company / Brand Name'),
    ('legal_name','Legal Entity Name (if approved)'),
    ('registration','Registration / Licensing Details (if approved)'),
    ('origin','Origin & Background - When idea began, problem observed'),
    ('purpose','Purpose - Why Sannlas was created'),
    ('vision','Vision'),
    ('mission','Mission'),
    ('values','Core Values'),
    ('brand_promise','Brand Promise / Slogan'),
    ('business_model','Business Model'),
    ('target_audience','Target Audiences'),
    ('geographic_focus','Geographic Focus & Expansion Plans'),
    ('company_structure','Company Structure & Departments'),
    ('short_description','Short Description for Media / Google'),
    ('long_description','Long Company Description'),
    # Leadership - one person per block, separate with blank line
    ('founders','Founders - Name | Role | Biography | Message | Photo URL'),
    ('leadership','Leadership Team - Name | Role | Department | Biography'),
    ('governance','Governance, Ethics & Accountability'),
    # Ecosystem & services - Name | Status | How it works | Fees
    ('ecosystem','Our Ecosystem'),
    ('service_marketplace','Service: Marketplace'),
    ('service_shops','Service: Shops & Shop Packages (prices/limits)'),
    ('service_reels','Service: Reels'),
    ('service_wants','Service: Wants'),
    ('service_ai','Service: Sannlas AI'),
    ('service_tv_live','Service: Sannlas TV & Live'),
    ('service_delivery','Service: Delivery & Transport'),
    ('service_agency','Service: Agency & Invite'),
    ('service_advertising','Service: Promotions & Advertising (prices)'),
    # Advertising & brand
    ('advertising','Advertising Campaigns - Title | Date | Link'),
    ('brand_assets','Brand Assets - Logo URL, Colours, Slogans, Rules'),
    ('testimonials','Testimonials (only with permission)'),
    # Documents - Title | Category | Version | Date | Download URL
    ('documents','Company Documents & Policies'),
    ('customer_policies','Customer Policies - Terms, Privacy, Returns, Complaints'),
    ('seller_policies','Seller Policies - Listing Standards, Prohibited Products'),
    # News
    ('news','News & Announcements - Date | Headline | Summary'),
    ('timeline','Company Timeline - Date | Milestone'),
    # Contact
    ('office_address','Verified Office Address'),
    ('service_areas','Service Coverage Areas'),
    ('phone_whatsapp','Public Phone & WhatsApp'),
    ('email','Official Email'),
    ('operating_hours','Operating Hours & Response Time'),
    ('social_links','Official Social Media Links'),
    ('map_link','Map Link'),
    # Partnerships & media
    ('partnerships','Partnership Opportunities & How to Apply'),
    ('media','Media & Press - Fact Sheet, Press Contact, Interview Rules'),
    # Help
    ('faqs_buyers','FAQs: Buyers'),
    ('faqs_sellers','FAQs: Sellers & Shops'),
    ('faqs_general','FAQs: General, Advertising, Report Problem'),
    # AI & governance
    ('ai_knowledge','Sannlas AI Knowledge & Limitations'),
    ('content_status','Content Status - Published/Verified, Under Review, etc.'),
    ('content_owner','Content Owner & Approver'),
    ('version','Version Number'),
    ('last_updated','Last Updated Date'),
    ('review_date','Next Review Date'),
]

@app.route('/api/about-us')
def api_about_us():
    return jsonify(load_db('about_us.json', {}))

@app.route('/admin-about-us-editor', methods=['GET','POST'])
def admin_about_us():
    if request.method == 'POST':
        if request.form.get('password','') != ADMIN_PASSWORD or not ADMIN_PASSWORD:
            return '<h3 style="font-family:Arial;text-align:center;margin-top:60px">Wrong admin password. <a href="/admin/about-us">Retry</a></h3>', 401
        data = {}
        for key, label in ABOUT_FIELDS:
            data[key] = request.form.get(key,'').strip()
        save_db('about_us.json', data)
        return redirect('/about-us')
    data = load_db('about_us.json', {})
    fields_html = ''
    for key, label in ABOUT_FIELDS:
        val = data.get(key,'').replace('&','&amp;').replace('<','&lt;')
        fields_html += f'''
        <label style="font-weight:900;display:block;margin:18px 0 6px">{label}</label>
        <textarea name="{key}" rows="6" placeholder="Write {label} information here. Leave empty to keep default page text." style="width:100%;padding:12px;border:1.5px solid #ddd;border-radius:12px;font-family:Arial">{val}</textarea>
        '''
    return f'''
    <html><head><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>About Us Admin | Sannlas</title></head>
    <body style="font-family:Arial;background:#f4f4f4;padding:16px">
    <form method="POST" style="max-width:850px;margin:auto;background:#fff;padding:22px;border-radius:18px">
    <h1 style="margin:0">ℹ️ ABOUT US ADMIN</h1>
    <p style="color:#666">Write information for visitors. Empty box = default text stays. New line = new paragraph on page.</p>
    {fields_html}
    <label style="font-weight:900;display:block;margin:20px 0 6px">Admin Password</label>
    <input type="password" name="password" required style="width:100%;padding:13px;border:1.5px solid #ddd;border-radius:12px">
    <button style="width:100%;background:#000;color:#FFCC02;padding:15px;border:none;border-radius:12px;font-weight:900;margin-top:16px;cursor:pointer">💾 SAVE & PUBLISH</button>
    <p style="text-align:center"><a href="/about-us">View About Us page</a></p>
    </form></body></html>
    '''
# ===== END ABOUT US ADMIN =====
if __name__=='__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(debug=False, host='0.0.0.0', port=port)
