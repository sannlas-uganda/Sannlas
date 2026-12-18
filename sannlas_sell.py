# sannlas_sell.py - SELL WITH COMMISSION FOR PROMOTERS - FIXED 4 IMAGES
from flask import Blueprint, Response, request, jsonify, redirect
import os, json, uuid, time
from datetime import datetime
from werkzeug.utils import secure_filename
import cloudinary.uploader

sannlas_sell_bp = Blueprint('sannlas_sell_bp', __name__)

def load_db(file, default):
    try:
        if os.path.exists(f'data/{file}'): return json.load(open(f'data/{file}'))
        if os.path.exists(file): return json.load(open(file))
        return default
    except: return default

def save_db(file, data):
    os.makedirs('data', exist_ok=True)
    json.dump(data, open(f'data/{file}','w'), indent=2)

def get_products(): return load_db('products.json', [])
def save_products(d): save_db('products.json', d)

COMBINED_SELL_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SELL - SANNLAS</title>
<style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:Arial;background:#c0392b;padding-bottom:80px}.navbar{background:#000;color:#fff;padding:10px;display:flex;justify-content:space-between;position:sticky;top:0;z-index:12}.btn{background:#000;color:#FFCC02;border:2px solid #FFCC02;padding:10px;border-radius:20px;font-weight:bold;cursor:pointer;width:100%}.btn-yellow{background:#FFCC02;color:#000}.search-bar{background:#111;padding:10px;display:flex;gap:6px;position:sticky;top:50px;z-index:11}.search-bar input,.search-bar select{padding:10px;border-radius:20px;border:none;flex:1}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px;padding:10px}.card{background:#fff;border-radius:12px;overflow:hidden;cursor:pointer}.card img{width:100%;height:150px;object-fit:cover}.card-body{padding:8px}.sell-form{background:#fff;border-radius:12px;padding:15px;margin:10px;border:3px solid #FFCC02}.sell-form input,.sell-form textarea,.sell-form select{width:100%;padding:12px;margin:6px 0;border-radius:10px;border:1px solid #ddd}.hidden{display:none!important}.thumb{width:70px;height:70px;object-fit:cover;border-radius:8px;border:1px solid #ddd;cursor:pointer}.thumb.active{border:3px solid #FFCC02}#previewBox img{width:70px;height:70px;object-fit:cover;border-radius:8px;border:2px solid #FFCC02}</style>
</head><body>
<div class="navbar"><div><a href="/" style="color:#FFCC02;text-decoration:none;font-weight:bold">SANNLAS</a> | SELL</div><div><button onclick="showView('list')" style="background:#FFCC02;border:none;padding:6px 10px;border-radius:10px;font-weight:bold">Shop</button> <button onclick="showView('form')" style="background:#00FF00;border:none;padding:6px 10px;border-radius:10px;font-weight:bold">+ Sell</button></div></div>
<div id="listView"><div class="search-bar"><input id="q" placeholder="Search..." oninput="loadProducts()"><select id="cat" onchange="loadProducts()"><option value="">All</option><option>Electronics</option><option>Fashion</option><option>Home</option><option>Vehicles</option></select><select id="sort" onchange="loadProducts()"><option value="newest">Newest</option><option value="price_low">Low</option><option value="price_high">High</option></select></div><div style="background:#000;color:#FFCC02;padding:8px;text-align:center">MARKETPLACE - <span id="totalProducts">0</span> products</div><div id="productsGrid" class="grid"><p style="color:white;text-align:center;grid-column:1/-1;padding:30px">Loading...</p></div></div>

<div id="formView" class="hidden"><div class="sell-form"><h2 style="text-align:center">Upload Product - FREE</h2>
<p style="text-align:center;background:#000;color:#FFCC02;padding:8px;border-radius:10px;font-weight:900;margin:8px 0">📸 UPLOAD 4 PRODUCTS LIVE - 4 PHOTOS = MORE SALES!</p>
<input id="pName" placeholder="Product Name *">
<input id="pBiz" placeholder="Business Name *" style="background:#FFF9C4;font-weight:900;border:2px solid #FFCC02">
<textarea id="pDesc" placeholder="Description..." rows="3"></textarea>
<input id="pPrice" type="number" placeholder="Price UGX *">
<input id="pQty" type="number" value="1">
<select id="pCategory"><option>Electronics</option><option>Fashion</option><option>Home & Living</option><option>Vehicles</option><option>Property</option><option>Other</option></select>
<input id="pLocation" placeholder="Location">
<label style="font-weight:900;font-size:13px">📸 Product Photos (4 Photos = More Sales!)</label>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:8px 0">
  <div onclick="document.getElementById('imgFront').click()" style="border:2px dashed #FFCC02;border-radius:12px;padding:10px;text-align:center;cursor:pointer;background:#FFF9C4">
    <img id="prevFront" style="width:100%;height:90px;object-fit:cover;border-radius:8px;display:none">
    <div id="txtFront">📷<br><b>Front</b><br><small>Tap to add</small></div>
    <input id="imgFront" type="file" accept="image/*" style="display:none" onchange="showOne(this,'prevFront','txtFront')">
  </div>
  <div onclick="document.getElementById('imgSide').click()" style="border:2px dashed #FFCC02;border-radius:12px;padding:10px;text-align:center;cursor:pointer;background:#FFF9C4">
    <img id="prevSide" style="width:100%;height:90px;object-fit:cover;border-radius:8px;display:none">
    <div id="txtSide">📷<br><b>Side</b><br><small>Tap to add</small></div>
    <input id="imgSide" type="file" accept="image/*" style="display:none" onchange="showOne(this,'prevSide','txtSide')">
  </div>
  <div onclick="document.getElementById('imgSole').click()" style="border:2px dashed #FFCC02;border-radius:12px;padding:10px;text-align:center;cursor:pointer;background:#FFF9C4">
    <img id="prevSole" style="width:100%;height:90px;object-fit:cover;border-radius:8px;display:none">
    <div id="txtSole">📷<br><b>Sole / Back</b><br><small>Tap to add</small></div>
    <input id="imgSole" type="file" accept="image/*" style="display:none" onchange="showOne(this,'prevSole','txtSole')">
  </div>
  <div onclick="document.getElementById('imgTexture').click()" style="border:2px dashed #FFCC02;border-radius:12px;padding:10px;text-align:center;cursor:pointer;background:#FFF9C4">
    <img id="prevTexture" style="width:100%;height:90px;object-fit:cover;border-radius:8px;display:none">
    <div id="txtTexture">📷<br><b>Texture / Detail</b><br><small>Tap to add</small></div>
    <input id="imgTexture" type="file" accept="image/*" style="display:none" onchange="showOne(this,'prevTexture','txtTexture')">
  </div>
</div>
<small id="imgCount" style="color:#666">Tap each box to add photo - 4 photos = More Sales!</small>

<div style="background:#000;color:#FFCC02;padding:12px;border-radius:12px;margin:12px 0;border:2px solid #FFCC02">
  <b>💰 Commission for Promoters</b><br>
  <small style="color:#fff">How much promoter earns when they promote?</small><br><br>
  <select id="pPromoCoins" style="width:100%;padding:12px;border-radius:10px;font-weight:900;">
    <option value="0">No promotion - 0 coins</option>
    <option value="1">1 coin = 599 UGX</option>
    <option value="2">2 coins = 1,198 UGX</option>
    <option value="3" selected>3 coins = 1,797 UGX ⭐ Popular</option>
    <option value="5">5 coins = 2,995 UGX 🔥 Hot</option>
    <option value="10">10 coins = 5,990 UGX 👑 Boss</option>
  </select>
  <div id="promoPreview" style="margin-top:8px;font-size:12px;color:#00ff88">✅ Promoter will earn 3 coins = 1,797 UGX per sale</div>
  <div style="margin-top:6px;font-size:11px;color:#aaa">This creates PROMOTE button on reels automatically!</div>
</div>

<button class="btn btn-yellow" onclick="createProduct()" style="margin-top:10px;padding:15px;font-size:16px">🚀 UPLOAD PRODUCT</button>
<p id="status" style="text-align:center;margin-top:8px;font-weight:bold"></p></div></div>

<div id="detailView" class="hidden"><div style="background:#000;padding:8px"><a href="javascript:showView('list')" style="color:#FFCC02;text-decoration:none">← Back</a></div><div id="productBox" style="background:#fff;border-radius:12px;margin:10px;overflow:hidden">Loading...</div></div>
<script>
let currentUser=JSON.parse(localStorage.getItem('sannlas_user')||'{}');
// NEW: AGENT CONTEXT - From URL ?as_shop=...&agent_phone=... OR localStorage
let _params = new URLSearchParams(location.search);
let _asShop = _params.get('as_shop') || localStorage.getItem('sannlas_active_shop') || '';
let _agentPhone = _params.get('agent_phone') || localStorage.getItem('sannlas_agent_phone') || '';
let _agentEmail = _params.get('agent_email') || localStorage.getItem('sannlas_agent_email') || '';
let _isAgent = _params.get('mode_agent')==='agent' || localStorage.getItem('sannlas_agent_mode')==='agent_upload';
if(_asShop){ localStorage.setItem('sannlas_active_shop', _asShop); }
setTimeout(async ()=>{
  let b = document.getElementById('pBiz');
  if(_isAgent && _asShop){
    // AGENT MODE: Show banner + Use SHOP name, not Agent name!
    let banner = document.createElement('div');
    banner.innerHTML = `🤝 <b>AGENT MODE:</b> Uploading for shop: <b>${_asShop}</b> | Agent: ${_agentPhone||_agentEmail}`;
    banner.style.cssText = 'background:#000;color:#FFCC02;padding:10px;border-radius:10px;text-align:center;margin-bottom:10px;font-weight:900';
    let form = document.querySelector('.sell-form');
    if(form) form.prepend(banner);
    // Try to get real shop business name
    try{
      let rr = await fetch('/api/agency/available-shops');
      let dd = await rr.json();
      let shop = (dd.shops||[]).find(s => (s.shop_slug||s.slug)===_asShop);
      if(shop && b){ b.value = shop.business_name || shop.name || _asShop; b.readOnly = true; return; }
    }catch(e){}
    if(b){ b.value = _asShop; b.readOnly = true; }
  } else {
    let biz = currentUser.business || currentUser.business_name || currentUser.name || '';
    if(b && biz){ b.value = biz; b.readOnly = true; }
  }
}, 200);
function showView(v){document.getElementById('listView').classList.toggle('hidden',v!=='list');document.getElementById('formView').classList.toggle('hidden',v!=='form');document.getElementById('detailView').classList.toggle('hidden',v!=='detail');if(v=='list')loadProducts();}
let parts=location.pathname.split('/').filter(Boolean);
let _mode = new URLSearchParams(location.search).get('mode');
if(parts[0]=='sell'&&parts[1]){loadDetail(parts[1]);}
else if(_mode==='form'){showView('form');}
else{showView('list');}
function previewImages(input){
  let box=document.getElementById('previewBox');
  let count=document.getElementById('imgCount');
  box.innerHTML='';
  let files=input.files;
  if(files.length>4){ alert('Max 4 photos! Only first 4 will be used.'); }
  let show=Math.min(files.length,4);
  count.innerText = show + ' / 4 photos selected';
  for(let i=0;i<show;i++){ let url=URL.createObjectURL(files[i]); box.innerHTML+=`<img src="${url}">`; }
}
function changeMainImg(el, src){
  document.getElementById('mainImg').src = src;
  document.querySelectorAll('.thumb').forEach(t=>t.classList.remove('active'));
  el.classList.add('active');
}
async function loadProducts(){let q=document.getElementById('q').value;let cat=document.getElementById('cat').value;let sort=document.getElementById('sort').value;let url=`/api/products?q=${encodeURIComponent(q)}&category=${encodeURIComponent(cat)}&sort=${sort}`;try{let r=await fetch(url);let prods=await r.json();if(!Array.isArray(prods))prods=[];if(sort=='price_low')prods.sort((a,b)=>(a.price||0)-(b.price||0));else if(sort=='price_high')prods.sort((a,b)=>(b.price||0)-(a.price||0));else prods.sort((a,b)=>(b.created||0)-(a.created||0));document.getElementById('totalProducts').innerText=prods.length;if(prods.length==0){document.getElementById('productsGrid').innerHTML='<p style="color:white;grid-column:1/-1;text-align:center">No products</p>';return;}document.getElementById('productsGrid').innerHTML=prods.map(p=>`<div class="card" onclick="location.href='/sell/${p.id}'"><img src="${p.image||'https://via.placeholder.com/200'}"><div class="card-body"><b>${(p.name||'').slice(0,25)}</b><br><small>${p.location||''}</small><br><b style="color:#c0392b">UGX ${Number(p.price||0).toLocaleString()}</b><br><small style="color:#00aa00">${p.promo_coins?`💰 ${p.promo_coins} coins promo`:''}</small></div></div>`).join('');}catch(e){document.getElementById('productsGrid').innerHTML='Error: '+e.message;}}
async function loadDetail(id){
  showView('detail');
  let r=await fetch(`/api/products/${id}`);
  let p=await r.json();
  if(!p.id){document.getElementById('productBox').innerHTML='Not found';return;}
  let allImages = [];
  if(p.images && Array.isArray(p.images) && p.images.length>0) allImages = p.images;
  else if(p.image) allImages = [p.image];
  let mainImg = allImages[0] || '';
  let thumbs = allImages.map((img,i)=>`<img src="${img}" class="thumb ${i==0?'active':''}" onclick="changeMainImg(this,'${img}')">`).join('');
  let galleryHtml = allImages.length>1 ? `<div style="display:flex;gap:8px;padding:10px;overflow-x:auto">${thumbs}</div><p style="text-align:center;color:#888;font-size:12px">📸 ${allImages.length} photos - Tap to view</p>` : '';
  document.getElementById('productBox').innerHTML=`<img id="mainImg" src="${mainImg}" style="width:100%;height:300px;object-fit:cover">${galleryHtml}<div style="padding:15px"><h2>${p.name}</h2><p>${p.description||''}</p><h3>UGX ${Number(p.price||0).toLocaleString()}</h3><p>${p.location} | Qty: ${p.quantity}</p><p style="color:green;font-weight:900">${p.promo_coins?`💰 Promo: ${p.promo_coins} coins = ${(p.promo_coins*599).toLocaleString()} UGX`:''}</p><button class="btn btn-yellow" onclick="window.open('https://wa.me/${(p.phone||'').replace(/[^0-9]/g,'')}')">Contact ${p.phone||''}</button></div>`;
}
async function createProduct(){
  let name=document.getElementById('pName').value;
  let price=document.getElementById('pPrice').value;
  if(!name||!price){alert('Name and Price required');return;}
  if(!currentUser.phone){alert('Login first');return;}
  document.getElementById('status').innerText='⏳ Uploading...';
  let promoCoins = document.getElementById('pPromoCoins').value;
  let fd=new FormData();
  fd.append('name',name);
  fd.append('description',document.getElementById('pDesc').value);
  fd.append('price',price);
  fd.append('quantity',document.getElementById('pQty').value);
  fd.append('category',document.getElementById('pCategory').value);
  fd.append('location',document.getElementById('pLocation').value);
  fd.append('phone',currentUser.phone);
  fd.append('email',currentUser.email);
  fd.append('business', document.getElementById('pBiz').value);
  // NEW: AGENT UPLOAD INFO
  fd.append('as_shop', _asShop || '');
  fd.append('agent_phone', _agentPhone || '');
  fd.append('agent_email', _agentEmail || '');
  fd.append('is_agent_upload', _isAgent ? '1' : '0');
  fd.append('promo_coins',promoCoins);
  fd.append('promo_commission',promoCoins);
  fd.append('commission_percent',(promoCoins*1.2).toFixed(1)+'%');
  let ids=['imgFront','imgSide','imgSole','imgTexture'];
  let has=0;
  ids.forEach(id=>{ let f=document.getElementById(id).files[0]; if(f){ fd.append('images', f); has++; } });
  if(has==0){ alert('Please add at least 1 photo! Tap Front box!'); return; }
  let r=await fetch('/api/products/create',{method:'POST',body:fd});
  let d=await r.json();
  document.getElementById('status').innerText=d.message;
  if(d.success)location.href='/sell/'+d.product.id;
}
document.getElementById('pPromoCoins').addEventListener('change', function(){
  let c=this.value; let ugx=c*599;
  document.getElementById('promoPreview').innerHTML=c==0?'❌ No promotion':'✅ Promoter will earn '+c+' coins = '+ugx.toLocaleString()+' UGX per sale';
});
loadProducts();
</script>
</body></html>
"""

@sannlas_sell_bp.route('/sell')
@sannlas_sell_bp.route('/sell/<path:pid>')
def sell_page(pid=None):
    # 3. NO MORE FAKE PAGE! /sell -> REAL #frontUpload on Home!
    # If it's a product detail link /sell/abc123 -> send to /product/abc123
    if pid:
        return redirect(f'/product/{pid}', code=302)
    # If it's /sell?mode=form or Agent upload -> send to Home REAL modal
    # Keep ALL agent params: as_shop, agent_phone, agent_email, mode_agent
    qs = request.query_string.decode('utf-8')
    # Force open_upload=1 so Home auto-opens REAL #frontUpload
    if 'open_upload' not in qs:
        qs = ('open_upload=1&' + qs) if qs else 'open_upload=1'
    return redirect(f'/?{qs}', code=302)

@sannlas_sell_bp.route('/api/products')
def api_products():
    q = request.args.get('q','').lower()
    category = request.args.get('category','').lower()
    sort = request.args.get('sort','newest')
    products = get_products()
    filtered = products[:]
    if q:
        filtered = [p for p in filtered if q in str(p.get('name','')).lower() or q in str(p.get('description','')).lower()]
    if category:
        filtered = [p for p in filtered if category in str(p.get('category','')).lower()]
    if sort == 'price_low':
        filtered = sorted(filtered, key=lambda x: float(x.get('price',0) or 0))
    elif sort == 'price_high':
        filtered = sorted(filtered, key=lambda x: float(x.get('price',0) or 0), reverse=True)
    else:
        filtered = sorted(filtered, key=lambda x: x.get('created',0), reverse=True)
    return jsonify(filtered[:150])

@sannlas_sell_bp.route('/api/products/<path:pid>')
def api_single(pid):
    products = get_products()
    prod = next((p for p in products if str(p.get('id')) == str(pid)), None)
    if not prod:
        return jsonify({'success':False}),404
    # BACKWARD COMPAT: old products have only image, give them images array
    if not prod.get('images') and prod.get('image'):
        prod['images'] = [prod['image']]
    return jsonify(prod)

@sannlas_sell_bp.route('/api/products/create', methods=['POST'])
def api_create():
    return jsonify({'success':False,'message':'Use main upload on homepage. Product limit applies.'}),403
    name = request.form.get('name','').strip()
    description = request.form.get('description','')
    price = request.form.get('price','0')
    quantity = request.form.get('quantity','1')
    category = request.form.get('category','Other')
    location = request.form.get('location','Kampala')
    phone = request.form.get('phone','')
    email = request.form.get('email','')
    business = request.form.get('business','')
    if not name or not price:
        return jsonify({'success':False,'message':'Name and price required'}),400
    image_urls = []
    files = request.files.getlist('images')
    for f in files[:4]:
        if not f or not f.filename:
            continue
        try:
            res = cloudinary.uploader.upload(f, folder="sannlas/products")
            image_urls.append(res['secure_url'])
        except:
            try:
                filename = f"{int(time.time())}_{secure_filename(f.filename)}"
                os.makedirs('static/uploads', exist_ok=True)
                path = os.path.join('static/uploads', filename)
                f.save(path)
                image_urls.append(f"/static/uploads/{filename}")
            except:
                continue
    image_url = image_urls[0] if image_urls else ""
    prod = {}
    prod['id'] = str(uuid.uuid4())[:8]
    prod['name'] = name
    prod['description'] = description
    prod['price'] = float(price)
    prod['quantity'] = quantity
    prod['category'] = category
    prod['location'] = location
    prod['phone'] = phone
    prod['seller_email'] = email.lower() if email else ''
    prod['business'] = business
    prod['business_name'] = business
    prod['image'] = image_url
    prod['images'] = image_urls
    prod['promo_coins'] = int(request.form.get('promo_coins', 0) or 0)
    prod['promo_commission'] = int(request.form.get('promo_commission', 0) or 0)
    prod['commission_percent'] = request.form.get('commission_percent','0%')
    prod['promo_link'] = f"/promotion/{prod['id']}?commission={prod['promo_coins']}"
    prod['buy_link'] = f"/product/{prod['id']}"
    prod['created'] = time.time()
    prod['created_at'] = datetime.utcnow().isoformat()
    prod['views'] = 0
    prod['sold'] = 0
    _as_shop = request.form.get('as_shop','').strip()
    _agent_phone = request.form.get('agent_phone','').strip()
    _agent_email = request.form.get('agent_email','').lower().strip()
    if _as_shop:
        prod['shop_slug'] = _as_shop
        prod['uploaded_by_agent'] = _agent_phone or _agent_email
        prod['agent_phone'] = _agent_phone
        prod['agent_email'] = _agent_email
        _shops = load_db('shops.json', [])
        _found = [s for s in _shops if (s.get('shop_slug') or s.get('slug','')).lower() == _as_shop.lower()]
        if _found:
            prod['business'] = _found[0].get('business_name') or _found[0].get('name') or business
            prod['business_name'] = prod['business']
            prod['shop_owner_email'] = _found[0].get('owner_email') or _found[0].get('email') or ''
            prod['shop_owner_phone'] = _found[0].get('owner_phone') or _found[0].get('phone') or ''
    products = get_products()
    products.append(prod)
    save_products(products)
    return jsonify({'success':True,'message':'✅ Product posted with '+str(prod['promo_coins'])+' coins promo!','product':prod})

@sannlas_sell_bp.route('/api/my-products')
def api_my():
    phone = request.args.get('phone','')
    email = request.args.get('email','').lower().strip()
    products = get_products()
    result = [p for p in products if (phone and p.get('phone')==phone) or (email and p.get('seller_email','').lower()==email)]
    return jsonify(result[::-1])
