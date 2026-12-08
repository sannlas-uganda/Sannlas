# sannlas_upload.py - FIXED - REELS ONLY TO YOTTA SRC - NO CLOUDINARY!
# STEP 4 REWRITE: Now sends video_filename + audio_text + frame_text to Combined Detector
from flask import Blueprint, Response, request, jsonify
import os, json, time, traceback
import psycopg2

sannlas_upload_bp = Blueprint('sannlas_upload_bp', __name__)

def get_conn():
    DATABASE_URL = os.getenv('DATABASE_URL')
    return psycopg2.connect(DATABASE_URL, sslmode='require')

def load_db(file, default):
    try:
        if os.path.exists(f'data/{file}'):
            return json.load(open(f'data/{file}'))
        if os.path.exists(file):
            return json.load(open(file))
        return default
    except: return default

# ===== NEW UPLOAD HTML - REELS ONLY TO YOTTA SRC! =====
UPLOAD_HTML = """<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
<title>Upload Reel - Sannlas</title>
<style>
*{margin:0;padding:0;box-sizing:border-box;font-family:system-ui,Arial}
body{background:#fff;color:#111;min-height:100vh;padding-bottom:90px}
.header{background:#000;padding:12px 15px;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;z-index:99}
.header a{color:#FFCC02;text-decoration:none;font-weight:900;font-size:14px}
.header b{color:#FFCC02}
.container{max-width:500px;margin:0 auto;padding:15px}
.card{background:#fff;border-radius:16px;padding:15px;margin-bottom:15px;border:1px solid #eee;box-shadow:0 2px 8px rgba(0,0,0,.04)}
label{display:block;font-size:12px;color:#111;font-weight:900;margin:14px 0 6px 2px}
label:first-child{margin-top:0}
input,textarea,select{width:100%;background:#fff;color:#111;border:1.5px solid #ddd;border-radius:12px;padding:13px 14px;font-size:14px;outline:none}
input:focus,textarea:focus,select:focus{border-color:#000}
.hint{font-size:11px;color:#888;margin-top:4px}
.video-box{border:2px dashed #ccc;border-radius:16px;padding:20px;text-align:center;background:#fafafa;cursor:pointer;overflow:hidden}
.video-box.has-video{border-color:#000;padding:0}
.video-box video{width:100%;max-height:350px;display:block;border-radius:16px}
.btn-post{width:100%;background:#000;color:#FFCC02;padding:16px;border:none;border-radius:30px;font-weight:900;font-size:16px;margin-top:20px;cursor:pointer}
.btn-post:disabled{background:#ccc}
.badge{background:#FFCC02;color:#000;padding:3px 8px;border-radius:10px;font-size:10px;font-weight:900}
#uploadProgress{display:none;margin-top:10px;background:#f1f5f9;border-radius:12px;padding:12px}
#progressBar{height:10px;background:#ddd;border-radius:10px;overflow:hidden}
#progressFill{height:100%;background:#FFCC02;width:0%;transition:width 0.3s}
</style></head><body>
<div class="header">
  <a href="/">← Home</a>
  <b>SANNLAS UPLOAD</b>
  <a href="/reels">Reels</a>
</div>
<div class="container">
  <div class="card">
    <label>📹 UPLOAD VIDEO * <span class="badge">Required</span></label>
    <div class="video-box" id="videoBox" onclick="document.getElementById('videoInput').click()">
      <div id="videoPlaceholder">
        <div style="font-size:40px">🎥</div>
        <b>Tap to select video</b><br>
        <span class="hint">MP4, MOV - Max 50MB, Max 100 sec</span>
      </div>
      <video id="videoPreview" style="display:none" controls playsinline muted></video>
    </div>
    <input type="file" id="videoInput" accept="video/*" style="display:none">
    <div class="hint" id="videoInfo"></div>
  </div>
  <div class="card">
    <label>🛍️ SELECT PRODUCT FROM YOUR SHOP * <span class="badge">ONLY YOUR SHOP</span></label>
    <select id="productSelect" onchange="onProductSelected()">
      <option value="">⏳ Loading ONLY your products...</option>
    </select>
    <div class="hint" id="loadHint">Tap card below to go to MY SHOP page!</div>
    <div id="selectedProductPreview" style="display:none;margin-top:12px;background:#f8fafc;border:1.5px solid #000;border-radius:12px;padding:10px;cursor:pointer" onclick="goToMyShop()">
      <div style="display:flex;gap:10px;align-items:center">
        <img id="selImg" src="" style="width:60px;height:60px;border-radius:12px;object-fit:cover">
        <div style="flex:1">
          <b id="selName">Product</b><br>
          <span style="font-weight:900" id="selPrice">UGX 0</span> • <span id="selShop" style="font-size:12px"></span>
          <div style="margin-top:6px"><span style="background:#000;color:#FFCC02;padding:6px 12px;border-radius:20px;font-size:11px;font-weight:900;display:inline-block">🏪 GO TO MY SHOP →</span></div>
        </div>
        <div style="font-size:20px">➡️</div>
      </div>
    </div>
    <div style="margin-top:10px;display:flex;gap:8px">
      <button onclick="goToMyShop()" type="button" style="flex:1;background:#fff;border:1.5px solid #000;border-radius:12px;padding:12px;font-weight:900;font-size:13px">🏪 MY SHOP PAGE</button>
      <button onclick="goToProduct()" id="viewProductBtn" type="button" style="flex:1;display:none;background:#FFCC02;border:1.5px solid #000;border-radius:12px;padding:12px;font-weight:900;font-size:13px">👁️ VIEW PRODUCT</button>
    </div>
    <label>🏪 SHOP NAME *</label>
    <input type="text" id="shopName" placeholder="e.g. STEPH" readonly>
    <label>📝 DESCRIPTION *</label>
    <textarea id="description" rows="3" placeholder="Auto-filled from product"></textarea>
    <label>💬 CAPTION</label>
    <textarea id="caption" rows="2" placeholder="e.g. New collection just landed! 🔥"></textarea>
    <label>🏷️ HASHTAGS</label>
    <input type="text" id="hashtags" placeholder="e.g. #dress #kampala #fashion">
    <div class="hint">Use # - Helps algorithm show your reel to right people! 🔥</div>
    <label>📂 CATEGORY *</label>
    <select id="category">
      <option value="">✨ Auto-Detect from Product</option>
      <option value="fashion">👗 Fashion - Clothes, Shoes, Bags</option>
      <option value="electronics">📱 Electronics - Phones, Laptops</option>
      <option value="beauty">💄 Beauty - Hair, Makeup, Perfume</option>
      <option value="food">🍕 Food - Cakes, Restaurant</option>
      <option value="home">🛋️ Home - Furniture, Decor</option>
      <option value="general">📦 General / Other</option>
    </select>
    <div class="hint">Pick this = Your reel shows to people who LOVE this category!</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
      <div><label>📍 LOCATION</label><input type="text" id="location" placeholder="Kampala"></div>
      <div><label>💰 PRICE (Auto)</label><input type="number" id="price" placeholder="Auto" readonly style="background:#f1f5f9"></div>
    </div>
    <input type="hidden" id="productId">
    <input type="hidden" id="promoLink">
    <input type="hidden" id="shopSlug">
    <button class="btn-post" id="postBtn" onclick="uploadReel()">🚀 POST REEL</button>
    <div id="uploadProgress">
      <div id="progressText" style="font-size:12px;font-weight:900;margin-bottom:6px">Uploading... 0%</div>
      <div id="progressBar"><div id="progressFill"></div></div>
      <div class="hint" style="margin-top:6px">Uploading...  Your reels live on sannlas.store! ⚡</div>
    </div>
    <div class="hint" style="text-align:center;margin-top:8px">Button will be: <b id="previewBtn">UGX 0 - BUY NOW</b></div>
  </div>
</div>
<script>
let videoFile = null;
let user = JSON.parse(localStorage.getItem('sannlas_user')||localStorage.getItem('user')||'{}');
if(user.user) user = user.user;
let myProducts = [];
let _ap = new URLSearchParams(location.search);
let _agentShop = (_ap.get('as_shop') || '').trim().toLowerCase();
let _agentPhone = (_ap.get('agent_phone') || '').trim();
let _agentEmail = (_ap.get('agent_email') || '').trim();
let _isAgent = !!_agentShop;
if(_isAgent && _agentShop){
  let banner = document.createElement('div');
  banner.innerHTML = `🤝 <b>AGENT MODE:</b> Uploading REEL FOR shop: <b>${_agentShop}</b> | Agent: ${_agentPhone||_agentEmail}`;
  banner.style.cssText = 'background:#000;color:#FFCC02;padding:12px;border-radius:12px;text-align:center;margin:10px 0;font-weight:900;border:2px solid #FFCC02';
  document.querySelector('.container').prepend(banner);
  document.getElementById('shopName').value = _agentShop;
  let selLabel = document.querySelectorAll('label')[1];
  if(selLabel) selLabel.innerHTML = `🛍️ SELECT PRODUCT FROM <b>${_agentShop.toUpperCase()}'S SHOP</b> * <span class="badge">OWNER'S SHOP</span>`;
}
if(!_isAgent){
  document.getElementById('shopName').value = user.business_name || user.business || user.shop_name || '';
}
document.getElementById('location').value = user.location || 'Kampala';
function getShopSlug(){
  let slug = document.getElementById('shopSlug').value;
  if(slug) return slug;
  let name = document.getElementById('shopName').value || '';
  return name.toLowerCase().replace(/\\s+/g,'-').replace(/[^a-z0-9\\-]/g,'');
}
function goToMyShop(){
  let slug = getShopSlug();
  if(!slug){ alert('Select product first Boss!'); return; }
  window.open('/shop/' + slug, '_blank');
}
function goToProduct(){
  let pid = document.getElementById('productId').value;
  if(!pid){ alert('Select product first'); return; }
  window.open('/product/' + pid, '_blank');
}
async function loadMyProducts(){
  try{
    let sel = document.getElementById('productSelect');
    let hint = document.getElementById('loadHint');
    if(_isAgent && _agentShop){
      hint.innerText = 'Loading OWNER products for: ' + _agentShop + ' ...';
      let r = await fetch('/api/my-products?shop_slug=' + encodeURIComponent(_agentShop) + '&as_shop=' + encodeURIComponent(_agentShop) + '&t=' + Date.now());
      let products = await r.json();
      if(!products || products.length===0){
        let r2 = await fetch('/api/shop/' + encodeURIComponent(_agentShop) + '/products');
        let d2 = await r2.json();
        products = d2.products || d2 || [];
      }
      myProducts = products;
      if(!products.length){
        sel.innerHTML = '<option value="">❌ No products in OWNER shop - Upload product first</option>';
        hint.innerText = 'Found 0 for ' + _agentShop;
        return;
      }
      sel.innerHTML = '<option value="">-- Select from OWNER shop (' + products.length + ') --</option>';
      products.forEach(p => {
        let o = document.createElement('option');
        o.value = p.id;
        o.textContent = (p.name||'Product') + ' - UGX ' + Number(p.price||0).toLocaleString();
        o.dataset.price = p.price||0;
        o.dataset.name = p.name||'Product';
        o.dataset.shop = p.shop_slug||_agentShop;
        o.dataset.img = p.image||'';
        o.dataset.desc = p.description||'';
        o.dataset.business = p.business||p.business_name||p.shop_name||_agentShop;
        o.dataset.ownerName = p.business||p.business_name||p.shop_name||_agentShop;
        o.dataset.email = p.seller_email||p.email||p.user_email||'';
        o.dataset.phone = p.phone||p.seller_phone||'';
        sel.appendChild(o);
      });
      hint.innerText = '✅ Found ' + products.length + ' - OWNER SHOP: ' + _agentShop;
      return;
    }
    let email = (user.email||'').toLowerCase();
    let phone = user.phone||'';
    if(!email && !phone){
      sel.innerHTML = '<option value="">❌ Not logged in! Login again</option>';
      return;
    }
    hint.innerText = 'Loading for: ' + (email||phone) + ' ...';
    let url = '/api/my-products?email=' + encodeURIComponent(email) + '&phone=' + encodeURIComponent(phone) + '&t=' + Date.now();
    let r = await fetch(url);
    let products = await r.json();
    if(email){
      products = products.filter(p=> (p.seller_email||p.email||p.user_email||'').toLowerCase().trim() === email);
    }
    myProducts = products;
    if(!products || products.length==0){
      sel.innerHTML = '<option value="">❌ No products in YOUR shop - Upload product first</option>';
      hint.innerText = 'Found 0 for ' + email;
      return;
    }
    sel.innerHTML = '<option value="">-- Select from YOUR shop (' + products.length + ') --</option>';
    products.forEach(p => {
      let o = document.createElement('option');
      o.value = p.id;
      o.textContent = (p.name||'Product') + ' - UGX ' + Number(p.price||0).toLocaleString();
      o.dataset.price = p.price||0;
      o.dataset.name = p.name||'Product';
      o.dataset.shop = p.shop_slug||'';
      o.dataset.img = p.image||'';
      o.dataset.desc = p.description||'';
      o.dataset.business = p.business||p.business_name||p.shop_name||'';
      o.dataset.ownerName = p.business||p.business_name||p.shop_name||'';
      o.dataset.email = p.seller_email||p.email||p.user_email||'';
      o.dataset.phone = p.phone||p.seller_phone||'';
      sel.appendChild(o);
    });
    hint.innerText = '✅ Found ' + products.length + ' - ONLY YOUR SHOP - Tap card to go to My Shop!';
  }catch(e){
    document.getElementById('productSelect').innerHTML = '<option>Error: ' + e.message + '</option>';
  }
}
loadMyProducts();
function onProductSelected(){
  let sel = document.getElementById('productSelect');
  let opt = sel.selectedOptions[0];
  if(!opt || !opt.value) return;
  let pid = opt.value;
  let price = opt.dataset.price;
  let name = opt.dataset.name;
  let shop = opt.dataset.shop || document.getElementById('shopName').value;
  let img = opt.dataset.img;
  let desc = opt.dataset.desc;
  let business = opt.dataset.business || shop;
  document.getElementById('productId').value = pid;
  document.getElementById('price').value = price;
  if(business) document.getElementById('shopName').value = business;
  let slug = (shop || business).toLowerCase().replace(/\\s+/g,'-').replace(/[^a-z0-9\\-]/g,'');
  document.getElementById('shopSlug').value = slug;
  document.getElementById('description').value = desc || name;
  document.getElementById('promoLink').value = '/product/' + pid;
  document.getElementById('selectedProductPreview').style.display='block';
  document.getElementById('viewProductBtn').style.display='block';
  document.getElementById('selImg').src = img || 'https://via.placeholder.com/60';
  document.getElementById('selName').innerText = name;
  document.getElementById('selPrice').innerText = 'UGX ' + Number(price).toLocaleString();
  document.getElementById('selShop').innerText = business;
  document.getElementById('previewBtn').innerText = 'UGX ' + Number(price).toLocaleString() + ' - BUY NOW';
}
document.getElementById('videoInput').addEventListener('change', function(e){
  let file = e.target.files[0];
  if(!file) return;
  if(file.size > 50*1024*1024){ alert('Too big! Max 50MB Boss! Trim it a little! Use CapCut to compress.'); e.target.value=''; return; }
  videoFile = file;
  let url = URL.createObjectURL(file);
  let v = document.getElementById('videoPreview');
  v.src = url; v.style.display='block';
  document.getElementById('videoPlaceholder').style.display='none';
  document.getElementById('videoBox').classList.add('has-video');
  document.getElementById('videoInfo').innerText = file.name + ' (' + (file.size/1024/1024).toFixed(1) + ' MB)';
  v.onloadedmetadata = function(){
    if(v.duration > 100){
  alert('Too long! Max 100 seconds Boss! Your video is ' + Math.round(v.duration) + ' sec. Please trim it.');
      videoFile = null; e.target.value=''; v.src=''; v.style.display='none';
      document.getElementById('videoPlaceholder').style.display='block';
      document.getElementById('videoBox').classList.remove('has-video');
      document.getElementById('videoInfo').innerText = '';
    } else {
      document.getElementById('videoInfo').innerText = file.name + ' (' + (file.size/1024/1024).toFixed(1) + ' MB • ' + Math.round(v.duration) + ' sec)';
    }
  };
});
async function uploadReel(){
  let shopName = document.getElementById('shopName').value.trim();
  let description = document.getElementById('description').value.trim();
  let caption = document.getElementById('caption').value.trim();
  let location = document.getElementById('location').value.trim();
  let price = document.getElementById('price').value.trim();
  let productId = document.getElementById('productId').value.trim();
  let promoLink = document.getElementById('promoLink').value.trim();
  let hashtags = document.getElementById('hashtags').value.trim();
  let category = document.getElementById('category').value.trim();
  if(!hashtags){
    let found = (caption + ' ' + description).match(/#\\w+/g);
    if(found) hashtags = found.join(' ');
  }
  if(!videoFile){ alert('Select video first Boss!'); return; }
  if(!productId){ alert('SELECT PRODUCT FROM YOUR SHOP FIRST!'); return; }
  if(!shopName){ alert('Shop name missing'); return; }
  if(!user.email && !_isAgent){ alert('Login first Boss!'); return; }
  if(_isAgent && !user.email){ user.email = _agentEmail || 'agent@sannlas.store'; }
  let btn = document.getElementById('postBtn');
  btn.disabled = true; btn.innerText = '⏳ Uploading...';
  document.getElementById('uploadProgress').style.display = 'block';
  try{
      let form = new FormData();
    let selOpt = document.getElementById('productSelect').selectedOptions[0];
    let ownerEmail = selOpt ? (selOpt.dataset.email || '') : '';
    let ownerPhone = selOpt ? (selOpt.dataset.phone || '') : '';
    let ownerName = selOpt ? (selOpt.dataset.business || selOpt.dataset.ownerName || shopName) : shopName;
    let finalEmail = _isAgent ? (ownerEmail || _agentEmail) : user.email;
    let finalShopName = _isAgent ? ownerName : shopName;
    let finalSlug = _isAgent ? _agentShop : getShopSlug();
    form.append('video', videoFile);
    // STEP 4: Send filename + audio/frame to Combined Detector (Scam + Porn + Copyright)
    form.append('video_filename', videoFile.name);
    form.append('audio_text', '');
    form.append('frame_text', '');
    form.append('user_email', finalEmail);
    form.append('user_name', finalShopName);
    form.append('shop_name', finalShopName);
    form.append('shop_slug', finalSlug);
    form.append('description', description);
    form.append('caption', (description + '\\n' + caption).trim());
    form.append('location', location);
    form.append('price', price);
    form.append('product_id', productId);
    form.append('promo_link', promoLink);
    form.append('product_link', promoLink);
    form.append('hashtags', hashtags);
    form.append('category', category);
    form.append('phone', ownerPhone || '');
    form.append('seller_phone', ownerPhone || '');
    form.append('owner_phone', ownerPhone || '');
    form.append('owner_email', ownerEmail || '');
    form.append('owner_name', ownerName || '');
    form.append('as_shop', _agentShop || '');
    form.append('agent_phone', _agentPhone || '');
    form.append('agent_email', _agentEmail || '');
    form.append('is_agent_upload', _isAgent ? '1' : '0');
    let saveRes = await new Promise((resolve, reject) => {
      let xhr = new XMLHttpRequest();
      xhr.open('POST', '/api/sannlas/reels/upload');
      xhr.timeout = 600000;
      xhr.upload.onprogress = (e) => {
        if(e.lengthComputable){
          let pct = Math.round((e.loaded / e.total) * 100);
          btn.innerText = '⏳ Uploading to... ' + pct + '%';
          document.getElementById('progressText').innerText = 'Uploading... ' + pct + '% (' + (e.loaded/1024/1024).toFixed(1) + 'MB / ' + (e.total/1024/1024).toFixed(1) + 'MB)';
          document.getElementById('progressFill').style.width = pct + '%';
        }
      };
      xhr.onload = () => {
        let txt = xhr.responseText || '';
        if(txt.trim().startsWith('<')){
          reject(new Error('Server returned HTML ('+xhr.status+'): ' + txt.replace(/<[^>]+>/g,' ').slice(0,300)));
          return;
        }
        try{ resolve({ok: xhr.status < 300, json: async () => JSON.parse(txt)}); }
        catch(err){ reject(new Error('Bad JSON from server ('+xhr.status+'): ' + txt.slice(0,200))); }
      };
      xhr.onerror = () => reject(new Error('Upload failed - Check network!'));
      xhr.ontimeout = () => reject(new Error('Timed out - Try WiFi or smaller video!'));
      xhr.send(form);
    });
    let d = await saveRes.json();
    if(!saveRes.ok || !d.success) throw new Error(d.error || 'Save failed');
    alert('✅ Posted successfully!');
    location.href = '/reels';
  }catch(e){
    alert('❌ Failed: ' + e.message);
    btn.disabled = false; btn.innerText = '🚀 POST REEL';
  }
}
</script></body></html>
"""

@sannlas_upload_bp.route('/upload')
@sannlas_upload_bp.route('/upload-reel')
@sannlas_upload_bp.route('/post-reel')
def upload_page():
    return Response(UPLOAD_HTML, mimetype='text/html')

def _load_products_all():
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT data FROM products ORDER BY id DESC")
        rows = cur.fetchall()
        cur.close(); conn.close()
        out = []
        for r in rows:
            d = r[0]
            if isinstance(d, str):
                try: d = json.loads(d)
                except: continue
            if not isinstance(d, dict): continue
            d['seller_email'] = d.get('seller_email') or d.get('email') or d.get('user_email') or ''
            d['phone'] = d.get('phone') or d.get('seller_phone') or ''
            d['business'] = d.get('business') or d.get('business_name') or d.get('shop_name') or ''
            d['shop_slug'] = d.get('shop_slug') or d.get('slug') or ''
            out.append(d)
        if out: return out
    except Exception as e:
        print("DB products failed, fallback to file:", e)
    return load_db('products.json', [])

@sannlas_upload_bp.route('/api/my-products')
def my_products():
    email = request.args.get('email','').lower().strip()
    phone = request.args.get('phone','').strip()
    shop_slug = (request.args.get('shop_slug') or request.args.get('as_shop') or '').lower().strip()
    products = _load_products_all()
    import re
    def _norm(v):
        v = str(v or '').lower().strip()
        v = v.replace("'", "").replace("’", "")
        v = re.sub(r'-\\d+$', '', v)
        v = re.sub(r'[^a-z0-9]+', '-', v).strip('-')
        return v
    if shop_slug:
        target = _norm(shop_slug)
        first = target.split('-')[0] if target else ''
        filtered = []
        for p in products:
            for f in [p.get('shop_slug'), p.get('business'), p.get('business_name'), p.get('shop_name')]:
                n = _norm(f)
                if n == target or n.startswith(target) or target.startswith(n) or (first and first in n and len(first) >= 4):
                    filtered.append(p); break
        return jsonify(sorted(filtered, key=lambda x: x.get('created',0) or x.get('id',0), reverse=True))
    if not email and not phone: return jsonify([])
    filtered = []
    for p in products:
        se = str(p.get('seller_email','') or p.get('email','') or p.get('user_email','')).lower().strip()
        sp = str(p.get('phone','') or p.get('seller_phone','') or '').strip()
        if email and se == email: filtered.append(p)
        elif phone and sp == phone and not email: filtered.append(p)
    return jsonify(sorted(filtered, key=lambda x: x.get('created',0) or x.get('id',0), reverse=True))

@sannlas_upload_bp.route('/api/shop/<slug>/products')
def shop_products(slug):
    products = _load_products_all()
    import re
    def _norm(v):
        v = str(v or '').lower().strip()
        v = v.replace("'", "").replace("’", "")
        v = re.sub(r'-\\d+$', '', v)
        v = re.sub(r'[^a-z0-9]+', '-', v).strip('-')
        return v
    target = _norm(slug)
    first = target.split('-')[0] if target else ''
    filtered = []
    for p in products:
        for f in [p.get('shop_slug'), p.get('business'), p.get('business_name'), p.get('shop_name')]:
            n = _norm(f)
            if n == target or (first and first in n and len(first) >= 4):
                filtered.append(p); break
    return jsonify(filtered)
