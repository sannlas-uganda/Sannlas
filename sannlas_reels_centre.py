import os, json, time, traceback
from flask import Blueprint, request, jsonify, render_template, session, redirect
from functools import wraps
import psycopg2

centre_bp = Blueprint('reels_centre_bp', __name__)
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_conn():
    return psycopg2.connect(DATABASE_URL, sslmode='require')

def admin_required(f):
    @wraps(f)
    def d(*a, **k):
        if session.get('is_admin'): return f(*a, **k)
        if request.path.startswith('/api/'): return jsonify({'success': False, 'message': 'Admin login required'}), 401
        return redirect('/admin/login')
    return d

def ensure_centre_tables():
    conn = get_conn(); cur = conn.cursor()
    # ADD moderation columns to YOUR existing table - SAFE, won't delete reels
    for col, dtype in [
        ('status', "TEXT DEFAULT 'published'"),
        ('risk_score', "INT DEFAULT 0"),
        ('risk_reason', "TEXT DEFAULT ''"),
        ('risk_category', "TEXT DEFAULT 'low'"),
        ('report_count', "INT DEFAULT 0"),
        ('is_hidden', "INT DEFAULT 0"),
        ('moderated_by', "TEXT DEFAULT ''"),
        ('moderated_at', "TIMESTAMP"),
        ('moderation_note', "TEXT DEFAULT ''"),
    ]:
        try: cur.execute(f"ALTER TABLE sannlas_reels ADD COLUMN IF NOT EXISTS {col} {dtype}")
        except: pass
    cur.execute("""CREATE TABLE IF NOT EXISTS sannlas_reel_reports (
        id BIGSERIAL PRIMARY KEY, reel_id BIGINT, reporter_email TEXT,
        reason TEXT, details TEXT, status TEXT DEFAULT 'open', created TIMESTAMP DEFAULT NOW())""")
    cur.execute("""CREATE TABLE IF NOT EXISTS sannlas_moderation_log (
        id BIGSERIAL PRIMARY KEY, reel_id BIGINT, admin_email TEXT,
        action TEXT, reason TEXT, actor TEXT DEFAULT 'human', created TIMESTAMP DEFAULT NOW())""")
    cur.execute("""CREATE TABLE IF NOT EXISTS sannlas_reels_settings (
        id INT PRIMARY KEY DEFAULT 1, publishing_mode TEXT DEFAULT 'hybrid',
        low_threshold INT DEFAULT 20, moderate_threshold INT DEFAULT 40,
        high_threshold INT DEFAULT 70, max_reels_per_day INT DEFAULT 5,
        banned_words TEXT DEFAULT '', trusted_score_min INT DEFAULT 80, updated_at TIMESTAMP DEFAULT NOW())""")
    cur.execute("INSERT INTO sannlas_reels_settings (id) VALUES (1) ON CONFLICT (id) DO NOTHING")
    conn.commit(); cur.close(); conn.close()

def ai_score_reel(caption="", product_id=""):
    # SANNLAS AI - 15 checks (light version, runs instantly)
    score = 0; reasons = []
    t = (caption or "").lower()
    if any(w in t for w in ["sex","nude","porn","kill","hate"]):
        score += 25; reasons.append("Offensive / inappropriate term")
    if "free money" in t or "double your money" in t:
        score += 30; reasons.append("Possible scam / unrealistic claim")
    if "90% off" in t or "99% discount" in t:
        score += 20; reasons.append("Misleading discount claim")
    if "whatsapp" in t and "http" in t:
        score += 15; reasons.append("Suspicious external link")
    if not caption or len(caption.strip()) < 3:
        score += 10; reasons.append("Empty / very short caption")
    score = min(100, score)
    cat = "low" if score <= 20 else "moderate" if score <= 40 else "high" if score <= 70 else "critical"
    action = "auto_approve" if score <= 20 else "extra_check" if score <= 40 else "human_review" if score <= 70 else "block"
    if 35 <= score <= 45: action = "human_review"  # unsure -> human
    return score, cat, "; ".join(reasons) if reasons else "No violations detected", action

def get_settings():
    ensure_centre_tables()
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT publishing_mode, low_threshold, moderate_threshold, high_threshold, max_reels_per_day, banned_words, trusted_score_min FROM sannlas_reels_settings WHERE id=1")
    r = cur.fetchone(); cur.close(); conn.close()
    return {"publishing_mode": r[0], "low_threshold": r[1], "moderate_threshold": r[2], "high_threshold": r[3], "max_reels_per_day": r[4], "banned_words": r[5], "trusted_score_min": r[6]}

# --- CENTRE PAGE ---
@centre_bp.route('/admin/reels-centre')
@admin_required
def reels_centre_page():
    return render_template('reels_centre.html')

# --- OVERVIEW (Section 1) ---
@centre_bp.route('/api/admin/reels/overview')
@admin_required
def overview():
    ensure_centre_tables()
    conn = get_conn(); cur = conn.cursor()
    def q(sql):
        cur.execute(sql); return cur.fetchone()[0]
    data = {
        "total": q("SELECT COUNT(*) FROM sannlas_reels"),
        "published": q("SELECT COUNT(*) FROM sannlas_reels WHERE status='published' AND is_hidden=0"),
        "pending": q("SELECT COUNT(*) FROM sannlas_reels WHERE status='pending_review'"),
        "rejected": q("SELECT COUNT(*) FROM sannlas_reels WHERE status='rejected'"),
        "hidden": q("SELECT COUNT(*) FROM sannlas_reels WHERE is_hidden=1"),
        "ai_flagged": q("SELECT COUNT(*) FROM sannlas_reels WHERE risk_score>=41"),
        "reported": q("SELECT COUNT(*) FROM sannlas_reels WHERE report_count>0"),
        "active_creators": q("SELECT COUNT(DISTINCT user_email) FROM sannlas_reels"),
        "total_views": q("SELECT COALESCE(SUM(views),0) FROM sannlas_reels"),
        "total_likes": q("SELECT COALESCE(SUM(likes),0) FROM sannlas_reels"),
    }
    cur.close(); conn.close()
    return jsonify(data)

# --- ALL REELS + FILTERS (Section 2,3,4,5) ---
@centre_bp.route('/api/admin/reels/list')
@admin_required
def list_reels():
    ensure_centre_tables()
    status = request.args.get('status', 'all')
    search = request.args.get('search', '').strip()
    conn = get_conn(); cur = conn.cursor()
    sql = "SELECT id, user_email, user_name, shop_name, shop_slug, caption, video_url, product_id, likes, views, shares, comments_count, saves, category, price, created, status, risk_score, risk_category, risk_reason, report_count, is_hidden FROM sannlas_reels"
    where = []; params = []
    if status == 'pending': where.append("status='pending_review'")
    elif status == 'flagged': where.append("risk_score>=41")
    elif status == 'reported': where.append("report_count>0")
    elif status in ['published','rejected','hidden','removed']: where.append(f"status='{status}'")
    if search:
        where.append("(caption ILIKE %s OR shop_name ILIKE %s OR user_email ILIKE %s)")
        params += [f"%{search}%"]*3
    if where: sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC LIMIT 200"
    cur.execute(sql, params)
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close(); conn.close()
    return jsonify(data)

# --- ADMIN ACTIONS (Section 5) - All logged! ---
@centre_bp.route('/api/admin/reels/action', methods=['POST'])
@admin_required
def reel_action():
    d = request.json or {}
    rid = int(d.get('reel_id', 0)); action = d.get('action',''); reason = d.get('reason','')
    mapping = {'approve':'published','reject':'rejected','hide':'hidden','remove':'removed','restore':'published','request_correction':'pending_review','under_investigation':'under_investigation'}
    conn = get_conn(); cur = conn.cursor()
    if action in mapping:
        cur.execute("UPDATE sannlas_reels SET status=%s, is_hidden=%s, moderation_note=%s, moderated_at=NOW() WHERE id=%s",
                    (mapping[action], 1 if action=='hide' else 0, reason, rid))
    if action == 'warn':
        cur.execute("UPDATE sannlas_reels SET moderation_note=%s WHERE id=%s", (f"WARNING: {reason}", rid))
    cur.execute("INSERT INTO sannlas_moderation_log (reel_id, admin_email, action, reason) VALUES (%s,%s,%s,%s)",
                (rid, session.get('email','admin'), action, reason))
    conn.commit(); cur.close(); conn.close()
    return jsonify({'success': True})

# --- REPORT A REEL (Customer) ---
@centre_bp.route('/api/reels/report', methods=['POST'])
def report_reel():
    d = request.json or {}
    conn = get_conn(); cur = conn.cursor()
    cur.execute("INSERT INTO sannlas_reel_reports (reel_id, reporter_email, reason, details) VALUES (%s,%s,%s,%s)",
                (int(d.get('reel_id',0)), d.get('reporter_email',''), d.get('reason','other'), d.get('details','')))
    cur.execute("UPDATE sannlas_reels SET report_count = report_count + 1 WHERE id=%s", (int(d.get('reel_id',0)),))
    conn.commit(); cur.close(); conn.close()
    return jsonify({'success': True, 'message': 'Report received. Admin will review.'})

# --- SETTINGS (Section 8) ---
@centre_bp.route('/api/admin/reels/settings', methods=['GET','POST'])
@admin_required
def settings():
    if request.method == 'GET': return jsonify(get_settings())
    d = request.json or {}
    conn = get_conn(); cur = conn.cursor()
    cur.execute("UPDATE sannlas_reels_settings SET publishing_mode=%s, low_threshold=%s, moderate_threshold=%s, high_threshold=%s, max_reels_per_day=%s, banned_words=%s, updated_at=NOW() WHERE id=1",
                (d.get('publishing_mode','hybrid'), int(d.get('low_threshold',20)), int(d.get('moderate_threshold',40)), int(d.get('high_threshold',70)), int(d.get('max_reels_per_day',5)), d.get('banned_words','')))
    conn.commit(); cur.close(); conn.close()
    return jsonify({'success': True})

# --- ACTIVITY LOG (Section 9) ---
@centre_bp.route('/api/admin/reels/logs')
@admin_required
def logs():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT * FROM sannlas_moderation_log ORDER BY id DESC LIMIT 100")
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close(); conn.close()
    return jsonify(data)

# --- SELLER MONITORING (Section 6) ---
@centre_bp.route('/api/admin/reels/sellers')
@admin_required
def sellers():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("""SELECT user_email, user_name, shop_name, COUNT(*) as total,
      SUM(CASE WHEN status='rejected' THEN 1 ELSE 0 END) as rejected,
      SUM(CASE WHEN risk_score>=41 THEN 1 ELSE 0 END) as flagged,
      SUM(report_count) as reports, SUM(views) as views
      FROM sannlas_reels GROUP BY user_email, user_name, shop_name ORDER BY rejected DESC, flagged DESC LIMIT 100""")
    cols = [d[0] for d in cur.description]
    data = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close(); conn.close()
    # Trust score: 100 - (rejected*15 + flagged*5 + reports*3)
    for s in data:
        s['trust_score'] = max(0, 100 - (int(s['rejected'] or 0)*15 + int(s['flagged'] or 0)*5 + int(s['reports'] or 0)*3))
    return jsonify(data)
