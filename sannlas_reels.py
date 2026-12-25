# ============================================================
# SANNLAS REELS - CLEAN VERSION - STEP 3 REWRITE
# Works with: sannlas_reels_centre.py (AI Moderation)
# + sannlas_detector.py (Combined: Scam + Porn + Copyright)
# ============================================================
import os, traceback, json, time, re, random
from flask import Blueprint, request, jsonify, render_template, send_from_directory, redirect
from datetime import datetime, timezone
import psycopg2
from yottasrc_storage import save_reel_to_yottasrc

reels_bp = Blueprint('reels_bp', __name__)

_feed_cache = {'data': [], 'time': 0, 'followed': {}, 'liked': {}, 'key': ''}

# ---------- DATABASE ----------
def get_conn():
    DATABASE_URL = os.getenv('DATABASE_URL')
    return psycopg2.connect(DATABASE_URL, sslmode='require')

def clean_slug(raw_name):
    if not raw_name:
        return 'shop'
    raw = str(raw_name).strip()
    raw = raw.replace('%20', ' ').replace('%2', ' ')
    slug = re.sub(r'[^a-z0-9]+', '-', raw.lower()).strip('-')
    return slug or 'shop'

# ---------- LOAD HELPERS ----------
def load_products_json():
    try:
        for path in ['data/products.json', 'products.json']:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return {str(p.get('id')): p for p in data}
    except Exception as e:
        print("Load products.json fail:", e)
    return {}

def load_shops_map():
    shops_data = []
    users_data = []
    try:
        conn = get_conn()
        cur = conn.cursor()
        for key in ['shops.json', 'users.json']:
            cur.execute("SELECT data FROM kv_store WHERE key=%s", (key,))
            row = cur.fetchone()
            data = row[0] if row else []
            if isinstance(data, str):
                try:
                    data = json.loads(data)
                except:
                    data = []
            if key == 'shops.json':
                shops_data = data or []
            else:
                users_data = data or []
        cur.close()
        conn.close()
    except Exception as e:
        print("load_shops_map DB fail:", e)
    m = {}
    try:
        for s in shops_data:
            if not isinstance(s, dict):
                continue
            s = dict(s)
            s['logo'] = s.get('logo') or s.get('logo_url') or s.get('profile_photo') or s.get('shop_logo') or ''
            slug = clean_slug(s.get('shop_slug') or s.get('slug') or s.get('business_name') or '')
            name = (s.get('business_name') or s.get('name') or '').lower().strip()
            email = (s.get('owner_email') or s.get('email') or '').lower().strip()
            if slug:
                m[slug] = s
            if name:
                m[name] = s
            if email:
                m[email] = s
        for u in users_data:
            if not isinstance(u, dict):
                continue
            u_email = (u.get('email') or '').lower().strip()
            u_business = (u.get('business') or u.get('shop_name') or '').lower().strip()
            u_slug = clean_slug(u_business)
            if u_email:
                if u_business not in m:
                    m[u_business] = {'email': u_email, 'owner_email': u_email, 'business_name': u.get('business'), 'logo': u.get('profile_photo') or u.get('logo') or ''}
                if u_slug not in m:
                    m[u_slug] = {'email': u_email, 'owner_email': u_email, 'business_name': u.get('business'), 'logo': u.get('profile_photo') or u.get('logo') or ''}
    except Exception as e:
        print("load_shops_map error:", e)
    return m

# ---------- CREATE TABLE + ALL COLUMNS ----------
def ensure_reels_table():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_reels (
            id BIGSERIAL PRIMARY KEY,
            user_email TEXT,
            user_name TEXT,
            shop_name TEXT,
            shop_slug TEXT,
            caption TEXT,
            description TEXT,
            price TEXT,
            promo_link TEXT,
            location TEXT,
            hashtags TEXT,
            video_url TEXT,
            product_link TEXT,
            product_id TEXT,
            likes INT DEFAULT 0,
            created TIMESTAMP DEFAULT NOW()
        )
    """)
    columns = [
        ('views', 'INT DEFAULT 0'),
        ('shares', 'INT DEFAULT 0'),
        ('comments_count', 'INT DEFAULT 0'),
        ('saves', 'INT DEFAULT 0'),
        ('category', "TEXT DEFAULT ''"),
        ('duration', 'FLOAT DEFAULT 0'),
        ('score', 'FLOAT DEFAULT 0'),
        ('agent_phone', "TEXT DEFAULT ''"),
        ('agent_email', "TEXT DEFAULT ''"),
        ('as_shop', "TEXT DEFAULT ''"),
        ('is_agent_upload', 'INT DEFAULT 0'),
        ('status', "TEXT DEFAULT 'published'"),
        ('risk_score', 'INT DEFAULT 0'),
        ('risk_category', "TEXT DEFAULT 'low'"),
        ('risk_reason', "TEXT DEFAULT ''"),
        ('report_count', 'INT DEFAULT 0'),
        ('is_hidden', 'INT DEFAULT 0'),
        ('ai_confidence', 'INT DEFAULT 85'),
        ('moderation_note', "TEXT DEFAULT ''"),
    ]
    for col, dtype in columns:
        try:
            cur.execute(f"ALTER TABLE sannlas_reels ADD COLUMN IF NOT EXISTS {col} {dtype}")
        except:
            pass
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_reel_interactions (
            id BIGSERIAL PRIMARY KEY,
            reel_id BIGINT,
            user_email TEXT,
            action TEXT,
            watch_time FLOAT DEFAULT 0,
            created TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_follows (
            id BIGSERIAL PRIMARY KEY,
            follower_email TEXT,
            following_email TEXT,
            created TIMESTAMP DEFAULT NOW(),
            UNIQUE(follower_email, following_email)
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

# ---------- AI HELPER - STEP 3 REWRITE: COMBINED DETECTOR ----------
def run_ai_moderation(caption, product_id, seller_email="",
                      video_url="", description="", hashtags="",
                      video_filename="", audio_text="", frame_text=""):
    """
    STEP 3: Combined Detector - Scam + Porn + Copyright
    Checks: Caption + Description + Hashtags + Video URL + Filename + Audio + Frame Text
    Returns: (status, score, category, reason)
    Score 0-20 = Published | 21-40 = Pending | 41-70 = Pending (You check) | 71-100 = Rejected
    """
    try:
        from sannlas_reels_centre import ai_score_reel, get_settings
        # AI returns 6 values: score, cat, reason, action, conf, checks
        # STEP 3 FIX: Pass video_url + filename + description + hashtags - was "" before!
        score, cat, reason, action, conf, checks = ai_score_reel(
            caption=caption,
            product_id=product_id,
            video_url=video_url,
            seller_email=seller_email,
            description=description,
            hashtags=hashtags,
            video_filename=video_filename,
            audio_text=audio_text,
            frame_text=frame_text
        )
        mode = get_settings().get('publishing_mode', 'hybrid')

        # Mode B: Manual - EVERYTHING goes to you, AI never auto-publishes
        if mode == 'manual':
            return 'pending_review', score, cat, reason + " | Mode B: Manual - Waiting for Boss"

        # Mode A: AI Auto / Mode C: Hybrid
        if action == 'block':
            status = 'rejected'
        elif action == 'auto_approve':
            status = 'published'
        elif action in ['human_review', 'extra_check']:
            status = 'pending_review'
        else:
            status = 'pending_review'

        # Uncertain Zone 35-45 - AI is not sure, YOU must decide!
        if 35 <= score <= 45:
            status = 'pending_review'

        return status, score, cat, reason
    except Exception as e:
        print("AI moderation fallback:", e)
        traceback.print_exc()
        return 'pending_review', 50, 'high', 'AI fallback - Needs human check'

# ---------- SCORE FOR FEED ----------
def calc_reel_score(reel, viewer_email='', followed_set=None, liked_categories=None):
    likes = int(reel.get('likes') or 0)
    views = int(reel.get('views') or 0)
    comments = int(reel.get('comments_count') or 0)
    shares = int(reel.get('shares') or 0)
    saves = int(reel.get('saves') or 0)
    created = reel.get('created')
    try:
        if isinstance(created, str):
            created = datetime.fromisoformat(created.replace('Z', '+00:00'))
        if created and created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        hours = (datetime.now(timezone.utc) - created).total_seconds() / 3600 if created else 9999
    except:
        hours = 9999
    if hours < 1:
        fresh = 100000
    elif hours < 6:
        fresh = 50000
    elif hours < 24:
        fresh = 20000
    elif hours < 72:
        fresh = 5000
    elif hours < 168:
        fresh = 1000
    else:
        fresh = 0
    engagement = (likes * 3) + (comments * 5) + (shares * 10) + (saves * 8) + (views * 0.5)
    engagement = min(engagement, 999)
    personal = 0
    if followed_set and (reel.get('user_email') or '').lower() in followed_set:
        personal += 50
    if liked_categories:
        cat = (reel.get('category') or '').lower()
        if cat in liked_categories:
            personal += 30
    new_seller = 20 if views < 20 and hours < 24 else 0
    score = fresh + engagement + personal + new_seller
    score += random.uniform(0, 5)
    return round(score, 2)

# ---------- PAGES ----------
@reels_bp.route('/reels')
@reels_bp.route('/reels.html')
def reels_page():
    try:
        return render_template('reels.html')
    except:
        try:
            return send_from_directory('.', 'reels.html')
        except:
            return send_from_directory('templates', 'reels.html')

@reels_bp.route('/profile/<shop_slug>')
@reels_bp.route('/@<shop_slug>')
@reels_bp.route('/reels/user/<shop_slug>')
@reels_bp.route('/user/<shop_slug>')
def user_profile_page(shop_slug):
    return redirect(f"/shop/{clean_slug(shop_slug)}", code=301)

# ---------- FEED ----------
@reels_bp.route('/api/sannlas/reels/feed')
def reels_feed():
    try:
        viewer_email = (request.args.get('user_email') or request.args.get('email') or '').lower().strip()
        page = int(request.args.get('page') or 1)
        limit = int(request.args.get('limit') or 20)
        search_q = (request.args.get('search') or request.args.get('q') or '').lower().strip()
        search_like = '%' + search_q.rstrip('s') + '%' if search_q else ''
        if page == 1 and limit <= 2:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT id, user_email, user_name, shop_name, shop_slug, caption,
                       description, product_id, video_url, likes, views, shares,
                       comments_count, saves, category, price, created
                FROM sannlas_reels
                WHERE status = 'published' AND is_hidden = 0
                ORDER BY id DESC LIMIT 2
            """)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
            cur.close()
            conn.close()
            data = [dict(zip(cols, r)) for r in rows]
            for reel in data:
                shop = reel.get('shop_name') or reel.get('user_name') or 'SANNLAS SHOP'
                slug = clean_slug(reel.get('shop_slug') or shop)
                reel['shop_name'] = shop
                reel['shop_slug'] = slug
                reel['shop_profile_url'] = f"/shop/{slug}"
                reel['shop_logo'] = ''
                reel['promo_coins'] = 3
                reel['promo_commission_ugx'] = 1797
                reel['earn_amount'] = 1797
                reel['product_link'] = f"/product/{reel.get('product_id')}" if reel.get('product_id') else f"/shop/{slug}"
                reel['buy_link'] = reel['product_link']
                reel['promote_link'] = reel['product_link']
            return jsonify(data)
        products_map = load_products_json()
        shops_map = load_shops_map()
        now = time.time()
        cache_key = viewer_email or 'guest'
        use_cache = (not search_q and now - _feed_cache.get('time', 0) < 10 and _feed_cache.get('key') == cache_key and _feed_cache.get('data'))
        if use_cache:
            final = _feed_cache['data']
            followed_set = _feed_cache.get('followed', set())
        else:
            conn = get_conn()
            cur = conn.cursor()
            followed_set = set()
            liked_categories = set()
            if viewer_email:
                try:
                    cur.execute("SELECT following_email FROM sannlas_follows WHERE follower_email=%s", (viewer_email,))
                    followed_set = set([r[0].lower() for r in cur.fetchall() if r[0]])
                    cur.execute("""
                        SELECT r.category FROM sannlas_reel_interactions i
                        JOIN sannlas_reels r ON r.id = i.reel_id
                        WHERE i.user_email=%s AND i.action IN ('like','save','share')
                        GROUP BY r.category ORDER BY COUNT(*) DESC LIMIT 3
                    """, (viewer_email,))
                    liked_categories = set([r[0].lower() for r in cur.fetchall() if r[0]])
                except:
                    pass
            if search_q:
                cur.execute("""
                    SELECT id, user_email, user_name, shop_name, shop_slug, caption,
                           description, product_id, video_url, likes, views, shares,
                           comments_count, saves, category, price, created, hashtags
                    FROM sannlas_reels
                    WHERE status = 'published' AND is_hidden = 0
                    AND (LOWER(COALESCE(caption,'')) LIKE %s
                      OR LOWER(COALESCE(description,'')) LIKE %s
                      OR LOWER(COALESCE(category,'')) LIKE %s
                      OR LOWER(COALESCE(hashtags,'')) LIKE %s
                      OR LOWER(COALESCE(shop_name,'')) LIKE %s
                      OR LOWER(COALESCE(user_name,'')) LIKE %s)
                    ORDER BY id DESC LIMIT 100
                """, (search_like, search_like, search_like, search_like, search_like, search_like))
            else:
                cur.execute("""
                    SELECT id, user_email, user_name, shop_name, shop_slug, caption,
                           description, product_id, video_url, likes, views, shares,
                           comments_count, saves, category, price, created
                    FROM sannlas_reels
                    WHERE status = 'published' AND is_hidden = 0
                    ORDER BY id DESC LIMIT 100
                """)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
            data = [dict(zip(cols, r)) for r in rows]
            cur.close()
            conn.close()
            scored = []
            for reel in data:
                reel['algo_score'] = calc_reel_score(reel, viewer_email, followed_set, liked_categories)
                scored.append(reel)
            scored.sort(key=lambda x: x['algo_score'], reverse=True)
            final = []
            last_shop = ''
            skipped = []
            for idx, r in enumerate(scored):
                shop = r.get('shop_slug') or ''
                if idx < 3:
                    final.append(r)
                    last_shop = shop
                    continue
                if shop == last_shop and len(final) < 20:
                    skipped.append(r)
                    continue
                final.append(r)
                last_shop = shop
            final.extend(skipped)
            _feed_cache['data'] = final
            _feed_cache['time'] = now
            _feed_cache['key'] = cache_key
            _feed_cache['followed'] = followed_set
        start = (page - 1) * limit
        page_data = final[start:start + limit]
        for reel in page_data:
            try:
                pid = str(reel.get('product_id') or '').strip()
                shop = reel.get('shop_name') or reel.get('user_name') or 'SANNLAS SHOP'
                slug = clean_slug(reel.get('shop_slug') or shop)
                reel['shop_name'] = shop
                reel['shop_slug'] = slug
                shop_obj = shops_map.get(slug) or shops_map.get(shop.lower()) or shops_map.get((reel.get('user_email') or '').lower()) or {}
                reel['shop_logo'] = shop_obj.get('logo') or shop_obj.get('logo_url') or shop_obj.get('profile_photo') or ''
                reel['profile_photo'] = reel['shop_logo']
                reel['avatar'] = reel['shop_logo']
                reel['shop_profile_url'] = f"/shop/{slug}"
                db_email = reel.get('user_email') or ''
                shop_email = shop_obj.get('email') or shop_obj.get('owner_email') or ''
                final_email = (db_email or shop_email or '').lower().strip()
                reel['user_email'] = final_email
                reel['shop_email'] = final_email
                reel['email'] = final_email
                reel['user_id'] = final_email or slug
                reel['shop_id'] = final_email or slug
                reel['is_following'] = final_email in followed_set
                reel['category'] = reel.get('category') or ''
                reel['views'] = int(reel.get('views') or 0)
                reel['shares'] = int(reel.get('shares') or 0)
                reel['comments_count'] = int(reel.get('comments_count') or 0)
                product_data = products_map.get(pid) if pid else None
                real_price = 0
                if product_data:
                    try:
                        real_price = int(float(product_data.get('discount_price') or product_data.get('price') or 0))
                    except:
                        real_price = 0
                if not real_price:
                    try:
                        real_price = int(float(reel.get('price') or 0))
                    except:
                        real_price = 0
                reel['price'] = real_price
                reel['product_price'] = real_price
                raw_coins = 3
                if product_data:
                    raw_coins = product_data.get('promo_coins') or product_data.get('promo_commission') or 3
                try:
                    promo_coins = int(float(str(raw_coins).strip()))
                except:
                    promo_coins = 3
                ugx = promo_coins * 599
                reel['promo_coins'] = promo_coins
                reel['promo_commission'] = promo_coins
                reel['promo_commission_ugx'] = ugx
                reel['earn_amount'] = ugx
                reel['earn_amount_formatted'] = f"{ugx:,}"
                if pid:
                    reel['promote_link'] = f"/promotion/{pid}?commission={promo_coins}&from=reels"
                    reel['product_link'] = f"/product/{pid}"
                    reel['buy_link'] = f"/product/{pid}"
                else:
                    reel['promote_link'] = f"/shop/{slug}"
                    reel['product_link'] = f"/shop/{slug}"
                    reel['buy_link'] = f"/shop/{slug}"
            except Exception as e:
                print(f"Reel fail {reel.get('id')}: {e}")
        return jsonify(page_data)
    except Exception as e:
        print("FEED ERROR:", e)
        traceback.print_exc()
        return jsonify([])

# ---------- USER REELS ----------
@reels_bp.route('/api/sannlas/reels/user/<shop_slug>')
def get_user_reels(shop_slug):
    try:
        ensure_reels_table()
        products_map = load_products_json()
        shops_map = load_shops_map()
        conn = get_conn()
        cur = conn.cursor()
        incoming = clean_slug(shop_slug)
        cur.execute("SELECT * FROM sannlas_reels ORDER BY id DESC LIMIT 200")
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description]
        all_data = [dict(zip(cols, r)) for r in rows]
        filtered = []
        for r in all_data:
            db_slug = clean_slug(r.get('shop_slug') or '')
            db_name = clean_slug(r.get('shop_name') or '')
            db_user = clean_slug(r.get('user_name') or '')
            if incoming in [db_slug, db_name, db_user] or db_slug == incoming:
                filtered.append(r)
        data = filtered
        for reel in data:
            pid = str(reel.get('product_id') or '').strip()
            shop = reel.get('shop_name') or reel.get('user_name') or 'SANNLAS SHOP'
            slug = clean_slug(reel.get('shop_slug') or shop)
            reel['shop_name'] = shop
            reel['shop_slug'] = slug
            shop_obj = shops_map.get(slug) or shops_map.get((reel.get('user_email') or '').lower()) or {}
            reel['shop_logo'] = shop_obj.get('logo') or shop_obj.get('logo_url') or shop_obj.get('profile_photo') or ''
            reel['profile_photo'] = reel['shop_logo']
            reel['avatar'] = reel['shop_logo']
            reel['shop_profile_url'] = f"/shop/{slug}"
            db_email = reel.get('user_email') or ''
            shop_email = shop_obj.get('email') or ''
            final_email = (db_email or shop_email or '').lower().strip()
            reel['user_email'] = final_email
            reel['shop_email'] = final_email
            reel['email'] = final_email
            reel['user_id'] = final_email or slug
            reel['shop_id'] = final_email or slug
            raw_coins = 3
            if pid and pid in products_map:
                pd = products_map[pid]
                raw_coins = pd.get('promo_coins') or pd.get('promo_commission') or 3
            try:
                promo_coins = int(float(str(raw_coins).strip()))
            except:
                promo_coins = 3
            ugx = promo_coins * 599
            reel['promo_coins'] = promo_coins
            reel['earn_amount'] = ugx
            reel['earn_amount_formatted'] = f"{ugx:,}"
            reel['promote_link'] = f"/promotion/{pid}?commission={promo_coins}&from=reels" if pid else f"/shop/{slug}"
        cur.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        print("USER REELS ERROR:", e)
        traceback.print_exc()
        return jsonify([])

# ---------- UPLOAD 1: VIDEO FILE ----------
@reels_bp.route('/api/sannlas/reels/upload', methods=['POST'])
def upload_reel_to_yotta():
    try:
        ensure_reels_table()
        f = request.files.get('video') or request.files.get('file') or request.files.get('reel')
        if not f or not f.filename:
            return jsonify({'success': False, 'error': 'No video file sent!'}), 400
        f.seek(0, os.SEEK_END)
        file_size = f.tell()
        f.seek(0)
        print(f"Upload size: {file_size/1024/1024:.1f} MB - {f.filename}")
        if file_size > 50 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'Too big! Max 50MB Boss! Compress with CapCut and try again.'}), 400
        if file_size == 0:
            return jsonify({'success': False, 'error': 'Empty file!'}), 400
        ext = (f.filename.rsplit('.', 1)[-1] if '.' in f.filename else '').lower()
        if ext not in ['mp4', 'mov', 'webm', 'mkv', 'm4v']:
            return jsonify({'success': False, 'error': 'Only MP4 / MOV video allowed!'}), 400
        # STEP 3: Save original filename BEFORE Yotta - AI checks it!
        video_filename = f.filename or ''
        video_url = save_reel_to_yottasrc(f, "reel")
        as_shop = (request.form.get('as_shop') or '').strip()
        agent_phone = (request.form.get('agent_phone') or '').strip()
        agent_email = (request.form.get('agent_email') or '').lower().strip()
        is_agent = (request.form.get('is_agent_upload') == '1' or bool(as_shop))
        user_email = (request.form.get('user_email') or request.form.get('email') or '').lower().strip()
        if not user_email and not is_agent:
            return jsonify({'success': False, 'error': 'login first!'}), 400
        if not user_email:
            user_email = agent_email or 'agent@sannlas.store'
        if is_agent and as_shop:
            shop_slug = clean_slug(as_shop)
            shop_name = as_shop
            try:
                products_map = load_products_json()
                owner_email = ''
                owner_business = ''
                for p in products_map.values():
                    if clean_slug(p.get('shop_slug') or '') == shop_slug:
                        owner_email = (p.get('seller_email') or p.get('email') or p.get('user_email') or '').lower().strip()
                        owner_business = p.get('business') or p.get('shop_name') or ''
                        if owner_email:
                            break
                if not owner_email:
                    shops_map = load_shops_map()
                    so = shops_map.get(shop_slug) or {}
                    owner_email = (so.get('email') or so.get('owner_email') or '').lower().strip()
                    owner_business = so.get('business_name') or so.get('name') or ''
                if owner_email:
                    user_email = owner_email
                if owner_business:
                    shop_name = owner_business
                user_name = shop_name
            except:
                user_name = shop_name
        else:
            user_name = request.form.get('user_name') or (user_email.split('@')[0] if user_email else 'SANNLAS USER')
            shop_name = request.form.get('shop_name') or user_name or 'SANNLAS SHOP'
            shop_slug = clean_slug(request.form.get('shop_slug') or shop_name)
        caption = request.form.get('caption') or request.form.get('product_name') or 'New Reel 🔥'
        product_id = request.form.get('product_id') or ''
        category = request.form.get('category') or ''
        hashtags = request.form.get('hashtags') or ''
        location = request.form.get('location') or ''
        price = str(request.form.get('price') or '')
        promo_link = request.form.get('promo_link') or ''
        description = request.form.get('description') or caption
        # --- AI MODERATION - STEP 3: Now with video_url + filename + description + hashtags ---
        new_status, ai_score, ai_cat, ai_reason = run_ai_moderation(
            caption, product_id, user_email,
            video_url=video_url,
            description=description,
            hashtags=hashtags,
            video_filename=video_filename,
            audio_text=request.form.get('audio_text') or '',
            frame_text=request.form.get('frame_text') or ''
        )
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO sannlas_reels (
                user_email, user_name, shop_name, shop_slug,
                caption, description, product_id, video_url, likes,
                category, hashtags, location, price, promo_link, product_link,
                agent_phone, agent_email, as_shop, is_agent_upload,
                status, risk_score, risk_category, risk_reason
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s, 0,
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s, %s
            ) RETURNING id
        """, (
            user_email, user_name, shop_name, shop_slug,
            caption, description, product_id, video_url,
            category, hashtags, location, price, promo_link, promo_link,
            agent_phone, agent_email, as_shop, (1 if is_agent else 0),
            new_status, ai_score, ai_cat, ai_reason
        ))
        new_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        _feed_cache['data'] = []
        _feed_cache['time'] = 0
        return jsonify({'success': True, 'id': new_id, 'video_url': video_url, 'status': new_status})
    except Exception as e:
        print("YOTTA UPLOAD ERROR:", e)
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

# ---------- UPLOAD 2: VIDEO URL ----------
@reels_bp.route('/api/sannlas/reels/save-url', methods=['POST'])
def save_reel_url():
    try:
        ensure_reels_table()
        d = request.get_json(silent=True) or {}
        video_url = (d.get('video_url') or d.get('url') or '').strip()
        if not video_url:
            return jsonify({'success': False, 'error': 'video_url missing'}), 400
        if 'cloudinary' in video_url.lower() or 'res.cloudinary' in video_url.lower():
            return jsonify({'success': False, 'error': 'Cloudinary blocked! Use /api/sannlas/reels/upload - YottaSrc only!'}), 400
        as_shop = (d.get('as_shop') or '').strip()
        agent_phone = (d.get('agent_phone') or '').strip()
        agent_email = (d.get('agent_email') or '').lower().strip()
        is_agent = (str(d.get('is_agent_upload')) == '1' or bool(as_shop))
        user_email = (d.get('user_email') or d.get('email') or '').lower().strip()
        if not user_email and not is_agent:
            return jsonify({'success': False, 'error': 'login first!'}), 400
        if not user_email:
            user_email = agent_email or 'agent@sannlas.store'
        if is_agent and as_shop:
            shop_slug = clean_slug(as_shop)
            shop_name = as_shop
            try:
                products_map = load_products_json()
                for p in products_map.values():
                    if clean_slug(p.get('shop_slug') or '') == shop_slug:
                        oe = (p.get('seller_email') or p.get('email') or '').lower().strip()
                        if oe:
                            user_email = oe
                        if p.get('business'):
                            shop_name = p.get('business')
                        break
            except:
                pass
            user_name = shop_name
        else:
            user_name = d.get('user_name') or (user_email.split('@')[0] if user_email else 'SANNLAS USER')
            shop_name = d.get('shop_name') or user_name or 'SANNLAS SHOP'
            shop_slug = clean_slug(d.get('shop_slug') or shop_name)
        caption = d.get('caption') or d.get('product_name') or 'New Reel 🔥'
        product_id = d.get('product_id') or ''
        category = d.get('category') or ''
        hashtags = d.get('hashtags') or ''
        location = d.get('location') or ''
        price = str(d.get('price') or '')
        promo_link = d.get('promo_link') or ''
        description = d.get('description') or caption
        # STEP 3: Filename from URL - e.g. https://.../tiktok_dirtyincome.mp4 -> tiktok_dirtyincome.mp4
        video_filename = d.get('video_filename') or video_url.split('/')[-1].split('?')[0] or ''
        # --- AI MODERATION - STEP 3: Now with video_url + filename ---
        new_status, ai_score, ai_cat, ai_reason = run_ai_moderation(
            caption, product_id, user_email,
            video_url=video_url,
            description=description,
            hashtags=hashtags,
            video_filename=video_filename,
            audio_text=d.get('audio_text') or '',
            frame_text=d.get('frame_text') or ''
        )
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO sannlas_reels (
                user_email, user_name, shop_name, shop_slug,
                caption, description, product_id, video_url, likes,
                category, hashtags, location, price, promo_link, product_link,
                agent_phone, agent_email, as_shop, is_agent_upload,
                status, risk_score, risk_category, risk_reason
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s, 0,
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s, %s
            ) RETURNING id
        """, (
            user_email, user_name, shop_name, shop_slug,
            caption, description, product_id, video_url,
            category, hashtags, location, price, promo_link, promo_link,
            agent_phone, agent_email, as_shop, (1 if is_agent else 0),
            new_status, ai_score, ai_cat, ai_reason
        ))
        new_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        _feed_cache['data'] = []
        _feed_cache['time'] = 0
        return jsonify({'success': True, 'id': new_id, 'video_url': video_url, 'status': new_status})
    except Exception as e:
        print("SAVE-URL ERROR:", e)
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

# ---------- LIKE / VIEW / SHARE / SAVE / FOLLOW ----------
@reels_bp.route('/api/sannlas/reels/like/<int:rid>', methods=['POST'])
def like_reel(rid):
    try:
        d = request.get_json(silent=True) or {}
        email = (d.get('user_email') or '').lower().strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("UPDATE sannlas_reels SET likes = likes + 1 WHERE id=%s", (rid,))
        if email:
            cur.execute("INSERT INTO sannlas_reel_interactions (reel_id, user_email, action) VALUES (%s,%s,'like')", (rid, email))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print("LIKE ERROR", e)
        return jsonify({'success': False})

@reels_bp.route('/api/sannlas/reels/view/<int:rid>', methods=['POST'])
def view_reel(rid):
    try:
        d = request.get_json(silent=True) or {}
        email = (d.get('user_email') or '').lower().strip()
        watch = float(d.get('watch_time') or 0)
        ensure_reels_table()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("UPDATE sannlas_reels SET views = views + 1 WHERE id=%s", (rid,))
        if email:
            cur.execute("INSERT INTO sannlas_reel_interactions (reel_id, user_email, action, watch_time) VALUES (%s,%s,'view',%s)", (rid, email, watch))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print("VIEW ERROR", e)
        return jsonify({'success': False})

@reels_bp.route('/api/sannlas/reels/share/<int:rid>', methods=['POST'])
def share_reel(rid):
    try:
        d = request.get_json(silent=True) or {}
        email = (d.get('user_email') or '').lower().strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("UPDATE sannlas_reels SET shares = shares + 1 WHERE id=%s", (rid,))
        if email:
            cur.execute("INSERT INTO sannlas_reel_interactions (reel_id, user_email, action) VALUES (%s,%s,'share')", (rid, email))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print("SHARE ERROR", e)
        return jsonify({'success': False})

@reels_bp.route('/api/sannlas/reels/save/<int:rid>', methods=['POST'])
def save_reel(rid):
    try:
        d = request.get_json(silent=True) or {}
        email = (d.get('user_email') or '').lower().strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("UPDATE sannlas_reels SET saves = saves + 1 WHERE id=%s", (rid,))
        if email:
            cur.execute("INSERT INTO sannlas_reel_interactions (reel_id, user_email, action) VALUES (%s,%s,'save')", (rid, email))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print("SAVE ERROR", e)
        return jsonify({'success': False})

@reels_bp.route('/api/sannlas/reels/follow', methods=['POST'])
def follow_shop():
    try:
        d = request.get_json(silent=True) or {}
        follower = (d.get('follower_email') or d.get('user_email') or '').lower().strip()
        following = (d.get('following_email') or d.get('shop_email') or '').lower().strip()
        if not follower or not following:
            return jsonify({'success': False, 'error': 'missing emails'})
        ensure_reels_table()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO sannlas_follows (follower_email, following_email) VALUES (%s,%s) ON CONFLICT DO NOTHING", (follower, following))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success': True, 'following': True})
    except Exception as e:
        print("FOLLOW ERROR", e)
        return jsonify({'success': False})

@reels_bp.route('/fix-old-reels-emails')
def fix_old_reels():
    try:
        shops_map = load_shops_map()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT id, shop_name, shop_slug, user_email FROM sannlas_reels")
        rows = cur.fetchall()
        fixed = 0
        for r in rows:
            rid, shop_name, shop_slug, user_email = r
            if user_email and '@' in str(user_email):
                continue
            slug = clean_slug(shop_slug or shop_name)
            shop_obj = shops_map.get(slug) or shops_map.get((shop_name or '').lower()) or {}
            email = (shop_obj.get('email') or shop_obj.get('owner_email') or '').lower().strip()
            if email:
                cur.execute("UPDATE sannlas_reels SET user_email=%s WHERE id=%s", (email, rid))
                fixed += 1
        conn.commit()
        cur.close()
        conn.close()
        return f"Fixed {fixed} reels with emails! Now + button will work!"
    except Exception as e:
        traceback.print_exc()
        return f"Error: {e}", 500

# ---------- MY REELS: EDIT/HIDE/PUBLISH/DELETE/TRACK ----------
@reels_bp.route('/api/sannlas/reels/<int:rid>/action', methods=['POST'])
def reel_owner_action(rid):
    try:
        ensure_reels_table()
        d = request.get_json(silent=True) or {}
        act = d.get('action'); slug = clean_slug(d.get('shop_slug') or '')
        conn = get_conn(); cur = conn.cursor()
        cur.execute("ALTER TABLE sannlas_reels ADD COLUMN IF NOT EXISTS clicks INT DEFAULT 0")
        cur.execute("ALTER TABLE sannlas_reels ADD COLUMN IF NOT EXISTS buy_clicks INT DEFAULT 0")
        cur.execute("SELECT shop_slug, shop_name, user_name FROM sannlas_reels WHERE id=%s", (rid,))
        row = cur.fetchone()
        if not row: return jsonify({'success':False,'message':'Reel not found'}),404
        if slug not in [clean_slug(row[0] or ''), clean_slug(row[1] or ''), clean_slug(row[2] or '')]:
            return jsonify({'success':False,'message':'Not your reel'}),403
        if act == 'delete':
            cur.execute("DELETE FROM sannlas_reels WHERE id=%s", (rid,))
        elif act == 'hide':
            cur.execute("UPDATE sannlas_reels SET is_hidden=1 WHERE id=%s", (rid,))
        elif act == 'publish':
            cur.execute("UPDATE sannlas_reels SET is_hidden=0, status='pending_review' WHERE id=%s", (rid,))
        elif act == 'edit':
            cur.execute("UPDATE sannlas_reels SET caption=%s, product_id=%s, status='pending_review', is_hidden=0 WHERE id=%s",
                        (d.get('caption',''), str(d.get('product_id') or ''), rid))
        else:
            return jsonify({'success':False,'message':'Bad action'}),400
        conn.commit(); cur.close(); conn.close()
        _feed_cache['data']=[]; _feed_cache['time']=0
        return jsonify({'success':True,'message':'⏳ Sent for moderation' if act in ['publish','edit'] else '✅ Done'})
    except Exception as e:
        traceback.print_exc(); return jsonify({'success':False,'message':str(e)}),500

@reels_bp.route('/api/sannlas/reels/<int:rid>/track', methods=['POST'])
def reel_click_track(rid):
    try:
        d = request.get_json(silent=True) or {}
        col = {'click':'clicks','buy':'buy_clicks'}.get(d.get('type'))
        if not col: return jsonify({'success':False}),400
        conn = get_conn(); cur = conn.cursor()
        cur.execute(f"ALTER TABLE sannlas_reels ADD COLUMN IF NOT EXISTS {col} INT DEFAULT 0")
        cur.execute(f"UPDATE sannlas_reels SET {col}=COALESCE({col},0)+1 WHERE id=%s", (rid,))
        conn.commit(); cur.close(); conn.close()
        return jsonify({'success':True})
    except Exception as e:
        return jsonify({'success':False,'message':str(e)}),500

@reels_bp.route('/api/sannlas/reels/product/<pid>')
def reels_for_product(pid):
    try:
        ensure_reels_table()
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key='products.json'")
        row = cur.fetchone(); data = row[0] if row else []
        if isinstance(data,str): data=json.loads(data)
        p = next((x for x in (data or []) if str(x.get('id'))==str(pid)), None)
        if not p or p.get('archived'):
            cur.close(); conn.close(); return jsonify({'reels':[],'archived':True})
        cur.execute("""SELECT id,caption,video_url,product_id,views,likes,shares,comments_count,shop_slug,shop_name
                       FROM sannlas_reels WHERE product_id=%s AND status='published' AND is_hidden=0 ORDER BY id DESC""",(str(pid),))
        cols=[d[0] for d in cur.description]; reels=[dict(zip(cols,r)) for r in cur.fetchall()]
        cur.close(); conn.close()
        return jsonify({'reels':reels})
    except Exception as e:
        traceback.print_exc(); return jsonify({'reels':[]})
