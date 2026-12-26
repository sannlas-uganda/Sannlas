from flask import Blueprint
business_bp = Blueprint('business_bp', __name__)

@business_bp.route('/shop-business/<path:slug>')
def shop_business_page(slug):
    return HTML.replace('__SLUG__', slug)

HTML = r"""
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Business Shop</title><style>
*{box-sizing:border-box}body{font-family:system-ui;margin:0;background:#faf5ff;color:#111}
.top{background:#000;color:#fff;padding:12px 16px;display:flex;justify-content:space-between;position:sticky;top:0;z-index:9}
.top a{color:#fff;text-decoration:none;font-weight:900}.top b{color:#c084fc}
.banner{background:linear-gradient(100deg,#4c1d95 55%,#db2777);color:#fff;padding:26px 22px;border-radius:0 0 28px 0}
.banner h1{margin:0;font-size:38px}.banner .sub{letter-spacing:6px;font-weight:900}
.profile{max-width:1200px;margin:auto;display:flex;gap:16px;align-items:center;padding:18px 0 0;flex-wrap:wrap}
.avatar{width:110px;height:110px;border-radius:50%;border:4px solid #fff;overflow:hidden;background:#fff;color:#7c3aed;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900}
.avatar img{width:100%;height:100%;object-fit:cover}
.name{font-size:28px;font-weight:900}.badge{background:#fff;color:#7c3aed;padding:5px 12px;border-radius:8px;font-weight:900;font-size:12px}
.stats{display:flex;gap:26px;margin-top:10px;text-align:center}.stats b{display:block;font-size:19px}.stats span{font-size:12px;opacity:.9}
.actions,.features{max-width:1200px;margin:auto;display:flex;gap:8px;padding:16px 16px 0;flex-wrap:wrap}
.actions button,.actions a{flex:1;min-width:130px;padding:12px;border:none;border-radius:10px;font-weight:900;text-align:center;text-decoration:none;cursor:pointer}
.follow{background:#7c3aed;color:#fff}.msg{background:#fff;color:#7c3aed;border:2px solid #7c3aed!important}
.wa{background:#25D366;color:#fff}.call{background:#000;color:#fff}
.feat{flex:1;min-width:150px;background:#fff;border:2px solid #ddd6fe;color:#7c3aed;padding:14px;border-radius:14px;text-align:center}
.feat:first-child{background:#7c3aed;color:#fff}
.owner{max-width:1200px;margin:12px auto;background:#ede9fe;border:2px solid #7c3aed;border-radius:12px;padding:12px;text-align:center;font-weight:900}
/* LAYOUT: sidebar left, products right */
.layout{display:flex;align-items:flex-start;max-width:1400px;margin:auto}
.sidebar{display:none;width:250px;flex-shrink:0;background:#fff;border:2px solid #ddd6fe;border-radius:14px;margin:16px 0 16px 12px;padding:10px;position:sticky;top:60px;max-height:85vh;overflow:auto}
.sidebar h3{margin:6px;color:#7c3aed}
.sidebtn{display:block;width:100%;text-align:left;padding:11px;margin:5px 0;border:1px solid #ede9fe;background:#faf5ff;border-radius:10px;font-weight:800;cursor:pointer}
.sidebtn.active,.sidebtn:hover{background:#7c3aed;color:#fff}
.main{flex:1;min-width:0}
.panel{display:none;background:#fff;border:2px solid #7c3aed;border-radius:14px;margin:16px 12px 0;padding:18px}
.tabs{margin:16px 12px 0;display:flex;background:#fff}.tabs button{flex:1;padding:13px;border:none;background:none;font-weight:900;color:#888}
.tabs button.active{color:#7c3aed;border-bottom:3px solid #7c3aed}
.search{margin:0 12px;display:flex;gap:8px;padding:10px;background:#fff}
.search input,.search select{padding:11px;border:1px solid #ddd6fe;border-radius:10px}.search input{flex:1}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding:12px}
@media(min-width:900px){.grid{grid-template-columns:repeat(4,1fr)}.banner h1{font-size:54px}}
@media(max-width:800px){.layout{flex-direction:column}.sidebar{width:calc(100% - 24px);position:static;max-height:none}.sidebar .btns{display:flex;overflow-x:auto;gap:6px}.sidebtn{white-space:nowrap;width:auto}.main{width:100%}}
.card{background:#fff;border:1px solid #ddd6fe;border-radius:14px;overflow:hidden}.card img{width:100%;height:170px;object-fit:cover}
.body{padding:10px}.body h4{margin:0 0 6px;height:34px;overflow:hidden}.price{color:#7c3aed;font-weight:900}
.view{display:block;background:#7c3aed;color:#fff;text-align:center;padding:9px;border-radius:9px;text-decoration:none;font-weight:900;margin-top:8px}
</style></head><body>
<div class="top"><a href="/all-shops">← Shops</a><b>SANNLAS</b><span>🛒</span></div>
<div class="banner"><h1>SANNLAS</h1><div class="sub">BUSINESS SHOP</div><p>Grow Faster. Sell Smarter.</p>
<div class="profile"><div class="avatar" id="avatar">S</div><div>
<div class="name" id="shopName">Loading...</div><span class="badge">💼 BUSINESS SHOP</span>
<div id="meta" style="margin-top:8px"></div>
<div class="stats"><div><b id="following">0</b><span>Following</span></div><div><b id="followers">0</b><span>Followers</span></div><div><b id="likes">0</b><span>Likes</span></div><div><b id="views">0</b><span>Views</span></div></div>
</div></div></div>
<div class="features"><div class="feat"><b>📊 Analytics</b><br><small>Sales • Orders</small></div><div class="feat"><b>🔥 Promotions</b><br><small>Featured • Sale</small></div><div class="feat"><b>👁️ Visibility</b><br><small>More Reach</small></div></div>
<div class="actions" id="actions"></div><div id="owner"></div>

<div class="layout">
 <aside class="sidebar" id="sidebar"><h3>👑 Owner Menu</h3><div class="btns" id="sideBtns"></div></aside>
 <div class="main">
  <div class="panel" id="panel"></div>
  <div class="tabs"><button class="active" id="tp" onclick="tab('p')">🛍️ Products</button><button id="tr" onclick="tab('r')">🎬 Reels</button></div>
  <div class="search"><input id="q" placeholder="🔍 Search in this shop..." oninput="render()"><select id="sort" onchange="render()"><option value="">Sort: Popular</option><option value="low">Price: Low to High</option><option value="high">Price: High to Low</option></select></div>
  <div id="loading" style="text-align:center;padding:40px">⏳ Loading...</div>
  <div class="grid" id="grid"></div><div class="grid" id="reels" style="display:none"></div>
 </div>
</div>

<script>
let slug='__SLUG__',shop={},prods=[];
const MENU=[
['dashboard','📊 Business Dashboard'],['subscription','💳 Subscription Management'],
['expiry','⏳ Expiry & Downgrade'],['analytics','📈 Business Analytics'],
['bi','🧠 Intelligence & Reporting'],['products','🛍️ Product Management'],
['inventory','📦 Inventory Management'],['orders','🧾 Order Management'],
['promotions','🎟️ Promotions & Coupons'],['crm','👥 Customer Management'],
['team','👨‍👩‍👧 Team & Staff'],['reels','🎬 Reels Insights'],
['api','🔌 API Integration'],['backend','⚙️ Backend & System'],
['data','🗄️ Data Management'],['security','🔐 Security & Privacy'],
['responsive','📱 Responsive Design']];
sideBtns.innerHTML=MENU.map(m=>`<button class="sidebtn" onclick="openPanel('${m[0]}','${m[1]}',this)">${m[1]}</button>`).join('');
function openPanel(key,title,btn){
 document.querySelectorAll('.sidebtn').forEach(b=>b.classList.remove('active'));btn.classList.add('active');
 panel.style.display='block';
 panel.innerHTML=`<h2 style="margin:0;color:#7c3aed">${title}</h2><p>Coming next Boss. We build this panel step by step.</p><button onclick="panel.style.display='none'">✖ Close</button>`;
 panel.scrollIntoView({behavior:'smooth'});
}
function clean(s){return (s||'shop').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}
slug=clean(decodeURIComponent(slug));
async function load(){
 let d=await fetch('/api/shop/'+slug).then(r=>r.json());
 if(!d.shop){loading.innerHTML='❌ Shop not found';return}
 shop=d.shop;prods=(d.products||[]).filter(p=>!p.is_hidden&&!p.hidden);loading.style.display='none';
 shopName.innerText=shop.business_name||shop.name||slug;
 meta.innerHTML='@'+clean(shop.shop_slug||shop.business_name)+' • '+(shop.category||'Shop')+'<br>📍 '+(shop.location||'Kampala, Uganda')+'<br>'+(shop.description||'');
 let logo=shop.logo||shop.logo_url||'';
 avatar.innerHTML=logo?`<img src="${logo}">`:(shopName.innerText[0]||'S').toUpperCase();
 let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
 let isOwner=me&&me.email&&(shop.owner_email||shop.email||'').toLowerCase()===me.email.toLowerCase();
 let phone=(shop.phone||'').replace(/[^0-9]/g,'');
 if(isOwner)sidebar.style.display='block';
 actions.innerHTML=isOwner?`<button class="follow">👑 This is YOUR Shop</button><button class="msg" onclick="share()">↗️ Share</button>`
 :`<button class="follow" id="followBtn" onclick="follow()">➕ Follow</button><button class="msg" onclick="location.href='/chat?shop=${slug}'">💬 Message</button><a class="wa" href="https://wa.me/${phone}">💬 WhatsApp</a><a class="call" href="tel:${shop.phone||''}">📞 Call Shop</a>`;
 if(isOwner)owner.innerHTML=`<div class="owner">👑 BUSINESS OWNER<br><button onclick="location.href='/shop-packages'">⬆️ Upgrade / Renew</button> <button onclick="location.href='/sell?mode=form'">➕ Add Product</button></div>`;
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
function share(){navigator.share?navigator.share({title:shopName.innerText,url:location.href}):(navigator.clipboard.writeText(location.href),alert('Link copied!'))}
async function tab(t){
 tp.classList.toggle('active',t==='p');tr.classList.toggle('active',t==='r');
 grid.style.display=t==='p'?'grid':'none';reels.style.display=t==='r'?'grid':'none';
 if(t==='r'&&!reels.innerHTML){let r=await fetch('/api/sannlas/reels/feed?shop='+slug).then(r=>r.json()).catch(()=>[]);
 reels.innerHTML=r.length?r.map(x=>`<div class="card"><video src="${x.video_url}" muted style="width:100%;height:260px;object-fit:cover"></video></div>`).join(''):'<p>No reels yet</p>';}
}
load();
</script></body></html>
"""
