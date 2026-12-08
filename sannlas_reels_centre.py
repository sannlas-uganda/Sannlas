# ============================================================
# SANNLAS REELS CENTRE - CLEAN VERSION
# AI Moderation + Admin Control + Reports + Appeals + Trust
# ============================================================
import os, json, time, traceback
from flask import Blueprint, request, jsonify, render_template, session, redirect
from functools import wraps
import psycopg2

centre_bp = Blueprint('reels_centre_bp', __name__)
DATABASE_URL = os.environ.get('DATABASE_URL')

# --- SPEED CACHE - stops DB being hit every click ---
_cache = {'overview': {'data': None, 'time': 0}, 'settings': {'data': None, 'time': 0}}

def get_conn():
    return psycopg2.connect(DATABASE_URL, sslmode='require')

# ---------- ADMIN CHECK ----------
def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get('is_admin'):
            return f(*args, **kwargs)
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Admin login required'}), 401
        return redirect('/admin/login')
    return wrapper

# ---------- CREATE TABLES ----------
def ensure_centre_tables():
    conn = get_conn()
    cur = conn.cursor()

    # Add AI columns to sannlas_reels if missing
    reel_columns = [
        ('status', "TEXT DEFAULT 'published'"),
        ('risk_score', 'INT DEFAULT 0'),
        ('risk_reason', "TEXT DEFAULT ''"),
        ('risk_category', "TEXT DEFAULT 'low'"),
        ('report_count', 'INT DEFAULT 0'),
        ('is_hidden', 'INT DEFAULT 0'),
        ('moderated_by', "TEXT DEFAULT ''"),
        ('moderated_at', 'TIMESTAMP'),
        ('moderation_note', "TEXT DEFAULT ''"),
        ('ai_confidence', 'INT DEFAULT 85'),
        ('appeal_status', "TEXT DEFAULT ''"),
        ('appeal_reason', "TEXT DEFAULT ''"),
    ]
    for col, dtype in reel_columns:
        try:
            cur.execute(f"ALTER TABLE sannlas_reels ADD COLUMN IF NOT EXISTS {col} {dtype}")
        except Exception:
            pass

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_reel_reports (
            id BIGSERIAL PRIMARY KEY,
            reel_id BIGINT,
            reporter_email TEXT,
            reason TEXT,
            details TEXT,
            status TEXT DEFAULT 'open',
            created TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_moderation_log (
            id BIGSERIAL PRIMARY KEY,
            reel_id BIGINT,
            admin_email TEXT,
            action TEXT,
            reason TEXT,
            actor TEXT DEFAULT 'human',
            created TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_reels_settings (
            id INT PRIMARY KEY DEFAULT 1,
            publishing_mode TEXT DEFAULT 'hybrid',
            low_threshold INT DEFAULT 20,
            moderate_threshold INT DEFAULT 40,
            high_threshold INT DEFAULT 70,
            max_reels_per_day INT DEFAULT 5,
            banned_words TEXT DEFAULT '',
            trusted_score_min INT DEFAULT 80,
            updated_at TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("INSERT INTO sannlas_reels_settings (id) VALUES (1) ON CONFLICT (id) DO NOTHING")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_reel_appeals (
            id BIGSERIAL PRIMARY KEY,
            reel_id BIGINT,
            seller_email TEXT,
            reason TEXT,
            evidence TEXT,
            status TEXT DEFAULT 'pending',
            admin_decision TEXT DEFAULT '',
            created TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_reel_notifications (
            id BIGSERIAL PRIMARY KEY,
            user_email TEXT,
            type TEXT,
            message TEXT,
            reel_id BIGINT,
            is_read INT DEFAULT 0,
            created TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sannlas_seller_restrictions (
            id BIGSERIAL PRIMARY KEY,
            seller_email TEXT UNIQUE,
            status TEXT DEFAULT 'active',
            reason TEXT,
            until TIMESTAMP,
            created TIMESTAMP DEFAULT NOW()
        )
    """)
        # --- SPEED INDEXES - makes COUNT + LIST 10x faster ---
    try:
        cur.execute("CREATE INDEX IF NOT EXISTS idx_reels_status ON sannlas_reels(status)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_reels_risk ON sannlas_reels(risk_score)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_reels_hidden ON sannlas_reels(is_hidden)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_reels_user ON sannlas_reels(user_email)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_reels_report ON sannlas_reels(report_count)")
    except Exception:
        pass

    conn.commit()
    cur.close()
    conn.close()

# --- RUN ONCE AT STARTUP ONLY, NOT ON EVERY CLICK ---
try:
    ensure_centre_tables()
    print("✅ Centre tables + indexes ready")
except Exception as e:
    print("Centre tables startup skip:", e)

# ============================================================
# SECTION 3: SANNLAS AI
# Returns 6 values: score, category, reason, action, confidence, checks
# ============================================================
def ai_score_reel(caption="", product_id="", video_url="", seller_email=""):
    score = 0
    reasons = []
    checks = []
    t = (caption or "").lower()

    # A1-A4: Inappropriate
    if any(w in t for w in ["sex", "nude", "porn", "xxx"]):
        score += 30
        reasons.append("A1: Sexually explicit term")
        checks.append("A1 FAIL")
    if any(w in t for w in ["kill", "murder", "blood", "violence"]):
        score += 25
        reasons.append("A2: Violent content")
        checks.append("A2 FAIL")
    if any(w in t for w in ["hate", "racist", "tribal hate"]):
        score += 25
        reasons.append("A3: Hate speech")
        checks.append("A3 FAIL")
    if any(w in t for w in ["fuck", "shit", "bitch", "damn"]):
        score += 15
        reasons.append("A4: Offensive language")
        checks.append("A4 FAIL")

    # B5-B11: Product / Ads
    if not product_id:
        score += 5
        reasons.append("B5: No product linked")
        checks.append("B5 WARN")
    if "free money" in t or "double your money" in t or "get rich quick" in t:
        score += 30
        reasons.append("B6: Possible scam")
        checks.append("B6 FAIL")
    if "original" in t and "replica" in t:
        score += 20
        reasons.append("B7: Counterfeit claim")
        checks.append("B7 FAIL")
    if "download movie" in t or "full movie" in t:
        score += 20
        reasons.append("B8: Copyright risk")
        checks.append("B8 FAIL")
    if "90% off" in t or "99% discount" in t or "100% free" in t:
        score += 20
        reasons.append("B11: Misleading discount")
        checks.append("B11 FAIL")
    if any(w in t for w in ["gun", "drug", "weed", "alcohol for kids"]):
        score += 25
        reasons.append("B10: Prohibited product")
        checks.append("B10 FAIL")

    # C12-C15: Security / Quality
    if "whatsapp" in t and "http" in t:
        score += 15
        reasons.append("C12: Suspicious external link")
        checks.append("C12 FAIL")
    if "call me" in t and "0" in t:
        score += 10
        reasons.append("C12: Phone in caption - possible off-platform")
        checks.append("C12 WARN")
    if not caption or len(caption.strip()) < 3:
        score += 10
        reasons.append("C13: Empty caption - poor quality")
        checks.append("C13 FAIL")
    if caption and len(caption) > 0 and len(set(caption.split())) < 3:
        score += 10
        reasons.append("C14: Spam / repetitive")
        checks.append("C14 FAIL")
    if "my nin is" in t or "my password" in t or "my pin" in t:
        score += 25
        reasons.append("C15: Private info exposed")
        checks.append("C15 FAIL")

    score = min(100, score)

    if score <= 20:
        cat = "low"
    elif score <= 40:
        cat = "moderate"
    elif score <= 70:
        cat = "high"
    else:
        cat = "critical"

    if score <= 20:
        action = "auto_approve"
    elif score <= 40:
        action = "extra_check"
    elif score <= 70:
        action = "human_review"
    else:
        action = "block"

    # Uncertain zone -> Human must review, AI does NOT decide alone
    if 35 <= score <= 45:
        action = "human_review"

    if score >= 70 or score <= 10:
        conf = 92
    elif score >= 40:
        conf = 78
    else:
        conf = 85

    reason_text = "; ".join(reasons) if reasons else "No violations detected - 15 checks passed"
    return score, cat, reason_text, action, conf, checks

# ---------- SETTINGS ----------
def get_settings():
    # Use cache - no DB hit if loaded in last 60 sec
    now = time.time()
    if _cache['settings']['data'] and (now - _cache['settings']['time'] < 60):
        return _cache['settings']['data']
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT publishing_mode, low_threshold, moderate_threshold,
                   high_threshold, max_reels_per_day, banned_words, trusted_score_min
            FROM sannlas_reels_settings WHERE id = 1
        """)
        r = cur.fetchone()
        cur.close()
        conn.close()
        if not r:
            return {"publishing_mode": "hybrid", "low_threshold": 20, "moderate_threshold": 40, "high_threshold": 70, "max_reels_per_day": 5, "banned_words": "", "trusted_score_min": 80}
        data = {
            "publishing_mode": r[0],
            "low_threshold": r[1],
            "moderate_threshold": r[2],
            "high_threshold": r[3],
            "max_reels_per_day": r[4],
            "banned_words": r[5],
            "trusted_score_min": r[6],
        }
        _cache['settings'] = {'data': data, 'time': now}
        return data
    except Exception as e:
        print("get_settings fallback:", e)
        return {"publishing_mode": "hybrid", "low_threshold": 20, "moderate_threshold": 40, "high_threshold": 70, "max_reels_per_day": 5, "banned_words": "", "trusted_score_min": 80}

def notify(user_email, typ, msg, reel_id=0):
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO sannlas_reel_notifications (user_email, type, message, reel_id)
            VALUES (%s, %s, %s, %s)
        """, (user_email, typ, msg, reel_id))
        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass

def get_trust(email):
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*),
                   SUM(CASE WHEN status='rejected' THEN 1 ELSE 0 END),
                   SUM(CASE WHEN risk_score >= 41 THEN 1 ELSE 0 END),
                   SUM(report_count)
            FROM sannlas_reels WHERE user_email = %s
        """, (email,))
        total, rej, flag, rep = cur.fetchone()
        cur.close()
        conn.close()
        total = total or 0
        rej = rej or 0
        flag = flag or 0
        rep = rep or 0
        score = max(0, 100 - (rej * 15 + flag * 5 + rep * 3))
        level = "Trusted" if score >= 80 else "New / Watch" if score >= 50 else "High Risk"
        return {"email": email, "total": total, "rejected": rej, "flagged": flag, "reports": rep, "trust_score": score, "level": level}
    except Exception:
        return {"trust_score": 100, "level": "Trusted"}

# ============================================================
# CENTRE PAGE - Will NOT crash if template missing
# ============================================================
@centre_bp.route('/admin/reels-centre')
@admin_required
def reels_centre_page():
    try:
        return render_template('reels_centre.html')
    except Exception:
        # Fallback - shows a working page instead of 500 error
        return """
        <html><body style="font-family:Arial;background:#0f0f0f;color:#fff;text-align:center;padding:40px">
        <h1>🎬 REELS CENTRE IS LIVE!</h1>
        <p>Backend works! Now create <b>templates/reels_centre.html</b> for the full 9-tab Centre.</p>
        <p><a href="/api/admin/reels/overview" style="color:#FFCC02">Check Overview API →</a></p>
        <p><a href="/admin" style="color:#fff">← Back to Admin</a></p>
        </body></html>
        """

# ---------- OVERVIEW ----------
@centre_bp.route('/api/admin/reels/overview')
@admin_required
def overview():
    # Cached 30 sec - 10 clicks = 1 DB hit
    now = time.time()
    if _cache['overview']['data'] and (now - _cache['overview']['time'] < 30):
        return jsonify(_cache['overview']['data'])
    conn = get_conn()
    cur = conn.cursor()
    # 1 QUERY does all 11 counts - was 12 queries before!
    cur.execute("""
        SELECT COUNT(*),
          SUM(CASE WHEN status='published' AND is_hidden=0 THEN 1 ELSE 0 END),
          SUM(CASE WHEN status='pending_review' THEN 1 ELSE 0 END),
          SUM(CASE WHEN status='rejected' THEN 1 ELSE 0 END),
          SUM(CASE WHEN is_hidden=1 THEN 1 ELSE 0 END),
          SUM(CASE WHEN risk_score >= 41 THEN 1 ELSE 0 END),
          SUM(CASE WHEN report_count > 0 THEN 1 ELSE 0 END),
          COUNT(DISTINCT user_email),
          COALESCE(SUM(views),0),
          COALESCE(SUM(likes),0),
          COALESCE(SUM(shares),0)
        FROM sannlas_reels
    """)
    r = cur.fetchone()
    cur.execute("SELECT COUNT(*) FROM sannlas_reel_appeals WHERE status='pending'")
    appeals = cur.fetchone()[0]
    cur.close()
    conn.close()
    data = {
        "total": r[0] or 0, "published": r[1] or 0, "pending": r[2] or 0,
        "rejected": r[3] or 0, "hidden": r[4] or 0, "ai_flagged": r[5] or 0,
        "reported": r[6] or 0, "active_creators": r[7] or 0,
        "total_views": r[8] or 0, "total_likes": r[9] or 0, "total_shares": r[10] or 0,
        "appeals_pending": appeals or 0,
    }
    _cache['overview'] = {'data': data, 'time': now}
    return jsonify(data)

# ---------- LIST REELS ----------
@centre_bp.route('/api/admin/reels/list')
@admin_required
def list_reels():
    status = request.args.get('status', 'all')
    search = request.args.get('search', '').strip()
    conn = get_conn()
    cur = conn.cursor()

    sql = """
        SELECT id, user_email, user_name, shop_name, shop_slug, caption,
               video_url, product_id, likes, views, shares, comments_count,
               saves, category, price, created, status, risk_score,
               risk_category, risk_reason, report_count, is_hidden, ai_confidence
        FROM sannlas_reels
    """
    where = []
    params = []
    if status == 'pending':
        where.append("status='pending_review'")
    elif status == 'flagged':
        where.append("risk_score >= 41")
    elif status == 'reported':
        where.append("report_count > 0")
    elif status in ['published', 'rejected', 'hidden', 'removed', 'under_investigation']:
        where.append(f"status='{status}'")
    if search:
        where.append("(caption ILIKE %s OR shop_name ILIKE %s OR user_email ILIKE %s)")
        params += [f"%{search}%"] * 3
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC LIMIT 50"

    cur.execute(sql, params)
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(data)

# ---------- ADMIN ACTION (8 actions) ----------
@centre_bp.route('/api/admin/reels/action', methods=['POST'])
@admin_required
def reel_action():
    d = request.json or {}
    rid = int(d.get('reel_id', 0))
    action = d.get('action', '')
    reason = d.get('reason', '')

    mapping = {
        'approve': 'published',
        'reject': 'rejected',
        'hide': 'hidden',
        'remove': 'removed',
        'restore': 'published',
        'request_correction': 'pending_review',
        'under_investigation': 'under_investigation',
    }

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT user_email, caption FROM sannlas_reels WHERE id=%s", (rid,))
    row = cur.fetchone()
    seller = row[0] if row else ''

    if action in mapping:
        cur.execute("""
            UPDATE sannlas_reels
            SET status=%s, is_hidden=%s, moderation_note=%s, moderated_at=NOW()
            WHERE id=%s
        """, (mapping[action], 1 if action == 'hide' else 0, reason, rid))

    if action == 'warn':
        cur.execute("UPDATE sannlas_reels SET moderation_note=%s WHERE id=%s", (f"WARNING: {reason}", rid))

    if action == 'suspend_seller' and seller:
        cur.execute("""
            INSERT INTO sannlas_seller_restrictions (seller_email, status, reason)
            VALUES (%s, 'suspended', %s)
            ON CONFLICT (seller_email) DO UPDATE SET status='suspended', reason=EXCLUDED.reason
        """, (seller, reason))

    cur.execute("""
        INSERT INTO sannlas_moderation_log (reel_id, admin_email, action, reason)
        VALUES (%s, %s, %s, %s)
    """, (rid, session.get('email', 'admin'), action, reason))

    conn.commit()
    cur.close()
    conn.close()

    # Clear cache so Overview shows new numbers instantly
    _cache['overview'] = {'data': None, 'time': 0}

    msgs = {
        'approve': '✅ Your Reel was APPROVED and is now live!',
        'reject': f'❌ Your Reel was REJECTED: {reason}',
        'hide': '👁️ Your Reel was HIDDEN for review',
        'remove': '🗑️ Your Reel was REMOVED: ' + reason,
        'warn': f'⚠️ WARNING: {reason}',
        'request_correction': f'✏️ Please CORRECT your Reel: {reason}',
        'suspend_seller': '🚫 Your account is SUSPENDED: ' + reason,
        'restore': '✅ Your Reel was RESTORED!',
    }
    if seller and action in msgs:
        notify(seller, action, msgs[action], rid)
    return jsonify({'success': True})

# ---------- CUSTOMER REPORT ----------
@centre_bp.route('/api/reels/report', methods=['POST'])
def report_reel():
    d = request.json or {}
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO sannlas_reel_reports (reel_id, reporter_email, reason, details)
        VALUES (%s, %s, %s, %s)
    """, (int(d.get('reel_id', 0)), d.get('reporter_email', ''), d.get('reason', 'other'), d.get('details', '')))
    cur.execute("UPDATE sannlas_reels SET report_count = report_count + 1 WHERE id=%s", (int(d.get('reel_id', 0)),))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'success': True, 'message': 'Report received. Admin will review.'})

@centre_bp.route('/api/admin/reels/reports')
@admin_required
def reports_list():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT r.*, s.caption, s.shop_name, s.video_url
        FROM sannlas_reel_reports r
        LEFT JOIN sannlas_reels s ON s.id = r.reel_id
        ORDER BY r.id DESC LIMIT 100
    """)
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, x)) for x in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(data)

# ---------- SELLER MONITORING ----------
@centre_bp.route('/api/admin/reels/sellers')
@admin_required
def sellers():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT user_email, user_name, shop_name, COUNT(*) as total,
               SUM(CASE WHEN status='rejected' THEN 1 ELSE 0 END) as rejected,
               SUM(CASE WHEN risk_score >= 41 THEN 1 ELSE 0 END) as flagged,
               SUM(report_count) as reports,
               SUM(views) as views
        FROM sannlas_reels
        GROUP BY user_email, user_name, shop_name
        ORDER BY rejected DESC, flagged DESC LIMIT 100
    """)
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    conn.close()
    for s in data:
        s['trust_score'] = max(0, 100 - (int(s['rejected'] or 0) * 15 + int(s['flagged'] or 0) * 5 + int(s['reports'] or 0) * 3))
    return jsonify(data)

# ---------- SETTINGS ----------
@centre_bp.route('/api/admin/reels/settings', methods=['GET', 'POST'])
@admin_required
def settings():
    if request.method == 'GET':
        return jsonify(get_settings())
    d = request.json or {}
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE sannlas_reels_settings
        SET publishing_mode=%s, low_threshold=%s, moderate_threshold=%s,
            high_threshold=%s, max_reels_per_day=%s, banned_words=%s, updated_at=NOW()
        WHERE id=1
    """, (
        d.get('publishing_mode', 'hybrid'),
        int(d.get('low_threshold', 20)),
        int(d.get('moderate_threshold', 40)),
        int(d.get('high_threshold', 70)),
        int(d.get('max_reels_per_day', 5)),
        d.get('banned_words', ''),
    ))
    conn.commit()
    cur.close()
    conn.close()
    _cache['settings'] = {'data': None, 'time': 0}
    _cache['overview'] = {'data': None, 'time': 0}
    return jsonify({'success': True})

# ---------- ACTIVITY LOG ----------
@centre_bp.route('/api/admin/reels/logs')
@admin_required
def logs():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM sannlas_moderation_log ORDER BY id DESC LIMIT 100")
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(data)

# ---------- APPEALS ----------
@centre_bp.route('/api/reels/appeal', methods=['POST'])
def appeal():
    d = request.json or {}
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO sannlas_reel_appeals (reel_id, seller_email, reason, evidence)
        VALUES (%s, %s, %s, %s)
    """, (int(d.get('reel_id', 0)), d.get('seller_email', ''), d.get('reason', ''), d.get('evidence', '')))
    cur.execute("""
        UPDATE sannlas_reels SET appeal_status='pending', appeal_reason=%s WHERE id=%s
    """, (d.get('reason', ''), int(d.get('reel_id', 0))))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'success': True, 'message': 'Appeal submitted. Admin will review.'})

@centre_bp.route('/api/admin/reels/appeals')
@admin_required
def appeals_list():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM sannlas_reel_appeals ORDER BY id DESC LIMIT 100")
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(data)

@centre_bp.route('/api/admin/reels/appeals/action', methods=['POST'])
@admin_required
def appeal_action():
    d = request.json or {}
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE sannlas_reel_appeals SET status=%s, admin_decision=%s WHERE id=%s
    """, (d.get('decision', 'approved'), d.get('reason', ''), int(d.get('appeal_id', 0))))
    if d.get('decision') == 'approved':
        cur.execute("""
            UPDATE sannlas_reels SET status='published', is_hidden=0
            WHERE id = (SELECT reel_id FROM sannlas_reel_appeals WHERE id=%s)
        """, (int(d.get('appeal_id', 0)),))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'success': True})
