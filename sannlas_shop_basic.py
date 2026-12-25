from flask import Blueprint
basic_bp = Blueprint('basic_bp', __name__)

@basic_bp.route('/shop-basic/<path:slug>')
def shop_basic_page(slug):
    return HTML.replace('__SLUG__', slug)

HTML = r"""
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Basic Shop</title><style>
*{box-sizing:border-box}body{font-family:system-ui;margin:0;background:#f3f7ff;color:#111}
.top{background:#000;color:#fff;padding:12px 16px;display:flex;justify-content:space-between;position:sticky;top:0;z-index:9}
.top a{color:#fff;text-decoration:none;font-weight:900}.top b{color:#38bdf8}
.banner{background:linear-gradient(100deg,#003db3 55%,#7dd3fc);color:#fff;padding:26px 22px;border-radius:0 0 28px 0}
.banner h1{margin:0;font-size:38px}.banner .sub{letter-spacing:6px;font-weight:900}
.profile{max-width:1200px;margin:auto;display:flex;gap:16px;align-items:center;padding:18px 16px 0;flex-wrap:wrap}
.avatar{width:110px;height:110px;border-radius:50%;border:4px solid #fff;overflow:hidden;background:#fff;color:#003db3;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900}
.avatar img{width:100%;height:100%;object-fit:cover}
.name{font-size:28px;font-weight:900}.badge{background:#fff;color:#003db3;padding:5px 12px;border-radius:8px;font-weight:900;font-size:12px}
.stats{display:flex;gap:26px;margin-top:10px;text-align:center}.stats b{display:block;font-size:19px}.stats span{font-size:12px;opacity:.9}
.actions{max-width:1200px;margin:auto;display:flex;gap:8px;padding:16px;flex-wrap:wrap}
.actions button,.actions a{flex:1;min-width:130px;padding:12px;border:none;border-radius:10px;font-weight:900;text-align:center;text-decoration:none;cursor:pointer}
.follow{background:#0066ff;color:#fff}.msg{background:#fff;color:#0066ff;border:2px solid #0066ff!important}
.wa{background:#25D366;color:#fff}.call{background:#000;color:#fff}
.owner{max-width:1200px;margin:0 auto 12px;background:#dbeafe;border:2px solid #0066ff;border-radius:12px;padding:12px;text-align:center;font-weight:900}
.tabs{max-width:1200px;margin:auto;display:flex;background:#fff}.tabs button{flex:1;padding:13px;border:none;background:none;font-weight:900;color:#888}
.tabs button.active{color:#0066ff;border-bottom:3px solid #0066ff}
.search{max-width:1200px;margin:auto;display:flex;gap:8px;padding:10px;background:#fff}
.search input,.search select{padding:11px;border:1px solid #dbeafe;border-radius:10px}.search input{flex:1}
.grid{max-width:1200px;margin:auto;display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding:12px}
@media(min-width:900px){.grid{grid-template-columns:repeat(4,1fr)}.banner h1{font-size:54px}}
.card{background:#fff;border:1px solid #dbeafe;border-radius:14px;overflow:hidden}.card img{width:100%;height:170px;object-fit:cover}
.body{padding:10px}.body h4{margin:0 0 6px;height:34px;overflow:hidden}.price{color:#0066ff;font-weight:900}
.view{display:block;background:#0066ff;color:#fff;text-align:center;padding:9px;border-radius:9px;text-decoration:none;font-weight:900;margin-top:8px}
</style></head><body>
<div class="top"><a href="/all-shops">← Shops</a><b>SANNLAS</b><span>🛒</span></div>
<div class="banner"><h1>SANNLAS</h1><div class="sub">BASIC SHOP</div><p>Quality You Can Trust. Delivered to You.</p>
<div class="profile" style="padding-left:0"><div class="avatar" id="avatar">S</div><div>
<div class="name" id="name">Loading...</div><span class="badge">🛍️ BASIC SHOP</span>
<div id="meta" style="margin-top:8px"></div>
<div class="stats"><div><b id="following">0</b><span>Following</span></div><div><b id="followers">0</b><span>Followers</span></div><div><b id="likes">0</b><span>Likes</span></div><div><b id="views">0</b><span>Views</span></div></div>
</div></div></div>
<div class="actions" id="actions"></div><div id="owner"></div>
<div class="tabs"><button class="active" id="tp" onclick="tab('p')">🛍️ Products</button><button id="tr" onclick="tab('r')">🎬 Reels</button></div>
<div class="search"><input id="q" placeholder="🔍 Search in this shop..." oninput="render()"><select id="sort" onchange="render()"><option value="">Sort: Popular</option><option value="low">Price: Low to High</option><option value="high">Price: High to Low</option></select></div>
<div id="loading" style="text-align:center;padding:40px">⏳ Loading...</div>
<div class="grid" id="grid"></div><div class="grid" id="reels" style="display:none"></div>
<script>
let slug='__SLUG__',shop={},prods=[];
function clean(s){return (s||'shop').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}
slug=clean(decodeURIComponent(slug));
async function load(){
 let d=await fetch('/api/shop/'+slug).then(r=>r.json());
 if(!d.shop){loading.innerHTML='❌ Shop not found';return}
 shop=d.shop;prods=(d.products||[]).filter(p=>!p.is_hidden&&!p.hidden);loading.style.display='none';
 name.innerText=shop.business_name||shop.name||slug;
 meta.innerHTML='@'+clean(shop.shop_slug||shop.business_name)+' • '+(shop.category||'Shop')+'<br>📍 '+(shop.location||'Kampala, Uganda')+'<br>'+(shop.description||'');
 let logo=shop.logo||shop.logo_url||'';
 avatar.innerHTML=logo?`<img src="${logo}">`:(name.innerText[0]||'S').toUpperCase();
 let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
 let isOwner=me&&me.email&&(shop.owner_email||shop.email||'').toLowerCase()===me.email.toLowerCase();
 let phone=(shop.phone||'').replace(/[^0-9]/g,'');
 actions.innerHTML=isOwner?`<button class="follow">👑 This is YOUR Shop</button><button class="msg" onclick="share()">↗️ Share</button>`
 :`<button class="follow" id="followBtn" onclick="follow()">➕ Follow</button><button class="msg" onclick="location.href='/chat?shop=${slug}'">💬 Message</button><a class="wa" href="https://wa.me/${phone}">💬 WhatsApp</a><a class="call" href="tel:${shop.phone||''}">📞 Call Shop</a>`;
 if(isOwner)owner.innerHTML=`<div class="owner">👑 BASIC OWNER<br><button onclick="location.href='/shop-packages'">⬆️ Upgrade / Renew</button> <button onclick="location.href='/sell?mode=form'">➕ Add Product</button></div>`;
 render();
 let s=await fetch('/api/shop/'+slug+'/stats').then(r=>r.json()).catch(()=>({}));
 followers.innerText=s.followers||0;following.innerText=s.following||0;likes.innerText=s.total_likes||0;views.innerText=s.total_views||0;
}
function render(){
 let list=prods.filter(p=>(p.name||p.title||'').toLowerCase().includes(q.value.toLowerCase()));
 if(sort.value==='low')list.sort((a,b)=>(a.discount_price||a.price)-(b.discount_price||b.price));
 if(sort.value==='high')list.sort((a,b)=>(b.discount_price||b.price)-(a.discount_price||a.price));
 grid.innerHTML=list.length?list.map(p=>`<div class="card"><img loading="lazy" src="${p.image||''}"><div class="body"><h4>${(p.name||p.title||'').replace(/</g,'&lt;')}</h4><div class="price">UGX ${Number(p.discount_price||p.price||0).toLocaleString()}</div><small>👁️ ${p.views||0} • 🛒 ${p.sold||0} sold</small><a class="view" href="/product/${p.id||p._id}">View Product</a></div></div>`).join(''):'<p>No products</p>';
}
async function follow(){
 let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
 if(!me?.email){alert('Login first');location.href='/login';return}
 let b=document.getElementById('followBtn'),isF=b.innerText.includes('Following');
 let r=await fetch(isF?'/api/unfollow':'/api/follow',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:me.email,target_email:shop.owner_email||shop.email||'',target_shop:slug})}).then(r=>r.json());
 if(r.success||r.followers!==undefined)b.innerText=isF?'➕ Follow':'✓ Following';
}
function share(){navigator.share?navigator.share({title:name.innerText,url:location.href}):(navigator.clipboard.writeText(location.href),alert('Link copied!'))}
async function tab(t){
 tp.classList.toggle('active',t==='p');tr.classList.toggle('active',t==='r');
 grid.style.display=t==='p'?'grid':'none';reels.style.display=t==='r'?'grid':'none';
 if(t==='r'&&!reels.innerHTML){let r=await fetch('/api/sannlas/reels/feed?shop='+slug).then(r=>r.json()).catch(()=>[]);
 reels.innerHTML=r.length?r.map(x=>`<div class="card"><video src="${x.video_url}" muted style="width:100%;height:260px;object-fit:cover"></video></div>`).join(''):'<p>No reels yet</p>';}
}
load();
</script></body></html>
"""
