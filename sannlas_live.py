from flask import Blueprint, request, jsonify, render_template_string
import os, json, time, random, hashlib, hmac, base64, struct
from datetime import datetime

live_bp = Blueprint('live_bp', __name__)

# ===== LIVEKIT CONFIG - From Render Env =====
LIVEKIT_URL = os.environ.get('LIVEKIT_URL', '')
LIVEKIT_API_KEY = os.environ.get('LIVEKIT_API_KEY', '')
LIVEKIT_API_SECRET = os.environ.get('LIVEKIT_API_SECRET', '')

# ===== NEON DB - SAME AS BEFORE =====
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

def get_conn():
    if not DATABASE_URL: raise Exception("No DATABASE_URL")
    try:
        import psycopg
        return psycopg.connect(DATABASE_URL, sslmode='require', connect_timeout=10)
    except:
        import psycopg2
        return psycopg2.connect(DATABASE_URL, sslmode='require', connect_timeout=10)

def ensure_tables():
    if not DATABASE_URL: return
    try:
        conn = get_conn(); cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB NOT NULL);")
        conn.commit(); cur.close(); conn.close()
    except: pass

def load_db(file, default):
    try:
        if DATABASE_URL:
            ensure_tables(); conn = get_conn()
            try:
                from psycopg.rows import dict_row
                cur = conn.cursor(row_factory=dict_row)
                cur.execute("SELECT data FROM kv_store WHERE key=%s", (file,))
                row = cur.fetchone(); cur.close(); conn.close()
                if not row: return default
                d=row['data']; return d if not isinstance(d,str) else json.loads(d)
            except:
                import psycopg2.extras
                cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
                cur.execute("SELECT data FROM kv_store WHERE key=%s", (file,))
                row = cur.fetchone(); cur.close(); conn.close()
                if not row: return default
                d=row['data']
                if isinstance(d,str):
                    try: d=json.loads(d)
                    except: pass
                return d
    except: return default

def save_db(file, data):
    if DATABASE_URL:
        try:
            ensure_tables(); conn = get_conn(); cur = conn.cursor()
            try:
                from psycopg.types.json import Jsonb
                cur.execute("INSERT INTO kv_store (key, data) VALUES (%s, %s) ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data", (file, Jsonb(data)))
            except ImportError:
                cur.execute("INSERT INTO kv_store (key, data) VALUES (%s, %s) ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data", (file, json.dumps(data)))
            conn.commit(); cur.close(); conn.close(); return
        except Exception as e: print("SAVE ERROR", e)
    os.makedirs('data', exist_ok=True)
    json.dump(data, open(f'data/{file}','w'), indent=2)

def get_lives(): return load_db('live_streams.json', [])
def save_lives(d): save_db('live_streams.json', d)
def get_live_comments(): return load_db('live_comments.json', [])
def save_live_comments(d): save_db('live_comments.json', d)

# ===== LIVEKIT TOKEN - No pip needed! Pure Python JWT =====
def create_livekit_token(room_name, identity, name, is_publisher):
    if not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:
        return None
    # JWT header
    header = {"alg": "HS256", "typ": "JWT"}
    # LiveKit VideoGrant
    grant = {"room": room_name, "roomJoin": True, "canPublish": is_publisher, "canSubscribe": True, "canPublishData": True}
    payload = {
        "iss": LIVEKIT_API_KEY,
        "sub": identity,
        "name": name,
        "jti": f"{identity}-{int(time.time())}",
        "iat": int(time.time()),
        "exp": int(time.time()) + 3600*4, # 4 hours
        "video": grant
    }
    def b64(d):
        return base64.urlsafe_b64encode(json.dumps(d, separators=(',',':')).encode()).decode().rstrip('=')
    msg = f"{b64(header)}.{b64(payload)}"
    sig = hmac.new(LIVEKIT_API_SECRET.encode(), msg.encode(), hashlib.sha256).digest()
    sig_b64 = base64.urlsafe_b64encode(sig).decode().rstrip('=')
    return f"{msg}.{sig_b64}"

# ===== AI MODERATION - REUSE REELS DETECTOR =====
def check_live_text(text):
    try:
        from sannlas_detector import detect_all
        # detect_all returns (risk, category, reason, action...)
        r = detect_all(text or '', '', '')
        # If detector says block -> block
        if isinstance(r, dict):
            if r.get('action') == 'block' or r.get('risk',0) >= 71:
                return False, r.get('reason','Blocked')
        elif isinstance(r, (list, tuple)) and len(r) >= 4:
            if r[3] == 'block' or r[0] >= 71:
                return False, str(r[2])
    except Exception as e:
        print("Live AI check fail:", e)
    return True, "OK"

# ===== API: GO LIVE - REAL =====
@live_bp.route('/api/live/start', methods=['POST'])
def start_live():
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').lower().strip()
        title = (data.get('title') or 'Live Selling').strip()
        description = (data.get('description') or '').strip()
        category = data.get('category') or 'All Products'
        live_type = data.get('type') or 'shopping' # shopping / social / tv
        phone = data.get('phone') or ''
        if live_type=='tv' and (data.get('tv_code') or '')!=os.environ.get('SANNLAS_TV_CODE','__none__'):
            return jsonify({"success": False, "message": "🔒 Sannlas TV locked. Wrong passcode."}), 403
        user_name = data.get('name') or 'Seller'
        if not email or not title:
            return jsonify({"success": False, "message": "Login + Title required"}), 400
        # AI CHECK TITLE - Reuse reels detector!
        ok, reason = check_live_text(title + " " + description)
        if not ok:
            return jsonify({"success": False, "message": f"🚫 Title blocked: {reason}"}), 400
        # ONE LIVE PER SELLER - End old ones
        lives = get_lives()
        for l in lives:
            if l.get('owner_email','').lower() == email and l.get('status') == 'LIVE':
                l['status'] = 'ENDED'
        room = f"sannlas-{int(time.time())}-{random.randint(1000,9999)}"
        live = {
            "id": f"LIVE-{random.randint(10000,99999)}",
            "room": room,
            "type": live_type,
            "owner_email": email,
            "owner_name": user_name,
            "title": title,
            "description": description,
            "category": category,
            "phone": phone,
            "status": "LIVE",
            "viewers": 0,
            "peak_viewers": 0,
            "likes": 0,
            "products": [],
            "comments_count": 0,
            "created_at": datetime.now().isoformat(),
            "timestamp": int(time.time()),
            "last_seen": int(time.time()),
            "viewer_ids": [], # Real viewer emails - NO FAKE!
        }
        lives.insert(0, live)
        save_lives(lives)
        # Publisher token for broadcaster
        token = create_livekit_token(room, f"host-{email}", user_name, True)
        return jsonify({"success": True, "live": live, "livekit_url": LIVEKIT_URL, "token": token, "share_link": f"https://sannlas.store/live/{live['id']}"})
    except Exception as e:
        import traceback; traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500

# ===== API: JOIN LIVE - GET VIEWER TOKEN =====
@live_bp.route('/api/live/join/<live_id>', methods=['POST'])
def join_live(live_id):
    try:
        data = request.get_json() or {}
        email = (data.get('email') or f"guest-{random.randint(1000,9999)}").lower()
        name = data.get('name') or 'Viewer'
        lives = get_lives()
        live = next((l for l in lives if l.get('id')==live_id), None)
        if not live or live.get('status') != 'LIVE':
            return jsonify({"success": False, "message": "Live ended"}), 404
        # Add viewer if new
        vids = live.get('viewer_ids', [])
        if email not in vids:
            vids.append(email)
            live['viewer_ids'] = vids
            live['viewers'] = len(vids)
            if live['viewers'] > live.get('peak_viewers',0):
                live['peak_viewers'] = live['viewers']
            save_lives(lives)
        token = create_livekit_token(live['room'], f"viewer-{email}-{int(time.time())}", name, False)
        # Get comments
        all_c = get_live_comments()
        comments = [c for c in all_c if c.get('live_id')==live_id][-30:]
        return jsonify({"success": True, "live": live, "livekit_url": LIVEKIT_URL, "token": token, "comments": comments})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@live_bp.route('/api/live/heartbeat/<live_id>', methods=['POST'])
def heartbeat_live(live_id):
    lives = get_lives()
    for l in lives:
        if l.get('id')==live_id and l.get('status')=='LIVE':
            l['last_seen']=int(time.time())
    save_lives(lives)
    return jsonify({"success": True})

# ===== API: LEAVE LIVE =====
@live_bp.route('/api/live/leave/<live_id>', methods=['POST'])
def leave_live(live_id):
    data = request.get_json() or {}
    email = (data.get('email') or '').lower()
    lives = get_lives()
    for l in lives:
        if l.get('id')==live_id:
            vids = [v for v in l.get('viewer_ids',[]) if v != email]
            l['viewer_ids'] = vids
            l['viewers'] = len(vids)
    save_lives(lives)
    return jsonify({"success": True})

# ===== API: GET ACTIVE =====
@live_bp.route('/api/live/all', methods=['GET'])
@live_bp.route('/api/live/active', methods=['GET'])
def get_active_lives():
    cat = request.args.get('category','').lower()
    ltype = request.args.get('type','').lower()
    lives = get_lives()
    now = int(time.time())
    active = [l for l in lives if l.get('status')=='LIVE' and now - l.get('last_seen',0) < 90]
    if cat and cat!='all':
        active = [l for l in active if cat in l.get('category','').lower() or cat in l.get('title','').lower()]
    if ltype:
        active = [l for l in active if l.get('type','shopping')==ltype]
    # Remove viewer_ids from public - privacy!
    out=[]
    for l in active:
        c=dict(l); c.pop('viewer_ids',None); out.append(c)
    out.sort(key=lambda x: x.get('viewers',0), reverse=True)
    return jsonify({"lives": out[:50], "count": len(out), "success": True})

# ===== API: COMMENT - REAL CHAT + AI =====
@live_bp.route('/api/live/comment/<live_id>', methods=['POST'])
def comment_live(live_id):
    data = request.get_json() or {}
    email = (data.get('email') or '').lower()
    name = data.get('name') or 'Viewer'
    text = (data.get('text') or '').strip()
    if not text: return jsonify({"success": False, "message": "Empty"}), 400
    if len(text) > 200: return jsonify({"success": False, "message": "Too long"}), 400
    ok, reason = check_live_text(text)
    if not ok:
        return jsonify({"success": False, "message": f"🚫 Comment blocked: {reason}"}), 400
    comments = get_live_comments()
    c = {"id": int(time.time()*1000), "live_id": live_id, "email": email, "name": name, "text": text, "time": int(time.time())}
    comments.append(c)
    # Keep only last 200 per live to save DB
    comments = [x for x in comments if x.get('live_id')!=live_id][-200:] + [x for x in comments if x.get('live_id')==live_id]
    # Actually keep simple: last 500 total
    save_live_comments(comments[-500:])
    return jsonify({"success": True, "comment": c})

@live_bp.route('/api/live/comments/<live_id>', methods=['GET'])
def get_comments(live_id):
    all_c = get_live_comments()
    after = int(request.args.get('after',0))
    cs = [c for c in all_c if c.get('live_id')==live_id and c.get('id',0) > after]
    return jsonify({"comments": cs[-50:], "success": True})

# ===== API: LIKE =====
@live_bp.route('/api/live/like/<live_id>', methods=['POST'])
def like_live(live_id):
    lives = get_lives()
    for l in lives:
        if l.get('id')==live_id:
            l['likes']=l.get('likes',0)+1
    save_lives(lives)
    return jsonify({"success": True})

# ===== API: MY LIVES =====
@live_bp.route('/api/live/my', methods=['GET'])
def my_lives():
    email = request.args.get('email','').lower().strip()
    lives = get_lives()
    if email:
        lives = [l for l in lives if l.get('owner_email','').lower()==email]
    lives.sort(key=lambda x: x.get('timestamp',0), reverse=True)
    out=[]
    for l in lives:
        c=dict(l); c.pop('viewer_ids',None); out.append(c)
    return jsonify({"lives": out, "count": len(out), "success": True})

# ===== API: END LIVE - ONLY OWNER! =====
@live_bp.route('/api/live/end/<live_id>', methods=['POST','DELETE'])
def end_live(live_id):
    data = request.get_json() or {}
    email = (data.get('email') or request.args.get('email') or '').lower()
    lives = get_lives()
    for l in lives:
        if l.get('id')==live_id:
            # SECURITY: Only owner can end!
            if email and l.get('owner_email','').lower() != email:
                return jsonify({"success": False, "message": "Not your live!"}), 403
            l['status']='ENDED'
            l['ended_at']=datetime.now().isoformat()
            l['viewers']=0
            l['viewer_ids']=[]
    save_lives(lives)
    return jsonify({"success": True})

# ===== PAGE =====
@live_bp.route('/live-shopping')
@live_bp.route('/live')
@live_bp.route('/live/<live_id>')
def live_page(live_id=None):
    # ✅ READ REAL live.html - NOT hardcoded LIVE_HTML!
    # Try templates/live.html first, then live.html in root
    import os
    for path in ['templates/live.html', 'live.html']:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
    return render_template_string(LIVE_HTML)
LIVE_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Live - Sannlas</title>
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://cdn.jsdelivr.net/npm/livekit-client@2.15.0/dist/livekit-client.umd.min.js"></script>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
<style>.tab-active{border-bottom:3px solid #ff0000;color:#ff0000}.live-dot{animation:blink 1s infinite}@keyframes blink{0%,100%{opacity:1}50%{opacity:0}} #my-video,#watch-video{width:100%;height:100%;object-fit:cover;background:#000} .heart{animation:floatUp 1.5s forwards;position:absolute;bottom:80px;right:20px;font-size:28px;pointer-events:none}@keyframes floatUp{to{transform:translateY(-200px);opacity:0}}</style>
</head><body class="bg-black text-white min-h-screen">
<div class="sticky top-0 z-20 bg-black/90 p-4 flex items-center gap-3 border-b border-white/10">
<a href="/" class="text-xl"><i class="fas fa-arrow-left"></i></a>
<h1 class="font-black text-lg">🔴 LIVE <span class="text-[#ff0000]">SANNLAS</span></h1>
<span class="ml-auto bg-[#ff0000] px-3 py-1 rounded-full text-xs font-black"><span id="cnt">0 LIVE</span></span>
</div>
<div class="flex bg-zinc-900 sticky top-[57px] z-20">
<button id="btn-watch" onclick="switchTab('watch')" class="flex-1 py-4 font-bold text-sm tab-active">👁 WATCH</button>
<button id="btn-go" onclick="switchTab('go')" class="flex-1 py-4 font-bold text-sm text-zinc-400">📹 GO LIVE</button>
</div>

<!-- WATCH LIST -->
<div id="watch-view" class="p-3">
<div class="flex gap-2 mb-3 overflow-x-auto"><button onclick="filterType('')" class="bg-red-600 px-4 py-2 rounded-full text-xs font-bold whitespace-nowrap">All</button><button onclick="filterType('shopping')" class="bg-zinc-800 px-4 py-2 rounded-full text-xs font-bold whitespace-nowrap">🛒 Shopping</button><button onclick="filterType('social')" class="bg-zinc-800 px-4 py-2 rounded-full text-xs font-bold whitespace-nowrap">💬 Social</button><button onclick="filterType('tv')" class="bg-zinc-800 px-4 py-2 rounded-full text-xs font-bold whitespace-nowrap">📺 TV</button></div>
<div id="live-grid" class="grid grid-cols-2 gap-3"><p class="col-span-2 text-center text-zinc-500 py-10">Loading lives...</p></div>
<button onclick="loadLives()" class="w-full bg-zinc-900 py-3 rounded-xl mt-4 text-sm font-bold">🔄 Refresh</button>
</div>

<!-- GO LIVE FORM -->
<div id="go-view" class="p-4 hidden">
<div class="bg-zinc-900 rounded-2xl p-5">
<h2 class="font-black text-lg text-center">START LIVE SELLING</h2><p class="text-xs text-zinc-400 text-center mb-4">Real video - viewers see your camera!</p>
<input id="l-title" class="w-full bg-black p-3 rounded-xl text-sm mb-3" placeholder="Live Title e.g. Shoes 50% OFF">
<input id="l-desc" class="w-full bg-black p-3 rounded-xl text-sm mb-3" placeholder="Description (optional)">
<select id="l-type" class="w-full bg-black p-3 rounded-xl text-sm mb-3"><option value="shopping">🛒 Live Shopping</option><option value="social">💬 Social Live</option><option value="tv">📺 SANNLAS TV</option></select>
<select id="l-cat" class="w-full bg-black p-3 rounded-xl text-sm mb-3"><option>Shoes</option><option>Bags</option><option>Electronics</option><option>Fashion</option><option>All Products</option></select>
<input id="l-phone" class="w-full bg-black p-3 rounded-xl text-sm mb-4 border border-[#ff0000]" placeholder="WhatsApp 0755...">
<button onclick="startLive()" class="w-full bg-[#ff0000] font-black py-4 rounded-xl">🔴 GO LIVE NOW</button>
<p class="text-[10px] text-zinc-500 mt-3 text-center">No adult / scam content. AI moderates titles + chat.</p>
</div>
<div class="mt-5 bg-zinc-900 rounded-2xl p-4"><h3 class="font-bold text-sm mb-2">MY LIVES</h3><div id="my-lives"></div></div>
</div>
<!-- CAMERA GUIDE POPUP -->
<div id="cam-guide" class="hidden fixed inset-0 z-[100] bg-black/90 flex items-center justify-center p-4">
  <div class="bg-zinc-900 rounded-2xl p-6 max-w-sm w-full text-center">
    <div class="text-6xl mb-3">📹</div>
    <h3 class="font-black text-lg">Show Your Face To Buyers!</h3>
    <p class="text-sm text-zinc-400 mt-2">Next, your phone will ask for permission.<br>Please tap <b class="text-green-400">ALLOW</b> for Camera + Microphone</p>
    <div class="bg-black rounded-xl p-3 mt-4 text-left text-xs"><p>✅ Tap ALLOW - Not Block</p><p>✅ Camera opens immediately</p><p>✅ Buyers will see you live</p></div>
    <button onclick="confirmCamGuide()" class="w-full bg-red-600 font-black py-3 rounded-xl mt-4">GOT IT - OPEN CAMERA 📹</button>
    <button onclick="document.getElementById('cam-guide').classList.add('hidden')" class="w-full text-zinc-400 text-xs mt-3">Cancel</button>
  </div>
</div>
<div id="cam-blocked" class="hidden fixed inset-0 z-[100] bg-black/90 flex items-center justify-center p-4">
  <div class="bg-zinc-900 rounded-2xl p-6 max-w-sm w-full text-center">
    <div class="text-6xl mb-3">🔒</div>
    <h3 class="font-black text-lg">Camera Is Blocked!</h3>
    <p class="text-sm text-zinc-400 mt-2">You tapped Block before. Let's fix it in 10 seconds:</p>
    <div class="bg-black rounded-xl p-3 mt-4 text-left text-xs leading-5"><p><b>On Phone:</b> Tap 🔒 Lock icon → Site settings → Camera → Allow → Microphone → Allow → Reload</p><p class="mt-2"><b>On Desktop:</b> Click 🔒 Lock icon → Camera → Allow → Microphone → Allow → Reload</p></div>
    <button onclick="tryCamAgain()" class="w-full bg-red-600 font-black py-3 rounded-xl mt-4">I FIXED IT - TRY AGAIN 🔄</button>
  </div>
</div>
<!-- BROADCASTER STUDIO -->
<div id="studio-view" class="hidden fixed inset-0 z-50 bg-black flex flex-col">
<div class="flex justify-between p-3 bg-black/80"><span class="bg-red-600 px-3 py-1 rounded-full text-xs font-black">🔴 LIVE • <span id="studio-viewers">0</span> watching</span><button onclick="endStudio()" class="bg-white text-black px-4 py-1 rounded-full text-xs font-black">END LIVE</button></div>
<div class="flex-1 relative bg-zinc-900"><video id="my-video" autoplay muted playsinline></video><div class="absolute bottom-3 left-3 bg-black/70 px-3 py-1 rounded-full text-xs" id="studio-title"></div></div>
<div class="p-3 bg-zinc-900 flex gap-2 justify-center">
<button id="btn-cam" onclick="toggleCam()" class="bg-zinc-700 px-4 py-3 rounded-full text-sm">📹 Cam ON</button>
<button id="btn-mic" onclick="toggleMic()" class="bg-zinc-700 px-4 py-3 rounded-full text-sm">🎤 Mic ON</button>
<button onclick="switchCamera()" class="bg-zinc-700 px-4 py-3 rounded-full text-sm">🔄 Flip</button>
<button onclick="toggleStudioChat()" class="bg-zinc-700 px-4 py-3 rounded-full text-sm">💬 Chat</button>
</div>
<div id="studio-chat" class="hidden h-48 bg-zinc-900 border-t border-white/10 p-3 overflow-y-auto"></div>
<div class="p-3 bg-zinc-900 flex gap-2"><input id="studio-msg" class="flex-1 bg-black p-3 rounded-xl text-sm" placeholder="Reply to viewers..."><button onclick="sendStudioMsg()" class="bg-red-600 px-4 rounded-xl font-bold">Send</button></div>
</div>

<!-- VIEWER ROOM -->
<div id="viewer-view" class="hidden fixed inset-0 z-50 bg-black flex flex-col">
<div class="flex justify-between p-3"><span class="bg-red-600 px-3 py-1 rounded-full text-xs font-black">🔴 LIVE • <span id="viewer-count">0</span></span><button onclick="leaveViewer()" class="bg-white text-black px-4 py-1 rounded-full text-xs font-black">✕ Close</button></div>
<div class="flex-1 relative bg-zinc-900"><video id="watch-video" autoplay playsinline controls></video><div id="hearts"></div><div class="absolute top-2 left-2 bg-black/70 px-3 py-1 rounded-full text-xs" id="viewer-title"></div></div>
<div class="flex gap-2 p-2 justify-center bg-zinc-900"><button onclick="sendLike()" class="bg-pink-600 px-6 py-2 rounded-full font-bold">❤️ Like</button><button onclick="shareLive()" class="bg-zinc-700 px-6 py-2 rounded-full font-bold">🔗 Share</button></div>
<div id="viewer-chat" class="h-44 bg-zinc-900 p-3 overflow-y-auto text-sm"></div>
<div class="p-3 bg-zinc-900 flex gap-2"><input id="viewer-msg" class="flex-1 bg-black p-3 rounded-xl text-sm" placeholder="Say something..."><button onclick="sendViewerMsg()" class="bg-red-600 px-4 rounded-xl font-bold">Send</button></div>
</div>

<script>
let myUser=JSON.parse(localStorage.getItem('sannlas_user')||localStorage.getItem('user')||'{}');
let myEmail=(myUser.email||'').toLowerCase();
let myName=myUser.name||myUser.business||'Seller';
let curFilter=''; let curLive=null; let room=null; let localTrack=null; let camOn=true; let micOn=true; let facing='user'; let chatTimer=null; let lastChatId=0;
function switchTab(t){document.getElementById('watch-view').classList.toggle('hidden',t!=='watch');document.getElementById('go-view').classList.toggle('hidden',t!=='go');document.getElementById('btn-watch').className=t==='watch'?'flex-1 py-4 font-bold text-sm tab-active':'flex-1 py-4 font-bold text-sm text-zinc-400';document.getElementById('btn-go').className=t==='go'?'flex-1 py-4 font-bold text-sm tab-active':'flex-1 py-4 font-bold text-sm text-zinc-400';if(t==='watch')loadLives();else loadMyLives();}
function filterType(t){curFilter=t;loadLives();}
async function loadLives(){try{let r=await fetch('/api/live/active?type='+curFilter);let d=await r.json();let lives=d.lives||[];document.getElementById('cnt').innerText=lives.length+' LIVE';if(!lives.length){document.getElementById('live-grid').innerHTML='<p class="col-span-2 text-center text-zinc-500 py-10">No live now. Be first!</p>';return;}document.getElementById('live-grid').innerHTML=lives.map(l=>`<div class="bg-zinc-900 rounded-2xl overflow-hidden border border-white/10"><div class="relative h-48 bg-zinc-800 flex items-center justify-center"><span class="absolute top-2 left-2 bg-red-600 text-white text-[10px] px-2 py-1 rounded-full font-black">🔴 LIVE • ${l.viewers||0}</span><span class="absolute bottom-2 left-2 bg-black/70 text-[10px] px-2 py-1 rounded-full">${l.category||''} • ${l.type||'shopping'}</span><span class="text-4xl">📹</span></div><div class="p-2"><p class="text-xs font-bold truncate">${l.title}</p><p class="text-[10px] text-zinc-400">${l.owner_name||'Seller'} • ❤️ ${l.likes||0}</p><button onclick="joinViewer('${l.id}')" class="w-full bg-[#ff0000] text-[10px] py-2 rounded-full mt-2 font-bold">JOIN LIVE</button></div></div>`).join('');}catch(e){}}
// ===== AUTO OPEN PHONE CAMERA + MIC ON GO LIVE =====
let sannlasStream = null;
let pendingStream = null;

async function openPhoneCameraAndMicrophone() {
    try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            alert("Camera access requires HTTPS and browser support.");
            return null;
        }
        if (sannlasStream) {
            sannlasStream.getTracks().forEach(t => t.stop());
        }
        sannlasStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: { ideal: "user" }, width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 } },
            audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true }
        });
        const preview = document.getElementById("my-video");
        preview.srcObject = sannlasStream;
        await preview.play();
        pendingStream = sannlasStream;
        console.log("Phone camera and microphone activated!");
        return sannlasStream;
    } catch (error) {
        console.error("SANNLAS camera error:", error);
        if (error.name === "NotAllowedError") {
            document.getElementById('cam-blocked').classList.remove('hidden');
        } else if (error.name === "NotReadableError") {
            alert("Camera is being used by another app. Close Zoom Teams and Disable ByteCast.");
        } else {
            alert("Unable to open camera. Please allow camera and try again.");
        }
        return null;
    }
}

function endPhoneLive() {
    if (sannlasStream) {
        sannlasStream.getTracks().forEach(t => t.stop());
        sannlasStream = null;
        pendingStream = null;
    }
}

async function startLive(){
    if(!myEmail){ alert('Login first'); return; }
    let phone = document.getElementById('l-phone').value;
    if(!phone){ alert('Add WhatsApp'); return; }
    document.getElementById('cam-guide').classList.remove('hidden');
}
async function confirmCamGuide(){
    document.getElementById('cam-guide').classList.add('hidden');
    let stream = await openPhoneCameraAndMicrophone();
    if(!stream) return;
    let title = document.getElementById('l-title').value || 'Live Selling';
    let r = await fetch('/api/live/start', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({email:myEmail, name:myName, title, description: document.getElementById('l-desc').value, category: document.getElementById('l-cat').value, type: document.getElementById('l-type').value, phone: document.getElementById('l-phone').value})});
    let res = await r.json();
    if(!res.success){ alert(res.message); return; }
    curLive = res.live;
    openStudio(res.livekit_url, res.token, res.live);
}
async function tryCamAgain(){
    document.getElementById('cam-blocked').classList.add('hidden');
    document.getElementById('cam-guide').classList.remove('hidden');
}
async function openStudio(url,token,live){
  document.getElementById('studio-view').classList.remove('hidden');
  document.getElementById('studio-title').innerText=live.title;
  // Update buttons - camera is already ON!
  document.getElementById('btn-cam').innerText='📹 Cam ON';
  document.getElementById('btn-mic').innerText='🎤 Mic ON';
  try{
    room=new LivekitClient.Room({adaptiveStream:true,dynacast:true});
    await room.connect(url,token);
    // Use stream we already got from GO LIVE tap!
    let stream = pendingStream;
    localTrack=stream;
    let v=document.getElementById('my-video');
    v.srcObject=stream; v.play();
    await room.localParticipant.publishTrack(stream.getVideoTracks()[0]);
    await room.localParticipant.publishTrack(stream.getAudioTracks()[0]);
    let beat=()=>fetch('/api/live/heartbeat/'+live.id,{method:'POST'});beat();setInterval(beat,15000);
  }catch(e){
    alert('LiveKit error: '+e.message);
  }
}
async function toggleCam(){if(!localTrack)return;camOn=!camOn;localTrack.getVideoTracks().forEach(t=>t.enabled=camOn);document.getElementById('btn-cam').innerText=camOn?'📹 Cam ON':'📹 Cam OFF';}
async function toggleMic(){if(!localTrack)return;micOn=!micOn;localTrack.getAudioTracks().forEach(t=>t.enabled=micOn);document.getElementById('btn-mic').innerText=micOn?'🎤 Mic ON':'🎤 Mic OFF';}
async function switchCamera(){facing=facing==='user'?'environment':'user';if(localTrack){localTrack.getTracks().forEach(t=>t.stop());}try{let s=await navigator.mediaDevices.getUserMedia({video:{facingMode:facing},audio:false});let v=document.getElementById('my-video');let oldV=localTrack.getVideoTracks()[0];localTrack.removeTrack(oldV);localTrack.addTrack(s.getVideoTracks()[0]);v.srcObject=localTrack;if(room){await room.localParticipant.unpublishTrack(oldV);await room.localParticipant.publishTrack(s.getVideoTracks()[0]);}}catch(e){alert(e.message);}}
async function endStudio(){if(!confirm('End live?'))return;if(room)await room.disconnect();if(localTrack)localTrack.getTracks().forEach(t=>t.stop());document.getElementById('studio-view').classList.add('hidden');await fetch('/api/live/end/'+curLive.id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:myEmail})});loadMyLives();loadLives();}
function toggleStudioChat(){document.getElementById('studio-chat').classList.toggle('hidden');}
async function sendStudioMsg(){let t=document.getElementById('studio-msg').value;if(!t)return;await sendComment(curLive.id,t);document.getElementById('studio-msg').value='';}
async function joinViewer(id){let r=await fetch('/api/live/join/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:myEmail||'guest',name:myName})});let res=await r.json();if(!res.success){alert(res.message);return;}curLive=res.live;document.getElementById('viewer-view').classList.remove('hidden');document.getElementById('viewer-title').innerText=res.live.title;document.getElementById('viewer-count').innerText=res.live.viewers;renderComments(res.comments||[],'viewer-chat');try{room=new LivekitClient.Room({adaptiveStream:true});room.on(LivekitClient.RoomEvent.TrackSubscribed,(track,pub,participant)=>{if(track.kind==='video'){let v=document.getElementById('watch-video');track.attach(v);}if(track.kind==='audio'){track.attach(document.createElement('audio'));}});await room.connect(res.livekit_url,res.token);}catch(e){console.log('Viewer connect',e);}startChatPoll();}
function startChatPoll(){if(chatTimer)clearInterval(chatTimer);chatTimer=setInterval(async()=>{if(!curLive)return;let r=await fetch('/api/live/comments/'+curLive.id+'?after='+lastChatId);let d=await r.json();if(d.comments&&d.comments.length){d.comments.forEach(c=>{lastChatId=Math.max(lastChatId,c.id);});renderComments(d.comments,'viewer-chat',true);renderComments(d.comments,'studio-chat',true);}},2000);}
function renderComments(list,elId,append){let el=document.getElementById(elId);if(!el)return;let html=list.map(c=>`<p><b>${c.name}:</b> ${c.text}</p>`).join('');if(append)el.innerHTML+=html;else el.innerHTML=html;el.scrollTop=el.scrollHeight;}
async function sendComment(liveId,text){let r=await fetch('/api/live/comment/'+liveId,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:myEmail||'guest',name:myName,text})});let d=await r.json();if(!d.success)alert(d.message);return d;}
async function sendViewerMsg(){let t=document.getElementById('viewer-msg').value;if(!t)return;let d=await sendComment(curLive.id,t);if(d.success){renderComments([d.comment],'viewer-chat',true);document.getElementById('viewer-msg').value='';}}
async function sendLike(){if(!curLive)return;await fetch('/api/live/like/'+curLive.id,{method:'POST'});let h=document.createElement('div');h.className='heart';h.innerText='❤️';document.getElementById('hearts').appendChild(h);setTimeout(()=>h.remove(),1500);}
function shareLive(){if(!curLive)return;navigator.clipboard.writeText('https://sannlas.store/live/'+curLive.id);alert('Link copied! Share it!');}
async function leaveViewer(){if(room)await room.disconnect();if(chatTimer)clearInterval(chatTimer);if(curLive)await fetch('/api/live/leave/'+curLive.id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:myEmail||'guest'})});document.getElementById('viewer-view').classList.add('hidden');loadLives();}
async function loadMyLives(){if(!myEmail)return;let r=await fetch('/api/live/my?email='+encodeURIComponent(myEmail));let d=await r.json();let lives=d.lives||[];if(!lives.length){document.getElementById('my-lives').innerHTML='<p class="text-xs text-zinc-500 text-center py-6">No lives yet.</p>';return;}document.getElementById('my-lives').innerHTML=lives.map(l=>`<div class="bg-black rounded-xl p-3 flex justify-between mb-2"><div><p class="text-xs font-bold">${l.title}</p><p class="text-[10px] text-zinc-400">${l.status} • ${l.viewers||0} viewers • ❤️ ${l.likes||0} • Peak ${l.peak_viewers||0}</p></div>${l.status=='LIVE'?`<button onclick="endMyLive('${l.id}')" class="text-[10px] bg-red-600 px-3 py-1 rounded-full">END</button>`:''}</div>`).join('');}
async function endMyLive(id){await fetch('/api/live/end/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:myEmail})});loadMyLives();loadLives();}
loadLives();
</script></body></html>"""
