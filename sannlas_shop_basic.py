from flask import Blueprint
basic_bp = Blueprint('basic_bp', __name__)

@basic_bp.route('/shop-basic/<path:slug>')
def shop_basic_page(slug):
    return HTML.replace('__SLUG__', slug)

HTML = r"""
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Basic Shop</title><style>
*{box-sizing:border-box}body{font-family:system-ui;margin:0;background:#f6f8fc;color:#111}
.top{background:#000;color:#fff;padding:10px 18px;display:flex;gap:16px;align-items:center;position:sticky;top:0;z-index:99}
.top a{color:#fff;text-decoration:none;font-weight:700;font-size:14px;white-space:nowrap}
.logo{color:#FFCC02!important;font-size:24px;font-weight:900}
.topsearch{flex:1;display:flex;background:#fff;border-radius:8px;overflow:hidden}
.topsearch input{flex:1;border:none;padding:10px}.topsearch button{background:#0066ff;color:#fff;border:none;padding:0 16px}
@media(max-width:900px){.top a:not(.logo){display:none}}
.banner{height:260px;background:linear-gradient(100deg,#003db3 45%,#38bdf8);color:#fff;position:relative;display:flex;align-items:center;justify-content:flex-end;padding:30px 7%}
.banner h1{margin:0;font-size:42px;line-height:1.05}.banner p{opacity:.95}
.banner .cta{background:#fff;color:#003db3;padding:9px 16px;border-radius:20px;font-weight:900;border:none}
.avatar{width:150px;height:150px;border-radius:50%;border:5px solid #0066ff;background:#fff;color:#003db3;overflow:hidden;display:flex;align-items:center;justify-content:center;font-size:54px;font-weight:900;position:absolute;left:50%;bottom:0;transform:translateX(-50%);z-index:3;text-align:center}
.avatar img{width:100%;height:100%;object-fit:cover}
.profile{background:transparent;color:#fff;text-align:left;padding:16px 7%;margin-top:-250px;position:relative;z-index:4}
.shopname{font-size:30px;font-weight:900}.badge{background:#0066ff;color:#fff;padding:5px 16px;border-radius:14px;font-weight:900;font-size:12px}
.meta{color:#fff;font-weight:700;margin-top:8px;font-size:14px;line-height:1.5}
.row{max-width:1200px;margin:auto;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;padding:6px 16px}
.stats{display:flex;gap:28px;text-align:left}.stats b{display:block;font-size:19px}.stats span{font-size:12px;color:#dbeafe}
.actions{display:flex;gap:8px}.actions button,.actions a{padding:11px 22px;border-radius:9px;font-weight:900;text-decoration:none;cursor:pointer;border:none}
.follow{background:#0066ff;color:#fff}.msg{background:#fff;color:#0066ff;border:2px solid #bfdbfe!important}
.wa{background:#25D366;color:#fff}.call{background:#000;color:#fff}
.owner{max-width:1200px;margin:10px auto;background:#dbeafe;border:2px solid #0066ff;border-radius:12px;padding:12px;text-align:center;font-weight:900}
.toolbar{max-width:1200px;margin:0;display:flex;justify-content:space-between;align-items:center;gap:10px;padding:8px 16px;flex-wrap:wrap}
.tabs{display:flex;gap:18px}.tabs button{border:none;background:none;font-weight:900;color:#777;padding:10px 2px}
.tabs button.active{color:#0066ff;border-bottom:3px solid #0066ff}
.search{display:flex;gap:8px}.search input,.search select{padding:10px;border:1px solid #dbeafe;border-radius:9px;background:#fff}
.grid{max-width:1200px;margin:0;display:grid;grid-template-columns:repeat(2,1fr);gap:14px;padding:12px 16px}
@media(min-width:900px){.grid{grid-template-columns:repeat(4,1fr)}}
.card{background:#fff;border:1px solid #e5edf9;border-radius:14px;overflow:hidden;position:relative}
.card img{width:100%;height:190px;object-fit:cover}.heart{position:absolute;top:10px;right:12px;font-size:20px;color:#888;cursor:pointer}
.body{padding:11px}.body h4{margin:0 0 5px;height:34px;overflow:hidden;font-size:14px}
.stars{color:#f59e0b;font-size:13px}.price{font-weight:900}.old{color:#999;text-decoration:line-through;font-size:12px}
.off{background:#fee2e2;color:#dc2626;padding:2px 6px;border-radius:6px;font-size:11px;font-weight:900}
.view{display:block;background:#0066ff;color:#fff;text-align:center;padding:10px;border-radius:9px;text-decoration:none;font-weight:900;margin-top:9px}
.layout{display:flex;gap:8px;align-items:flex-start}.side{flex:1;min-width:250px;background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:14px;margin:12px 16px 12px 0;position:sticky;top:70px}.side a{display:block;padding:11px;color:#111;text-decoration:none;font-weight:700;border-radius:9px}.side a:hover{background:#dbeafe;color:#0066ff}@media(max-width:900px){.side{display:none!important}}
</style></head><body>
<div class="top"><a class="logo" href="/">SANNLAS</a><div class="topsearch"><input id="topQ" placeholder="Search for products, brands and shops..." oninput="q.value=this.value;render()"><button>🔍</button></div>
<a href="/">Home</a><a href="/all-shops">Shop</a><a href="/">Flash Deals</a><a href="/">Categories</a><a href="/sell?mode=form">Become a Seller</a><a href="/">♡ Wishlist</a><a href="/">🛒</a><a href="/login">Account</a></div>
<div class="banner">
<svg style="position:absolute;left:0;bottom:0;width:100%;height:130px" viewBox="0 0 1200 130" preserveAspectRatio="none">
<path d="M0,10 Q380,125 525,118" fill="none" stroke="#fff" stroke-width="5"/>
<path d="M0,35 Q380,140 525,125" fill="none" stroke="#7dd3fc" stroke-width="4"/>
<path d="M1200,10 Q820,125 675,118" fill="none" stroke="#fff" stroke-width="5"/>
<path d="M1200,35 Q820,140 675,125" fill="none" stroke="#7dd3fc" stroke-width="4"/>
</svg>
<div class="avatar" id="avatar">S</div></div>
<div class="profile"><div class="shopname"><span id="shopName">Loading...</span> <span style="color:#0095ff">✔</span></div>
<span class="badge">BASIC SHOP ⭐</span><div class="meta" id="meta"></div>
<div class="row"><div class="stats"><div><b id="following">0</b><span>Following</span></div><div><b id="followers">0</b><span>Followers</span></div><div><b id="likes">0</b><span>Likes</span></div><div><b id="views">0</b><span>Views</span></div></div>
<div class="actions" id="actions"></div></div></div>
<div id="owner"></div>

<div class="toolbar"><div class="tabs"><button class="active" id="tp" onclick="tab('p')">▦ Products</button><button id="tr" onclick="tab('r')">🎬 Reels</button></div>
<div class="search"><input id="q" placeholder="🔍 Search in shop..." oninput="render()"><select id="sort" onchange="render()"><option value="">Sort by: Most Popular</option><option value="low">Price: Low to High</option><option value="high">Price: High to Low</option></select></div></div>

<div id="loading" style="text-align:center;padding:40px">⏳ Loading...</div>
<div class="layout"><div style="flex:1;min-width:0"><div id="panel" style="display:none;padding:12px 16px"></div><div id="designExtra" style="padding:0 16px"></div><div class="grid" id="grid"></div><div class="grid" id="reels" style="display:none"></div></div><div class="side" id="side" style="display:none"></div></div>

<script>
let slug='__SLUG__',shop={},prods=[],ownerView=false;
const $=id=>document.getElementById(id);
function clean(s){return (s||'shop').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}
slug=clean(decodeURIComponent(slug));
async function load(){
 let d=await fetch('/api/shop/'+slug).then(r=>r.json());
 if(!d.shop){$('loading').innerHTML='❌ Shop not found';return}
 shop=d.shop;prods=(d.products||[]).filter(p=>!p.is_hidden&&!p.hidden);$('loading').style.display='none';
 $('shopName').innerText=shop.business_name||shop.name||slug;
 $('meta').innerHTML='📍 Official Store • '+(shop.location||'Kampala, Uganda')+'<br>'+(shop.description||'Your trusted source for quality everyday essentials at affordable prices. Fast delivery countrywide!')+'<br><span style="color:#16a34a">●</span> Usually replies within 1 hour';
 let logo=shop.logo||shop.logo_url||'';
 $('avatar').innerHTML=`<div style="line-height:1;text-align:center;padding-bottom:26px"><div style="font-size:64px;font-weight:900;color:#FFCC02;text-shadow:3px 3px 0 #0066ff">S</div><div style="font-size:19px;font-weight:900;color:#000;letter-spacing:1px">SANNLAS</div><div style="font-size:10px;font-weight:900;color:#0066ff;letter-spacing:3px">BASIC SHOP</div></div><svg viewBox="0 0 150 40" style="position:absolute;left:0;bottom:0;width:100%;height:38px"><path d="M0,18 Q40,38 75,20 T150,14 L150,40 L0,40 Z" fill="#0066ff"/><path d="M0,24 Q45,42 85,26 T150,20 L150,40 L0,40 Z" fill="#38bdf8" opacity=".7"/></svg>`;
 let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
 let isOwner=me&&(((shop.owner_email||shop.email||'').toLowerCase()&& (shop.owner_email||shop.email||'').toLowerCase()===(me.email||'').toLowerCase())||clean(me.shop_slug||me.business_name||me.shop_name||'')===slug||String(me.id||me._id||'')===String(shop.owner_id||shop.user_id||'x'));
 ownerView=isOwner;
 let phone=(shop.phone||'').replace(/[^0-9]/g,'');
 $('actions').innerHTML=isOwner?`<button class="follow">👑 YOUR Shop</button><button class="msg" onclick="share()">↗️ Share</button>`
 :`<button class="follow" id="followBtn" onclick="follow()">+ Follow</button><button class="msg" onclick="enquireShop()">💬 Message</button><a class="wa" href="https://wa.me/${phone}">WhatsApp</a><button class="call" onclick="sannlasCall()">📞 Call</button>`;
 if(isOwner)$('owner').innerHTML=`<div class="owner">👑 BASIC OWNER <button onclick="location.href='/shop-packages'">⬆️ Upgrade / Renew</button> <button onclick="location.href='/sell?mode=form'">➕ Add Product</button></div>`;
 if(isOwner){let sd=$('side');sd.style.display='block';sd.innerHTML=`<h3>🏠 Seller Menu</h3><a href="#" onclick="ov();return false">🏠 Overview</a><a href="#" onclick="mp();return false">📦 My Products</a><a href="#" onclick="mr();return false">🎬 My Reels</a><a href="#" onclick="mo();return false">🛒 Orders</a><a href="#" onclick="mcust();return false">👥 Customers</a><a href="#" id="msgLink" onclick="mmsg();return false">💬 Messages</a><a href="#" onclick="ms(30);return false">📊 Statistics</a><a href="#" onclick="md();return false">🎨 Shop Design</a><a href="#" onclick="mset();return false">⚙️ Shop Settings</a><a href="#" onclick="msub();return false">👑 Subscription</a>`}
 render();applyDesign(isOwner);
 let acc=await fetch('/api/shop/'+slug+'/basic-access').then(r=>r.json()).catch(()=>({approved:true}));
 if(!acc.approved)showBasicLock(isOwner,acc);
 if(!isOwner){let vid=localStorage.getItem('sannlas_visitor')||Math.random().toString(36).slice(2);localStorage.setItem('sannlas_visitor',vid);
 fetch('/api/shop/'+slug+'/view',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({visitor_id:vid})}).catch(()=>{})}
 let s=await fetch('/api/shop/'+slug+'/stats').then(r=>r.json()).catch(()=>({}));
 if(isOwner)setInterval(checkIncomingCall,4000);
 $('followers').innerText=s.followers||0;$('following').innerText=s.following||0;$('likes').innerText=s.total_likes||0;$('views').innerText=s.total_views||0;
}
function render(){
 let list=prods.filter(p=>(typeof catFilter=='undefined'||!catFilter||p.category==catFilter)&&(p.name||p.title||'').toLowerCase().includes($('q').value.toLowerCase()));
 if($('sort').value==='low')list.sort((a,b)=>(a.discount_price||a.price)-(b.discount_price||b.price));
 if($('sort').value==='high')list.sort((a,b)=>(b.discount_price||b.price)-(a.discount_price||a.price));
 $('grid').innerHTML=list.length?list.map(p=>{
  let disc=Number(p.discount_price||0),price=Number(p.price||0);
  let off=disc&&price?`<span class="old">UGX ${price.toLocaleString()}</span> <span class="off">-${Math.round((1-disc/price)*100)}%</span>`:'';
  let avail=p.availability||((p.stock??p.quantity??1)>0?'In Stock':'Out of Stock');
  let vars=Array.isArray(p.variations)?p.variations.join(', '):(p.variations||'');
  return `<div class="card"><span class="heart" onclick="this.innerText=this.innerText=='♡'?'♥':'♡'">♡</span><img loading="lazy" src="${p.image||''}"><div class="body"><h4>${(p.name||p.title||'').replace(/</g,'&lt;')}</h4>
  <div style="font-size:12px;color:#555;height:32px;overflow:hidden">${(p.description||'').replace(/</g,'&lt;').slice(0,90)}</div>
  ${vars?`<div style="font-size:12px">🎨 ${vars}</div>`:''}
  <div style="font-size:12px;font-weight:900;color:${avail.toLowerCase().includes('out')?'#dc2626':'#16a34a'}">● ${avail}${(p.stock??p.quantity)!==undefined?' ('+(p.stock??p.quantity)+' left)':''}</div>
  <div class="stars">★★★★★ <span style="color:#888">(${p.reviews_count||p.reviews||0} reviews • ${p.sold||0} sold)</span></div>
  <span class="price">UGX ${Number(disc||price).toLocaleString()}</span> ${off}
  <a class="view" href="/product/${p.id||p._id}">👁 View Product</a>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px">
  <button onclick="addCart('${p.id||p._id}',false)" style="padding:10px;border:2px solid #0066ff;background:#fff;color:#0066ff;border-radius:9px;font-weight:900">🛒 Add to Cart</button>
  <button onclick="addCart('${p.id||p._id}',true)" style="padding:10px;border:none;background:#16a34a;color:#fff;border-radius:9px;font-weight:900">⚡ Buy Now</button>
  <button onclick="enquire('${p.id||p._id}')" style="padding:9px;border:1px solid #dbeafe;background:#fff;border-radius:9px;font-weight:900">💬 Enquire</button>
  <button onclick="shareProd('${p.id||p._id}')" style="padding:9px;border:1px solid #dbeafe;background:#fff;border-radius:9px;font-weight:900">↗️ Share</button>
  </div>
  <button onclick="prodReels('${p.id||p._id}')" style="width:100%;margin-top:6px;padding:9px;border:none;background:#000;color:#FFCC02;border-radius:9px;font-weight:900">🎬 Product Reels</button>
  <button onclick="prodReviews('${p.id||p._id}')" style="width:100%;margin-top:6px;padding:9px;border:1px solid #f59e0b;background:#fffbeb;border-radius:9px;font-weight:900">⭐ Reviews</button>
  </div></div>`}).join(''):'<p>No products</p>';
 if(ownerView)document.querySelectorAll('#grid button').forEach(b=>{let o=b.getAttribute('onclick')||'';if(o.includes('addCart')||o.includes('enquire')||o.includes('shareProd'))b.style.display='none'});
}
async function follow(){
 let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
 if(!me?.email){alert('Login first');location.href='/login';return}
 let b=$('followBtn'),isF=b.innerText.includes('Following');
 let r=await fetch(isF?'/api/unfollow':'/api/follow',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:me.email,target_email:shop.owner_email||shop.email||'',target_shop:slug})}).then(r=>r.json());
 if(r.success||r.followers!==undefined)b.innerText=isF?'+ Follow':'✓ Following';
}
function share(){navigator.share?navigator.share({title:$('shopName').innerText,url:location.href}):(navigator.clipboard.writeText(location.href),alert('Link copied!'))}
async function tab(t){$('panel').style.display='none';$('panel').style.display='none';
 $('tp').classList.toggle('active',t==='p');$('tr').classList.toggle('active',t==='r');
 $('grid').style.display=t==='p'?'grid':'none';$('designExtra').style.display=t==='p'?'block':'none';$('reels').style.display=t==='r'?'grid':'none';
 if(t==='r'&&!$('reels').innerHTML){let r=await fetch('/api/sannlas/reels/feed?shop='+slug).then(r=>r.json()).catch(()=>[]);
 $('reels').innerHTML=r.length?r.map(x=>`<div class="card"><video src="${x.video_url}" muted style="width:100%;height:260px;object-fit:cover"></video></div>`).join(''):'<p>No reels yet</p>';}
}
function overview(){$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';let p=$('panel');p.style.display='block';p.innerHTML=`<h2>🏠 Overview</h2><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">${[['📦 Products',prods.length],['👥 Followers',$('followers').innerText],['❤️ Likes',$('likes').innerText],['👁 Views',$('views').innerText]].map(x=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:20px"><div>${x[0]}</div><b style="font-size:28px">${x[1]}</b></div>`).join('')}</div>`}
function ov(){$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';let p=$('panel');p.style.display='block';
let mv=[...prods].sort((a,b)=>(b.views||0)-(a.views||0))[0]||{},mo=[...prods].sort((a,b)=>(b.sold||b.orders||0)-(a.sold||a.orders||0))[0]||{};
let pv=prods.reduce((s,x)=>s+Number(x.views||0),0);
let c=[['📦 Total Products',prods.length+'/20'],['🛒 Total Orders',0],['⏳ Pending Orders',0],['✅ Completed Orders',0],['👁 Shop Views',$('views').innerText],['👀 Product Views',pv],['💬 Enquiries',0],['👑 Subscription',shop.subscription_status||shop.plan||'BASIC'],['📅 Expiry',shop.subscription_expiry||shop.expiry_date||'—'],['🔥 Most Viewed',mv.name||mv.title||'—'],['🏆 Most Ordered',mo.name||mo.title||'—'],['🔔 Alerts','No new alerts']];
p.innerHTML=`<h2>🏠 Overview</h2><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px">${c.map(x=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px"><div style="color:#555;font-weight:700">${x[0]}</div><b style="font-size:22px">${x[1]}</b></div>`).join('')}</div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>🕒 Recent Activity</h3>${prods.slice(0,5).map(x=>`<p>📦 ${x.name||x.title||''}</p>`).join('')||'<p>No activity</p>'}</div>
<p><button class="follow" style="padding:12px 20px;border:none;border-radius:9px" onclick="location.href='/sell?mode=form'">➕ Add Product</button> <button class="msg" style="padding:12px 20px;border-radius:9px" onclick="location.href='/orders'">🛒 View Orders</button></p>`}
async function ov(){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Overview...';
let d=await fetch('/api/shop/'+slug+'/overview').then(r=>r.ok?r.json():{}).catch(()=>({}));
let o=d.orders||{},e=d.enquiries||{},sub=d.subscription||shop;
let mv=[...prods].sort((a,b)=>(b.views||0)-(a.views||0))[0];
let mo=d.most_ordered||[...prods].sort((a,b)=>(b.sold||0)-(a.sold||0))[0];
let pv=d.product_views??prods.reduce((s,x)=>s+Number(x.views||0),0);
let exp=sub.expiry_date||sub.subscription_expiry||sub.expires_at||'';
if(!exp&&(!sub.package||sub.package=='none'))exp=1797552000+2592000;
if(exp&&!isNaN(exp))exp=Number(exp)<1e12?Number(exp)*1000:Number(exp);
let days=exp?Math.ceil((new Date(exp)-Date.now())/864e5):null;
let status=days!==null&&days<0?'EXPIRED':(sub.status||sub.subscription_status||'ACTIVE');
let pct=Math.min(100,prods.length/20*100);
let card=(t,v,s='',b='')=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px"><div style="color:#555;font-weight:800;font-size:13px">${t}</div><b style="font-size:26px">${v}</b><div style="color:#666">${s}</div>${b}</div>`;
let btn=(t,u)=>`<p><a href="${u}" style="color:#0066ff;font-weight:900">${t}</a></p>`;
let prod=(t,x,v)=>card(t,x?`<img src="${x.image||''}" style="width:100%;height:130px;object-fit:cover;border-radius:10px">`:'—',x?`${x.name||x.title||''}<br>${v}<br>UGX ${Number(x.discount_price||x.price||0).toLocaleString()}`:'No data yet',x?btn('VIEW PRODUCT →','/product/'+(x.id||x._id)):'');
let alerts=[...(d.notifications||[])];
if(o.pending)alerts.push({title:'🛒 Pending orders',description:o.pending+' orders need attention'});
if(prods.length>=20)alerts.push({title:'📦 Product limit reached',description:'Upgrade to publish more'});
if(days!==null&&days<=7&&days>=0)alerts.push({title:'👑 Subscription expiring',description:days+' days remaining'});
p.innerHTML=`<h2>🏠 Overview</h2>
<p><button onclick="location.href='/sell?mode=form'" style="background:#0066ff;color:#fff;border:none;padding:13px 20px;border-radius:9px;font-weight:900">➕ ADD NEW PRODUCT</button>
<button onclick="location.href='/orders'" style="background:#fff;color:#0066ff;border:2px solid #bfdbfe;padding:12px 20px;border-radius:9px;font-weight:900">🛒 VIEW ALL ORDERS</button></p>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px">
${card('📦 MY PRODUCTS',prods.length+' / 20',pct+'% used • '+Math.max(0,20-prods.length)+' slots remaining',`<div style="height:9px;background:#dbeafe;border-radius:9px"><div style="height:9px;width:${pct}%;background:#0066ff;border-radius:9px"></div></div>`+btn('+ ADD PRODUCT','/sell?mode=form'))}
${card('🛒 TOTAL ORDERS',o.total??0,'Today '+(o.today??0)+' • Week '+(o.week??0)+' • Month '+(o.month??0),btn('VIEW ORDERS →','/orders'))}
${card('⏳ PENDING ORDERS',o.pending??0,'Orders requiring attention',btn('PROCESS ORDERS →','/orders?status=pending'))}
${card('✅ COMPLETED ORDERS',o.completed??o.delivered??0,'Successfully delivered',btn('VIEW COMPLETED →','/orders?status=delivered'))}
${card('👁 SHOP VIEWS',d.shop_views??$('views').innerText,'Today '+(d.shop_views_today??0)+' • Week '+(d.shop_views_week??0)+' • Month '+(d.shop_views_month??0))}
${card('👀 PRODUCT VIEWS',pv,'Views across all products')}
${card('💬 CUSTOMER ENQUIRIES',e.total??0,(e.unread??0)+' unread • '+(e.replied??0)+' replied',btn('VIEW MESSAGES →','/chat'))}
${card('👑 SUBSCRIPTION',status,'Basic Shop • UGX 10,000/month',btn('MANAGE →','/shop-packages'))}
${card('📅 SUBSCRIPTION EXPIRY',exp?new Date(exp).toDateString():'—',days===null?'':days<0?'Expired':days+' days remaining',btn('RENEW NOW →','/shop-packages'))}
${prod('🔥 MOST VIEWED PRODUCT',mv,(mv?.views||0)+' views')}
${prod('🏆 MOST ORDERED PRODUCT',mo,(mo?.units_ordered||mo?.sold||0)+' units ordered')}
${card('🔔 NOTIFICATIONS',alerts.length,alerts.length?'Needs your attention':'No new alerts')}
</div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>🕒 Recent Shop Activities</h3>${(d.activities||[]).slice(0,10).map(a=>`<p>${a.description||a.title||a} <span style="color:#888">${a.created_at?new Date(a.created_at).toLocaleString():''}</span></p>`).join('')||'<p>Your shop activities will appear here.</p>'}</div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>🔔 Notifications & Alerts</h3>${alerts.map(a=>`<p><b>${a.title||''}</b><br>${a.description||''}</p>`).join('')||'<p>No notifications yet.</p>'}</div>`;
}
let mpList=[],mpLimit=20;
async function mp(){$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading My Products...';
let d=await fetch('/api/shop/'+slug+'/my-products').then(r=>r.json()).catch(()=>({}));
mpList=d.products||[];mpLimit=d.limit||20;mpRender()}
function mpRender(){
let active=mpList.filter(x=>!x.is_hidden&&!x.hidden).length;
let cats=[...new Set(mpList.map(x=>x.category).filter(Boolean))];
$('panel').innerHTML=`<h2>📦 My Products (${active}/${mpLimit} active)</h2>
${active>=mpLimit?`<p style="background:#fee2e2;color:#dc2626;padding:12px;border-radius:10px;font-weight:900">⚠️ Limit reached. <a href="/shop-packages">Upgrade package</a></p>`:active>=mpLimit-3?`<p style="background:#fef9c3;padding:12px;border-radius:10px;font-weight:900">⚠️ Only ${mpLimit-active} slots remaining</p>`:''}
<p><button onclick="location.href='/sell?mode=form'" style="background:#0066ff;color:#fff;border:none;padding:12px 18px;border-radius:9px;font-weight:900">➕ Add Product</button></p>
<div style="display:flex;gap:8px;flex-wrap:wrap"><input id="mpQ" placeholder="🔍 Search products..." oninput="mpDraw()" style="flex:1;padding:11px;border:1px solid #dbeafe;border-radius:9px">
<select id="mpCat" onchange="mpDraw()" style="padding:11px;border:1px solid #dbeafe;border-radius:9px"><option value="">All Categories</option>${cats.map(c=>`<option>${c}</option>`).join('')}</select></div>
<div id="mpGrid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:12px"></div><div id="mpEdit"></div>`;mpDraw()}
function mpDraw(){
let q=($('mpQ')?.value||'').toLowerCase(),c=$('mpCat')?.value||'';
let list=mpList.filter(x=>(x.name||x.title||'').toLowerCase().includes(q)&&(!c||x.category==c));
$('mpGrid').innerHTML=list.length?list.map(x=>{let hid=x.is_hidden||x.hidden;return `<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;overflow:hidden"><img src="${x.image||''}" style="width:100%;height:150px;object-fit:cover"><div style="padding:12px"><b>${x.name||x.title||''}</b><br>${x.currency||'UGX'} ${Number(x.discount_price||x.price||0).toLocaleString()}<br><small>${x.category||''} • Stock: ${x.stock??x.quantity??0} • 👁 ${x.views||0} views • 🛒 ${x.sold||0} sold • ${hid?'🔴 Unpublished':'🟢 Published'}${x.sku?' • SKU: '+x.sku:''}</small>
<p style="display:flex;gap:6px;flex-wrap:wrap"><button onclick="mpEdit('${x.id}')">✏️ Edit</button><button onclick="mpAct('${x.id}','${hid?'publish':'unpublish'}')">${hid?'📢 Publish':'🙈 Unpublish'}</button><button onclick="if(confirm('Archive this product?'))mpAct('${x.id}','archive')">🗑 Archive</button></p></div></div>`}).join(''):'<p>No products found</p>'}
async function mpAct(id,act){
let r=await fetch('/api/shop/'+slug+'/product/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:act})});
let d=await r.json();if(!d.success){alert(d.message);if(d.upgrade)location.href='/shop-packages';return}mp()}
function mpEdit(id){
let x=mpList.find(p=>String(p.id)==String(id));if(!x)return;
let f=(k,l,v='',t='text')=>`<label style="font-weight:800">${l}<input id="e_${k}" type="${t}" value="${String(v??'').replace(/"/g,'&quot;')}" style="width:100%;padding:11px;margin:5px 0 10px;border:1px solid #dbeafe;border-radius:9px"></label>`;
$('mpEdit').innerHTML=`<div style="background:#fff;border:2px solid #0066ff;border-radius:14px;padding:18px;margin-top:14px"><h3>✏️ Edit Product</h3>
${f('name','Product Name',x.name||x.title)}${f('description','Description',x.description)}${f('price','Price',x.price,'number')}
${f('currency','Currency',x.currency||'UGX')}${f('category','Category',x.category)}${f('stock','Stock Quantity',x.stock??x.quantity??0,'number')}
${f('sku','SKU (optional)',x.sku)}${f('variations','Variations size, colour, model',Array.isArray(x.variations)?x.variations.join(', '):x.variations)}
${f('availability','Availability',x.availability||'In Stock')}
<button onclick="mpSave('${id}')" style="background:#0066ff;color:#fff;border:none;padding:13px 20px;border-radius:9px;font-weight:900">💾 Save</button></div>`;
$('mpEdit').scrollIntoView({behavior:'smooth'})}
async function mpSave(id){
let d={action:'edit'};['name','description','price','currency','category','stock','sku','variations','availability'].forEach(k=>d[k]=$('e_'+k).value);
let r=await fetch('/api/shop/'+slug+'/product/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
let x=await r.json();alert(x.success?'✅ Saved':x.message);if(x.success)mp()}
let mrList=[],mrProds=[];
async function mr(){$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading My Reels...';
mrList=await fetch('/api/sannlas/reels/user/'+slug).then(r=>r.json()).catch(()=>[]);
if(!Array.isArray(mrList))mrList=[];
mrProds=await fetch('/api/shop/'+slug+'/products').then(r=>r.json()).catch(()=>[]);
if(!Array.isArray(mrProds))mrProds=mrProds.products||[];mrRender()}
function mrCount(v){return Array.isArray(v)?v.length:Number(v||0)}
function mrOpts(sel){return `<option value="">🔗 No linked product</option>`+mrProds.filter(p=>!p.archived).map(p=>`<option value="${p.id}" ${String(p.id)==String(sel)?'selected':''}>${p.name||''}</option>`).join('')}
function mrRender(){
let t=k=>mrList.reduce((a,r)=>a+mrCount(r[k]),0);
$('panel').innerHTML=`<h2>🎬 My Reels (${mrList.length})</h2>
<p style="font-weight:900">👁 ${t('views')} views • ❤️ ${t('likes')} • 💬 ${t('comments_count')} • ↗️ ${t('shares')} • 👆 ${t('clicks')} product clicks • 🛒 ${t('buy_clicks')} Buy Now</p>
<div style="background:#fff;border:2px solid #0066ff;border-radius:14px;padding:16px;margin:12px 0"><h3>➕ Upload New Reel</h3>
<input id="mrFile" type="file" accept="video/mp4,video/quicktime,video/webm" style="width:100%;margin:8px 0">
<input id="mrCap" placeholder="Caption..." style="width:100%;padding:11px;margin:6px 0;border:1px solid #dbeafe;border-radius:9px">
<select id="mrProd" style="width:100%;padding:11px;margin:6px 0;border:1px solid #dbeafe;border-radius:9px">${mrOpts('')}</select>
<button onclick="location.href='/upload-reel'" style="background:#0066ff;color:#fff;border:none;padding:12px 18px;border-radius:9px;font-weight:900">⬆️ Upload for Moderation</button></div>
<input id="mrQ" placeholder="🔍 Search reels..." oninput="mrDraw()" style="width:100%;padding:11px;border:1px solid #dbeafe;border-radius:9px">
<div id="mrGrid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:12px"></div>`;mrDraw()}
function mrDraw(){
let q=($('mrQ')?.value||'').toLowerCase();
let list=mrList.filter(r=>(r.caption||'').toLowerCase().includes(q)||(r.product_name||'').toLowerCase().includes(q));
let badge=s=>({'published':'🟢 Published','pending_review':'⏳ Moderation','hidden':'🙈 Hidden','rejected':'🔴 Rejected'}[s]||s||'⏳ Moderation');
$('mrGrid').innerHTML=list.length?list.map(r=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;overflow:hidden">
<video src="${r.video_url||r.video||r.url||''}" controls playsinline style="width:100%;height:300px;object-fit:cover;background:#000"></video>
<div style="padding:12px"><b>${badge(r.is_hidden?'hidden':r.status)}</b><br>${r.caption||''}<br>
<small>🔗 ${(mrProds.find(p=>String(p.id)==String(r.product_id))||{}).name||'No product'}<br>👁 ${mrCount(r.views)} • ❤️ ${mrCount(r.likes)} • 💬 ${mrCount(r.comments_count)} • ↗️ ${mrCount(r.shares)}<br>👆 ${mrCount(r.clicks)} clicks • 🛒 ${mrCount(r.buy_clicks)} Buy Now</small>
<select id="link_${r.id}" style="width:100%;padding:9px;margin:8px 0;border:1px solid #dbeafe;border-radius:8px">${mrOpts(r.product_id)}</select>
<p style="display:flex;gap:6px;flex-wrap:wrap">
<button onclick="mrEdit('${r.id}')">✏️ Caption + Link</button>
${r.status=='published'&&!r.is_hidden?`<button onclick="mrAct('${r.id}','hide')">🙈 Hide</button>`:`<button onclick="mrAct('${r.id}','publish')" ${r.product_archived?'disabled':''}>📢 Publish</button>`}
<button onclick="if(confirm('Delete this reel?'))mrAct('${r.id}','delete')">🗑 Delete</button></p>
${r.product_id&&!r.product_archived?`<button onclick="mrBuy('${r.id}','${r.product_id}')" style="width:100%;background:#16a34a;color:#fff;border:none;padding:12px;border-radius:9px;font-weight:900">🛒 Buy Now</button>`:''}
</div></div>`).join(''):'<p>No reels yet. Upload your first one above 👆</p>'}
async function mrUpload(){
let f=$('mrFile').files[0];if(!f)return alert('Choose a video');
let fd=new FormData();fd.append('video',f);fd.append('caption',$('mrCap').value);fd.append('product_id',$('mrProd').value);
let r=await fetch('/api/shop/'+slug+'/reel/upload',{method:'POST',body:fd});let d=await r.json();
alert(d.message||(d.success?'✅ Uploaded':'Failed'));if(d.success)mr()}
async function mrAct(id,act){
let r=await fetch('/api/sannlas/reels/'+id+'/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:act,shop_slug:slug})});
let d=await r.json();alert(d.message||(d.success?'✅ Done':'Failed'));if(d.success)mr()}
async function mrEdit(id){
let r=mrList.find(x=>String(x.id)==String(id));
let cap=prompt('Edit caption:',r.caption||'');if(cap===null)return;
let x=await fetch('/api/sannlas/reels/'+id+'/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'edit',shop_slug:slug,caption:cap,product_id:$('link_'+id).value})});
let d=await x.json();alert(d.message||'✅ Saved');if(d.success)mr()}
async function mrBuy(rid,pid){
await fetch('/api/sannlas/reels/'+rid+'/track',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({type:'buy'})}).catch(()=>{});
location.href='/product/'+pid}
let moList=[],moCounts={},moFilter='ALL',moNew=0;
async function mo(){$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Orders...';
let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json()).catch(()=>({}));
moList=d.orders||[];moCounts=d.counts||{};moNew=d.new_count||0;moRender();
fetch('/api/shop/'+slug+'/orders/seen',{method:'POST'}).catch(()=>{})}
function moBadge(s){return {'PENDING':'🆕 New','NEW':'🆕 New','CONFIRMED':'✅ Confirmed','PACKED':'📦 Packed','SHIPPED':'🚚 Shipped','DELIVERED':'🎉 Delivered','CANCELLED':'❌ Cancelled'}[s]||s}
function moRender(){
let tabs=['ALL','PENDING','CONFIRMED','PACKED','SHIPPED','DELIVERED','CANCELLED'];
let c=s=>s=='ALL'?moList.length:(moCounts[s]||0)+(s=='PENDING'?(moCounts['NEW']||0):0);
$('panel').innerHTML=`<h2>🛒 Orders (${moList.length}) ${moNew?`🔔 ${moNew} new`:''}</h2>
<div style="display:flex;gap:6px;flex-wrap:wrap;margin:10px 0">${tabs.map(s=>`<button onclick="moFilter='${s}';moRender()" style="padding:9px 12px;border-radius:20px;border:1px solid #0066ff;font-weight:900;${moFilter==s?'background:#0066ff;color:#fff':'background:#fff;color:#0066ff'}">${s=='ALL'?'All':moBadge(s)} (${c(s)})</button>`).join('')}</div>
<input id="moQ" placeholder="🔍 Search ref, customer, phone, product..." oninput="moDraw()" style="width:100%;padding:11px;border:1px solid #dbeafe;border-radius:9px">
<div id="moGrid" style="display:grid;gap:12px;margin-top:12px"></div>`;moDraw()}
function moDraw(){
let q=($('moQ')?.value||'').toLowerCase();
let list=moList.filter(o=>{
let s=String(o.status||'PENDING').toUpperCase();if(s=='NEW')s='PENDING';
let txt=(o.tracking_id+' '+o.buyer_name+' '+o.buyer_phone+' '+(o.items||[]).map(i=>i.name).join(' ')).toLowerCase();
return (moFilter=='ALL'||s==moFilter)&&txt.includes(q)});
let next={'PENDING':['CONFIRMED','✅ Confirm Order'],'NEW':['CONFIRMED','✅ Confirm Order'],'CONFIRMED':['PACKED','📦 Mark Packed'],'PACKED':['SHIPPED','🚚 Mark Shipped'],'SHIPPED':['DELIVERED','🎉 Mark Delivered']};
$('moGrid').innerHTML=list.length?list.map(o=>{
let s=String(o.status||'PENDING').toUpperCase(),n=next[s];
let date=o.created_at?new Date(o.created_at).toLocaleString():'';
return `<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:14px">
<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px"><b>🧾 ${o.tracking_id||o.order_id||''}</b><b>${moBadge(s)}</b></div>
<small>📅 ${date}</small>
${(o.items||[]).map(i=>`<div style="display:flex;gap:10px;align-items:center;margin:10px 0"><img src="${i.image||''}" style="width:55px;height:55px;object-fit:cover;border-radius:10px"><div style="flex:1"><b>${i.name||i.product_name||''}</b><br><small>Qty: ${i.qty||i.quantity||1} × UGX ${Number(i.price||0).toLocaleString()}${i.size?' • Size: '+i.size:''}${i.color?' • '+i.color:''}</small></div><b>UGX ${(Number(i.price||0)*(i.qty||i.quantity||1)).toLocaleString()}</b></div>`).join('')}
<p style="font-weight:900">Total: UGX ${Number(o.total||o.amount||0).toLocaleString()}</p>
<div style="background:#f8fafc;border-radius:10px;padding:10px"><b>👤 ${o.buyer_name||''}</b><br>
📞 <a href="tel:${o.buyer_phone||''}">${o.buyer_phone||''}</a> • <a target="_blank" href="https://wa.me/${String(o.buyer_phone||'').replace(/[^0-9]/g,'')}">💬 WhatsApp</a><br>
📍 ${o.district||''}${o.address?', '+o.address:''}${o.buyer_email?'<br>✉️ '+o.buyer_email:''}</div>
<details style="margin-top:10px"><summary style="font-weight:900;cursor:pointer">🕐 Status History</summary>
${(o.status_history||[]).map(h=>`<div style="padding:6px 0;border-left:3px solid #0066ff;padding-left:10px;margin:6px 0"><b>${moBadge(String(h.status||'').toUpperCase())}</b><br><small>${h.at?new Date(h.at).toLocaleString():''} ${h.note||''}</small></div>`).join('')}</details>
<p style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">
${n?`<button onclick="moStatus('${o.tracking_id}','${n[0]}')" style="background:#0066ff;color:#fff;border:none;padding:12px 16px;border-radius:9px;font-weight:900">${n[1]}</button>`:''}
${['PENDING','NEW','CONFIRMED','PACKED'].includes(s)?`<button onclick="if(confirm('Cancel this order?'))moStatus('${o.tracking_id}','CANCELLED')" style="background:#fff;color:#dc2626;border:1px solid #dc2626;padding:12px 16px;border-radius:9px;font-weight:900">❌ Cancel</button>`:''}
<a href="/track/${o.tracking_id}" target="_blank" style="padding:12px 16px;border:1px solid #dbeafe;border-radius:9px;font-weight:900;text-decoration:none">🔎 Track</a></p></div>`}).join('')
:'<p>No orders here yet</p>'}
async function moStatus(tid,st){
let r=await fetch('/api/shop/'+slug+'/order/'+tid+'/status',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({status:st})});
let d=await r.json();alert(d.success?'✅ Order '+st:d.message);if(d.success)mo()}
function addCart(id,buy){
let p=prods.find(x=>String(x.id||x._id)==String(id));if(!p)return;
let cart=[];try{cart=JSON.parse(localStorage.getItem('sannlas_cart')||'[]')}catch(e){}
let ex=cart.find(x=>String(x.product_id||x.id)==String(id));
if(ex)ex.qty=(ex.qty||ex.quantity||1)+1,ex.quantity=ex.qty;
else cart.push({product_id:id,id:id,name:p.name||p.title,price:p.discount_price||p.price,image:p.image,qty:1,quantity:1,shop_slug:slug,shop_name:shop.business_name||shop.name,seller_email:shop.owner_email||shop.email});
localStorage.setItem('sannlas_cart',JSON.stringify(cart));localStorage.setItem('cart',JSON.stringify(cart));
if(buy)location.href='/product/'+id;else alert('🛒 Added to cart')}
function shareProd(id){
let p=prods.find(x=>String(x.id||x._id)==String(id))||{};
let url=location.origin+'/product/'+id;
navigator.share?navigator.share({title:p.name||p.title||'Product',text:'Check this on SANNLAS',url}):(navigator.clipboard.writeText(url),alert('🔗 Product link copied!'))}
function enquire(id){
let p=prods.find(x=>String(x.id||x._id)==String(id))||{};
msgForm(p)}
function enquireShop(){msgForm(null)}
function msgForm(p){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let panel=$('panel');panel.style.display='block';
let me={};try{me=JSON.parse(localStorage.getItem('sannlas_user')||'{}')}catch(e){}
window._msgProd=p;
panel.innerHTML=`<button onclick="tab('p')" style="padding:10px 14px;border-radius:9px;font-weight:900">← Back</button>
<h2>💬 ${p?'Ask about product':'Message shop'}</h2>
${p?`<div style="display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #dbeafe;border-radius:12px;padding:12px"><img src="${p.image||''}" style="width:70px;height:70px;object-fit:cover;border-radius:10px"><b>${p.name||p.title||''}</b></div>`:''}
<input id="msgName" placeholder="Your name" value="${me.name||''}" style="width:100%;padding:12px;margin:8px 0;border:1px solid #dbeafe;border-radius:9px">
<input id="msgPhone" placeholder="Phone / WhatsApp" value="${me.phone||''}" style="width:100%;padding:12px;margin:8px 0;border:1px solid #dbeafe;border-radius:9px">
<input id="msgEmail" placeholder="Email (optional)" value="${me.email||''}" style="width:100%;padding:12px;margin:8px 0;border:1px solid #dbeafe;border-radius:9px">
<textarea id="msgText" rows="4" placeholder="Write your question..." style="width:100%;padding:12px;margin:8px 0;border:1px solid #dbeafe;border-radius:9px"></textarea>
<button onclick="sendMsg()" style="width:100%;background:#0066ff;color:#fff;border:none;padding:14px;border-radius:10px;font-weight:900">📩 Send Message</button>
<p><a target="_blank" href="https://wa.me/${(shop.phone||'').replace(/[^0-9]/g,'')}">Or chat on WhatsApp</a></p>`}
async function sendMsg(){
let p=window._msgProd;
let r=await fetch('/api/shop/'+slug+'/message',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
name:$('msgName').value,phone:$('msgPhone').value,email:$('msgEmail').value,message:$('msgText').value,
product_id:p?(p.id||p._id):null,product_name:p?(p.name||p.title):null,product_image:p?p.image:null})}).then(x=>x.json()).catch(()=>({}));
alert(r.success?'✅ Message sent. Shop will reply soon.':'❌ '+(r.message||'Failed'));if(r.success)tab('p')}
async function prodReels(id){
let p=prods.find(x=>String(x.id||x._id)==String(id))||{};
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let panel=$('panel');panel.style.display='block';panel.innerHTML='⏳ Loading product reels...';
let d=await fetch('/api/sannlas/reels/product/'+id).then(r=>r.json()).catch(()=>({}));
let list=d.reels||[];
panel.innerHTML=`<button onclick="tab('p')" style="padding:10px 14px;border-radius:9px;font-weight:900">← Back to Products</button>
<h2>🎬 Reels: ${p.name||p.title||''}</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px">
${list.length?list.map(r=>`<div style="background:#fff;border-radius:14px;overflow:hidden"><video src="${r.video_url}" controls playsinline style="width:100%;height:320px;object-fit:cover;background:#000"></video><div style="padding:12px">${r.caption||''}<br><small>👁 ${r.views||0} • ❤️ ${r.likes||0}</small><button onclick="addCart('${id}',true)" style="width:100%;margin-top:8px;background:#16a34a;color:#fff;border:none;padding:12px;border-radius:9px;font-weight:900">🛒 Buy Now</button></div></div>`).join(''):'<p>No reels linked to this product yet</p>'}</div>`}
async function prodReviews(id){
let p=prods.find(x=>String(x.id||x._id)==String(id))||{};
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let panel=$('panel');panel.style.display='block';panel.innerHTML='⏳ Loading reviews...';
let d=await fetch('/api/product/'+id+'/reviews').then(r=>r.json()).catch(()=>({}));
let me={};try{me=JSON.parse(localStorage.getItem('sannlas_user')||'{}')}catch(e){}
panel.innerHTML=`<button onclick="tab('p')" style="padding:10px 14px;border-radius:9px;font-weight:900">← Back to Products</button>
<h2>⭐ Reviews: ${p.name||p.title||''}</h2>
<p style="font-weight:900">${d.average||0} / 5 • ${d.count||0} verified reviews</p>
<div style="display:grid;gap:10px">${(d.reviews||[]).length?d.reviews.map(r=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:12px;padding:14px"><b>${'★'.repeat(r.rating)}${'☆'.repeat(5-r.rating)}</b> ${r.buyer_name||'Customer'} <span style="color:#16a34a;font-weight:900">✔ Verified Buyer</span><br>${r.comment||''}<br><small>${r.created_at?new Date(r.created_at).toLocaleDateString():''}</small></div>`).join(''):'<p>No reviews yet</p>'}</div>
<div id="rvForm" style="background:#fff;border:2px solid #f59e0b;border-radius:14px;padding:16px;margin-top:14px;${ownerView?'display:none':''}"><h3>✍️ Write Review</h3>
<p><small>Only after your order is <b>Delivered</b>. Use same phone/email from order.</small></p>
<input id="rvName" placeholder="Your name" value="${me.name||''}" style="width:100%;padding:11px;margin:6px 0;border:1px solid #dbeafe;border-radius:9px">
<input id="rvPhone" placeholder="Phone used to order" value="${me.phone||''}" style="width:100%;padding:11px;margin:6px 0;border:1px solid #dbeafe;border-radius:9px">
<input id="rvEmail" placeholder="Email used to order (optional)" value="${me.email||''}" style="width:100%;padding:11px;margin:6px 0;border:1px solid #dbeafe;border-radius:9px">
<select id="rvRating" style="width:100%;padding:11px;margin:6px 0;border:1px solid #dbeafe;border-radius:9px"><option value="5">★★★★★ Excellent</option><option value="4">★★★★☆ Good</option><option value="3">★★★☆☆ Okay</option><option value="2">★★☆☆☆ Poor</option><option value="1">★☆☆☆☆ Bad</option></select>
<textarea id="rvComment" placeholder="How was the product?" style="width:100%;padding:11px;margin:6px 0;border:1px solid #dbeafe;border-radius:9px"></textarea>
<button onclick="submitReview('${id}')" style="background:#f59e0b;color:#fff;border:none;padding:13px 20px;border-radius:9px;font-weight:900">⭐ Publish Review</button></div>`}
async function submitReview(id){
let r=await fetch('/api/product/'+id+'/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:$('rvName').value,phone:$('rvPhone').value,email:$('rvEmail').value,rating:$('rvRating').value,comment:$('rvComment').value})});
let d=await r.json();alert(d.message);if(d.success)prodReviews(id)}
async function ms(days,from,to){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Statistics...';
let url='/api/shop/'+slug+'/statistics';
if(from&&to)url+='?from='+from+'&to='+to;
else if(days){let d=new Date(Date.now()-days*864e5);url+='?from='+d.toISOString().slice(0,10)}
let s=await fetch(url).then(r=>r.json()).catch(()=>({}));
let full=await fetch(url.replace('/statistics','/statistics/full')).then(r=>r.json()).catch(()=>({}));s={...s,...full};
let card=(t,v,sub='')=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px"><div style="color:#555;font-weight:800;font-size:13px">${t}</div><b style="font-size:26px">${v}</b><div style="color:#666">${sub}</div></div>`;
let prod=(t,x,v)=>card(t,x?`<img src="${x.image||''}" style="width:100%;height:120px;object-fit:cover;border-radius:10px">`:'—',x?`${x.name||x.title||''}<br>${v}`:'No data yet');
let maxO=Math.max(1,...(s.daily||[]).map(d=>d.orders));
p.innerHTML=`<h2>📊 Statistics</h2>
<p style="display:flex;gap:6px;flex-wrap:wrap"><button onclick="ms(7)" style="padding:11px 16px;border-radius:9px;font-weight:900">7 Days</button>
<button onclick="ms(30)" style="padding:11px 16px;border-radius:9px;font-weight:900">30 Days</button>
<input type="date" id="msFrom" style="padding:10px;border:1px solid #dbeafe;border-radius:9px">
<input type="date" id="msTo" style="padding:10px;border:1px solid #dbeafe;border-radius:9px">
<button onclick="ms(0,$('msFrom').value,$('msTo').value)" style="background:#0066ff;color:#fff;border:none;padding:11px 16px;border-radius:9px;font-weight:900">Custom Range</button></p>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px">
${card('👁 TOTAL SHOP VIEWS',s.shop_views||$('views').innerText||0)}
${card('👀 TOTAL PRODUCT VIEWS',s.product_views||0)}
${card('🛒 ORDERS RECEIVED',s.total_orders||0,'All time: '+(s.all_time_orders||0))}
${card('💬 CUSTOMER ENQUIRIES',s.enquiries||0,(s.unread_enquiries||0)+' unread')}
${card('💰 DELIVERED REVENUE','UGX '+Number(s.revenue||0).toLocaleString())}
${card('📅 LAST 7 DAYS',(s.seven_day?.orders||0)+' orders','UGX '+Number(s.seven_day?.revenue||0).toLocaleString()+' • '+(s.seven_day?.delivered||0)+' delivered')}
${card('📅 LAST 30 DAYS',(s.thirty_day?.orders||0)+' orders','UGX '+Number(s.thirty_day?.revenue||0).toLocaleString()+' • '+(s.thirty_day?.delivered||0)+' delivered')}
${prod('🔥 MOST VIEWED PRODUCT',s.most_viewed,(s.most_viewed?.views||0)+' views')}
${prod('🏆 MOST ORDERED PRODUCT',s.most_ordered,(s.most_ordered?.units_ordered||0)+' units ordered')}
</div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>📈 Orders Per Day</h3>
${(s.daily||[]).length?s.daily.map(d=>`<div style="display:flex;gap:8px;align-items:center;margin:6px 0"><span style="width:95px;font-size:12px">${d.date}</span><div style="flex:1;background:#dbeafe;border-radius:8px"><div style="width:${d.orders/maxO*100}%;background:#0066ff;color:#fff;border-radius:8px;padding:4px 8px;font-weight:900">${d.orders}</div></div><span style="font-size:12px">UGX ${Number(d.revenue).toLocaleString()}</span></div>`).join(''):'<p>No orders in this period</p>'}</div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:12px">
${card('👁 SHOP VIEWS TODAY',s.views_daily||0)}${card('👁 SHOP VIEWS 7 DAYS',s.views_weekly||0)}${card('👁 SHOP VIEWS 30 DAYS',s.views_monthly||0)}
${card('⏳ PENDING ORDERS',(s.status_counts?.PENDING||0)+(s.status_counts?.NEW||0)+(s.status_counts?.CONFIRMED||0)+(s.status_counts?.PACKED||0)+(s.status_counts?.SHIPPED||0))}
${card('✅ COMPLETED ORDERS',s.status_counts?.DELIVERED||0)}${card('❌ CANCELLED ORDERS',s.status_counts?.CANCELLED||0)}
${card('👥 CUSTOMERS',s.customers_total||0,(s.repeat_customers||0)+' repeat • '+(s.followers||0)+' followers')}
${card('🎬 REEL VIEWS',s.reels?.views||0,(s.reels?.count||0)+' reels • ❤️ '+(s.reels?.likes||0)+' • 💬 '+(s.reels?.comments||0))}
${card('👆 REEL → PRODUCT CLICKS',s.reels?.clicks||0,'🛒 '+(s.reels?.buy_clicks||0)+' Buy Now clicks')}
</div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px;overflow-x:auto"><h3>📦 Product Performance Comparison</h3>
<table style="width:100%;border-collapse:collapse;font-size:13px"><tr style="text-align:left"><th>Product</th><th>Views</th><th>Units Ordered</th><th>Sold</th><th>Revenue</th><th>Conversion</th></tr>
${(s.product_table||[]).map(p=>`<tr style="border-top:1px solid #e5edf9"><td style="padding:8px"><img src="${p.image||''}" style="width:38px;height:38px;object-fit:cover;border-radius:8px;vertical-align:middle"> ${p.name||''}</td><td>${p.views}</td><td>${p.units}</td><td>${p.sold}</td><td>UGX ${Number(p.revenue).toLocaleString()}</td><td>${p.conversion}%</td></tr>`).join('')||'<tr><td>No products</td></tr>'}</table></div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>👥 Top Customers</h3>
${(s.top_customers||[]).map(c=>`<p><b>${c.name||''}</b> ${c.phone||''} • ${c.orders} orders • UGX ${Number(c.spent).toLocaleString()} spent</p>`).join('')||'<p>No customers in this period</p>'}</div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>🕒 Recent Shop Activity</h3>
${(s.activities||[]).map(a=>`<p>${a.text} <span style="color:#888">${a.at?new Date(a.at).toLocaleString():''}</span></p>`).join('')||'<p>No activity in this period</p>'}</div>`}
async function md(){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Shop Design...';
let d=await fetch('/api/shop/'+slug+'/design').then(r=>r.json()).catch(()=>({}));
let inp=(id,label,val='',type='text')=>`<label style="display:block;margin:10px 0"><b>${label}</b><input id="${id}" type="${type}" value="${String(val||'').replaceAll('"','&quot;')}" style="width:100%;padding:11px;border:1px solid #cbd5e1;border-radius:9px;margin-top:5px"></label>`;
let sel=(id,label,opts,val)=>`<label style="display:block;margin:10px 0"><b>${label}</b><select id="${id}" style="width:100%;padding:11px;border:1px solid #cbd5e1;border-radius:9px;margin-top:5px">${opts.map(o=>`<option ${o==val?'selected':''}>${o}</option>`).join('')}</select></label>`;
let chk=(id,label,val)=>`<label style="display:block;margin:10px 0"><input id="${id}" type="checkbox" ${val!==false?'checked':''}> <b>${label}</b></label>`;
p.innerHTML=`<h2>🎨 Shop Design</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px">
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px">
<h3>Shop Identity</h3>
${inp('d_name','1. Shop name',d.business_name)}
<label><b>2. Shop logo</b><input id="d_logo_file" type="file" accept="image/*" style="width:100%;margin:6px 0"></label><img id="d_logo_img" src="${d.logo||''}" style="width:80px;height:80px;object-fit:cover;border-radius:50%">
<label style="display:block;margin-top:10px"><b>3. Cover / banner</b><input id="d_banner_file" type="file" accept="image/*" style="width:100%;margin:6px 0"></label><img id="d_banner_img" src="${d.banner||''}" style="width:100%;height:110px;object-fit:cover;border-radius:10px">
${inp('d_desc','4. Short description',d.description)}
<label><b>5. About the shop</b><textarea id="d_about" rows="4" style="width:100%;padding:11px;border:1px solid #cbd5e1;border-radius:9px">${d.about||''}</textarea></label>
<h3>Business Information</h3>
${sel('d_cat','6. Business category',['Fashion','Beauty','Electronics','Home','Food','Health','Services','Other'],d.category)}
${inp('d_subcat','7. Business subcategory',d.subcategory)}
${inp('d_phone','8. Shop telephone',d.phone,'tel')}
${sel('d_contact','9. Customer contact method',['WhatsApp','Phone Call','Chat','WhatsApp + Chat'],d.contact_method)}
${inp('d_location','10. Physical location',d.location)}
${sel('d_days','11. Opening days',['Mon - Sat','Mon - Sun','Mon - Fri','Every Day'],d.opening_days)}
${inp('d_hours','12. Opening hours e.g. 8:00 AM - 9:00 PM',d.opening_hours)}
</div>
<div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px">
<h3>Shop Appearance</h3>
${sel('d_template','13. Template',['Classic','Modern','Bold'],d.template)}
${inp('d_color','14. Theme colour',d.theme_color||'#2563eb','color')}
${chk('d_featured','15. Featured products section',d.show_featured)}
${chk('d_categories','16. Product category display',d.show_categories)}
${chk('d_contact_area','17. Shop contact / action area',d.show_contact)}
${sel('d_layout','18. Layout',['Grid','List','Large Cards'],d.layout)}
<button onclick="saveDesign(false)" style="width:100%;padding:13px;background:#2563eb;color:#fff;border:0;border-radius:10px;font-weight:800">💾 Save Design</button>
</div>
<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px">
<h3>Preview & Publishing</h3>
<div style="display:flex;gap:8px"><button onclick="previewDesign('mobile')" style="flex:1;padding:11px;border-radius:9px">📱 Mobile Preview</button>
<button onclick="previewDesign('desktop')" style="flex:1;padding:11px;border-radius:9px">🖥 Desktop Preview</button></div>
<div id="d_preview" style="margin-top:12px"></div>
<p><b>23. Public shop URL</b><br><a href="/shop/${slug}" target="_blank">${location.origin}/shop/${slug}</a></p>
<div style="display:flex;gap:8px">
<button onclick="saveDesign(true)" style="flex:1;padding:12px;background:#16a34a;color:#fff;border:0;border-radius:10px;font-weight:800">🚀 22. Publish Shop</button>
<button onclick="shareShop()" style="flex:1;padding:12px;background:#f59e0b;color:#fff;border:0;border-radius:10px;font-weight:800">🔗 24. Share Shop Link</button></div>
<p id="d_status">${d.published?'✅ Published':'⚠️ Not published yet'}</p>
</div></div></div>`;
window._design=d;
let read=(fileId,imgId,key)=>{let f=$(fileId);if(f)f.onchange=()=>{let r=new FileReader();r.onload=()=>{window._design[key]=r.result;$(imgId).src=r.result;previewDesign('mobile')};r.readAsDataURL(f.files[0])}};
read('d_logo_file','d_logo_img','logo');read('d_banner_file','d_banner_img','banner');
previewDesign('mobile');
}
function designData(publish){return{business_name:$('d_name').value,logo:window._design.logo||'',banner:window._design.banner||'',
description:$('d_desc').value,about:$('d_about').value,category:$('d_cat').value,subcategory:$('d_subcat').value,
phone:$('d_phone').value,contact_method:$('d_contact').value,location:$('d_location').value,opening_days:$('d_days').value,
opening_hours:$('d_hours').value,template:$('d_template').value,theme_color:$('d_color').value,
show_featured:$('d_featured').checked,show_categories:$('d_categories').checked,show_contact:$('d_contact_area').checked,
layout:$('d_layout').value,published:publish?true:!!window._design.published}}
async function saveDesign(publish){
let d=designData(publish);
let r=await fetch('/api/shop/'+slug+'/design',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(x=>x.json()).catch(()=>({}));
alert(r.success?(publish?'🚀 Shop published':'✅ Design saved'):'❌ '+(r.error||'Failed'));
if(r.success){window._design={...window._design,...d};$('d_status').innerText=d.published?'✅ Published':'⚠️ Not published yet'}}
function previewDesign(mode){let d=designData(false),w=mode=='mobile'?'360px':'100%';
$('d_preview').innerHTML=`<div style="max-width:${w};margin:auto;border:2px solid #e2e8f0;border-radius:16px;overflow:hidden">
<div style="height:110px;background:${d.theme_color} url(${d.banner}) center/cover"></div>
<div style="padding:14px;text-align:${d.template=='Bold'?'center':'left'}">
<img src="${d.logo}" style="width:64px;height:64px;border-radius:${d.template=='Modern'?'16px':'50%'};object-fit:cover;margin-top:-42px;border:3px solid #fff;background:#fff">
<h3 style="margin:6px 0;color:${d.theme_color}">${d.business_name||'Shop Name'}</h3>
<p>${d.description||''}</p><small>${d.category} • ${d.subcategory}<br>📍 ${d.location} • 🕒 ${d.opening_days} ${d.opening_hours}</small>
${d.show_contact?`<div style="display:flex;gap:8px;margin-top:10px"><button style="flex:1;padding:10px;background:${d.theme_color};color:#fff;border:0;border-radius:9px">💬 ${d.contact_method}</button><button style="flex:1;padding:10px;border-radius:9px">📞 ${d.phone}</button></div>`:''}
${d.show_categories?'<p>🏷 Categories shown</p>':''}${d.show_featured?'<p>⭐ Featured products shown</p>':''}
<small>Template: ${d.template} • Layout: ${d.layout}</small></div></div>`}
async function shareShop(){let url=location.origin+'/shop/'+slug;
if(navigator.share)await navigator.share({title:document.title,url});
else{await navigator.clipboard.writeText(url);alert('🔗 Shop link copied')}}
let catFilter='';
function applyDesign(isOwner){
let c=shop.theme_color||'#0066ff',banner=document.querySelector('.banner');
let st=shop.settings||{};
if(!isOwner&&(st.visibility=='Private'||st.visibility=='Vacation Mode'||st.temporarily_closed)){
document.body.insertAdjacentHTML('afterbegin','<div style="background:#dc2626;color:#fff;text-align:center;padding:12px;font-weight:900">'+(st.closed_message||'⚠️ Shop temporarily closed')+'</div>')}
if(!isOwner&&st.show_phone===false)document.querySelectorAll('a[href^="tel:"],a[href*="wa.me"]').forEach(a=>a.style.display='none');
banner.style.background=shop.banner?`url(${shop.banner}) center/cover`:`linear-gradient(100deg,${c} 45%,#38bdf8)`;
if(shop.logo)$('avatar').innerHTML=`<img src="${shop.logo}">`;
$('avatar').style.borderColor=c;
$('avatar').style.borderRadius=shop.template=='Modern'?'24px':'50%';
document.querySelector('.shopname').style.textAlign=shop.template=='Bold'?'center':'left';
if(shop.template=='Bold')document.querySelector('.profile').style.textAlign='center';
$('meta').innerHTML='📍 '+(shop.category||'Official Store')+(shop.subcategory?' • '+shop.subcategory:'')+' • '+(shop.location||'Kampala, Uganda')+'<br>'+(shop.description||'')+(shop.about?'<br>'+shop.about:'')+'<br>🕒 '+(shop.opening_days||'')+' '+(shop.opening_hours||'');
if(!isOwner&&shop.show_contact===false)$('actions').style.display='none';
document.querySelectorAll('.follow,.view').forEach(b=>b.style.background=c);
let g=$('grid');
g.style.gridTemplateColumns=shop.layout=='List'?'1fr':shop.layout=='Large Cards'?'repeat(auto-fit,minmax(280px,1fr))':'';
let cats=[...new Set(prods.map(p=>p.category).filter(Boolean))];
let feat=[...prods].sort((a,b)=>(b.sold||0)-(a.sold||0)).slice(0,4);
$('designExtra').innerHTML=
(shop.show_categories!==false&&cats.length?`<div style="display:flex;gap:8px;flex-wrap:wrap;margin:10px 0"><button onclick="catFilter='';render();applyDesign(${isOwner})" style="padding:9px 14px;border-radius:20px;border:1px solid ${c};font-weight:900">All</button>${cats.map(x=>`<button onclick="catFilter='${x}';render();applyDesign(${isOwner})" style="padding:9px 14px;border-radius:20px;border:1px solid ${c};font-weight:900;${catFilter==x?`background:${c};color:#fff`:''}">${x}</button>`).join('')}</div>`:'')+
(shop.show_featured!==false&&feat.length?`<h3>⭐ Featured Products</h3><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:12px">${feat.map(p=>`<a href="/product/${p.id||p._id}" style="background:#fff;border:1px solid #dbeafe;border-radius:12px;overflow:hidden;text-decoration:none;color:#111"><img src="${p.image||''}" style="width:100%;height:110px;object-fit:cover"><div style="padding:9px"><b>${p.name||p.title||''}</b><br>UGX ${Number(p.discount_price||p.price||0).toLocaleString()}</div></a>`).join('')}</div>`:'');
}
async function mset(){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Settings...';
let s=await fetch('/api/shop/'+slug+'/settings').then(r=>r.json()).catch(()=>({}));
let act=await fetch('/api/shop/'+slug+'/overview').then(r=>r.json()).catch(()=>({}));
window._set=s;
let inp=(id,label,val='',type='text')=>`<label style="display:block;margin:9px 0"><b>${label}</b><input id="${id}" type="${type}" value="${String(val??'').replaceAll('"','&quot;')}" style="width:100%;padding:11px;border:1px solid #cbd5e1;border-radius:9px;margin-top:4px"></label>`;
let sel=(id,label,opts,val)=>`<label style="display:block;margin:9px 0"><b>${label}</b><select id="${id}" style="width:100%;padding:11px;border:1px solid #cbd5e1;border-radius:9px;margin-top:4px">${opts.map(o=>`<option ${o==val?'selected':''}>${o}</option>`).join('')}</select></label>`;
let chk=(id,label,val)=>`<label style="display:block;margin:9px 0"><input id="${id}" type="checkbox" ${val?'checked':''}> <b>${label}</b></label>`;
let box=(t,body)=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>${t}</h3>${body}</div>`;
p.innerHTML=`<h2>⚙️ Shop Settings</h2>
${box('1. Shop Information',inp('s_name','Shop name',s.business_name)+inp('s_desc','Description',s.description)+sel('s_cat','Category',['Fashion','Beauty','Electronics','Home','Food','Health','Services','Other'],s.category))}
${box('2. Shop Contact',inp('s_phone','Phone / WhatsApp',s.phone,'tel')+inp('s_email','Business email',s.business_email,'email')+sel('s_contact','Preferred contact',['WhatsApp','Phone Call','Chat','WhatsApp + Chat'],s.contact_method))}
${box('3. Shop Location',inp('s_location','Location',s.location)+inp('s_district','District',s.district)+inp('s_address','Street / Building',s.address)+inp('s_map','Google Maps link',s.map_link))}
${box('4. Opening Hours',sel('s_days','Opening days',['Mon - Sat','Mon - Sun','Mon - Fri','Every Day'],s.opening_days)+inp('s_hours','Opening hours',s.opening_hours)+chk('s_closed','Temporarily closed',s.temporarily_closed)+inp('s_closed_msg','Closed message',s.closed_message))}
${box('5. Product Availability',sel('s_avail','Default availability',['In Stock','Pre-Order','Out of Stock'],s.default_availability)+chk('s_show_out','Show out-of-stock products',s.show_out_of_stock!==false)+chk('s_preorder','Allow pre-orders',s.allow_preorder))}
${box('6. Stock Management',chk('s_track','Track stock quantities',s.track_stock!==false)+inp('s_low','Low stock alert at',s.low_stock_threshold||5,'number')+chk('s_autohide','Auto-hide when stock is 0',s.auto_hide_out))}
${box('7. Order Management',chk('s_autoconfirm','Auto-confirm new orders',s.auto_confirm)+inp('s_minorder','Minimum order UGX',s.min_order||0,'number')+inp('s_delivery_areas','Delivery areas',s.delivery_areas)+inp('s_delivery_fee','Delivery fee UGX',s.delivery_fee||0,'number')+chk('s_pickup','Allow customer pickup',s.allow_pickup)+sel('s_payment','Payment methods',['Cash on Delivery','Mobile Money','Cash + Mobile Money'],s.payment_methods)+inp('s_cancel_hours','Cancellation window hours',s.cancel_hours||2,'number'))}
${box('8. Customer Communication',inp('s_welcome','Welcome message',s.welcome_message)+inp('s_autoreply','Auto-reply message',s.auto_reply)+sel('s_response','Response time',['Within 1 hour','Within 3 hours','Within 24 hours'],s.response_time))}
${box('9. Notification Preferences',chk('s_n_orders','New orders',s.notify_orders!==false)+chk('s_n_msg','Customer messages',s.notify_messages!==false)+chk('s_n_reviews','New reviews',s.notify_reviews!==false)+chk('s_n_low','Low stock',s.notify_low_stock!==false)+chk('s_n_sub','Subscription expiry',s.notify_subscription!==false)+chk('s_n_wa','WhatsApp notifications',s.notify_whatsapp)+chk('s_n_email','Email notifications',s.notify_email))}
${box('10. Shop Visibility',sel('s_visibility','Visibility',['Public','Private','Vacation Mode'],s.visibility||'Public')+chk('s_search','Show in search & All Shops',s.show_in_search!==false)+chk('s_published','Shop published',s.published))}
${box('11. Shop Ownership',`<p><b>Owner:</b> ${s.owner_name||''}<br><b>Email:</b> ${s.owner_email||''}<br><b>Shop URL:</b> /shop/${slug}</p>`+inp('s_transfer','Transfer shop to email (request)',s.transfer_email,'email'))}
${box('12. Account Security',chk('s_2fa','Two-factor authentication',s.two_factor)+chk('s_login_alerts','Login alerts',s.login_alerts!==false)+`<p><a href="/forgot-password">🔑 Change password</a></p>`)}
${box('13. Privacy',chk('s_show_phone','Show phone publicly',s.show_phone!==false)+chk('s_show_email','Show email publicly',s.show_email)+chk('s_show_location','Show exact location',s.show_location!==false))}
${box('14. Shop Reporting',`<p style="display:flex;gap:8px;flex-wrap:wrap"><button onclick="exportCSV('orders')" style="padding:12px;border-radius:9px;font-weight:900">⬇️ Orders CSV</button><button onclick="exportCSV('products')" style="padding:12px;border-radius:9px;font-weight:900">⬇️ Products CSV</button><button onclick="ms(30)" style="padding:12px;border-radius:9px;font-weight:900">📊 Statistics Report</button></p>`)}
${box('15. Business Verification',`<p style="font-size:18px"><b>${s.verified?'✔ Verified':'⚠️ '+s.verification_status}</b></p><p>Submit business documents to SANNLAS support for verification badge.</p>`)}
${box('16. Help & Support',`<p><a href="/chat">💬 Message Support</a><br><a href="/shop-packages">👑 Subscription Help</a><br><a href="/sell?mode=form">📦 Selling Help</a></p>`)}
${box('17. Shop Activity Records',(act.activities||[]).slice(0,15).map(a=>`<p>${a.description||a.title||a.text||a} <span style="color:#888">${a.created_at?new Date(a.created_at).toLocaleString():a.at?new Date(a.at).toLocaleString():''}</span></p>`).join('')||'<p>No activity records yet</p>')}
<button onclick="saveSettings()" style="width:100%;margin:16px 0;padding:15px;background:#0066ff;color:#fff;border:0;border-radius:11px;font-weight:900;font-size:16px">💾 Save All Settings</button>`;
}
async function saveSettings(){
let v=id=>$(id).value,c=id=>$(id).checked;
let d={business_name:v('s_name'),description:v('s_desc'),category:v('s_cat'),phone:v('s_phone'),business_email:v('s_email'),contact_method:v('s_contact'),
location:v('s_location'),district:v('s_district'),address:v('s_address'),map_link:v('s_map'),opening_days:v('s_days'),opening_hours:v('s_hours'),
temporarily_closed:c('s_closed'),closed_message:v('s_closed_msg'),default_availability:v('s_avail'),show_out_of_stock:c('s_show_out'),allow_preorder:c('s_preorder'),
track_stock:c('s_track'),low_stock_threshold:v('s_low'),auto_hide_out:c('s_autohide'),auto_confirm:c('s_autoconfirm'),min_order:v('s_minorder'),
delivery_areas:v('s_delivery_areas'),delivery_fee:v('s_delivery_fee'),allow_pickup:c('s_pickup'),payment_methods:v('s_payment'),cancel_hours:v('s_cancel_hours'),
welcome_message:v('s_welcome'),auto_reply:v('s_autoreply'),response_time:v('s_response'),notify_orders:c('s_n_orders'),notify_messages:c('s_n_msg'),
notify_reviews:c('s_n_reviews'),notify_low_stock:c('s_n_low'),notify_subscription:c('s_n_sub'),notify_whatsapp:c('s_n_wa'),notify_email:c('s_n_email'),
visibility:v('s_visibility'),show_in_search:c('s_search'),published:c('s_published'),transfer_email:v('s_transfer'),two_factor:c('s_2fa'),
login_alerts:c('s_login_alerts'),show_phone:c('s_show_phone'),show_email:c('s_show_email'),show_location:c('s_show_location')};
let r=await fetch('/api/shop/'+slug+'/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(x=>x.json()).catch(()=>({}));
alert(r.success?'✅ Settings saved':'❌ '+(r.error||'Failed'))}
async function exportCSV(type){
let rows=[];
if(type=='orders'){let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json()).catch(()=>({}));
rows=[['Ref','Customer','Phone','Total','Status','Date'],...(d.orders||[]).map(o=>[o.tracking_id,o.buyer_name,o.buyer_phone,o.total,o.status,o.created_at])]}
else{rows=[['Name','Price','Stock','Views','Sold','Category'],...prods.map(p=>[p.name||p.title,p.discount_price||p.price,p.stock??p.quantity,p.views||0,p.sold||0,p.category||''])]}
let csv=rows.map(r=>r.map(x=>'"'+String(x??'').replaceAll('"','""')+'"').join(',')).join('\n');
let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download=slug+'-'+type+'.csv';a.click()}
async function msub(){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Subscription...';
let d=await fetch('/api/shop/'+slug+'/subscription').then(r=>r.json()).catch(()=>({}));
let s=d.shop||{},pay=d.payments||[];
let exp=s.expiry_date||s.subscription_expiry||s.expires_at||'';
if(!exp)exp=(1797552000+2592000)*1000;
if(exp&&!isNaN(exp))exp=Number(exp)<1e12?Number(exp)*1000:Number(exp);
let start=s.subscription_start||s.start_date||s.created_at||'';
if(start&&!isNaN(start))start=Number(start)<1e12?Number(start)*1000:Number(start);
if(!start)start=exp-30*864e5;
let days=Math.ceil((new Date(exp)-Date.now())/864e5);
let status=days<0?'🔴 EXPIRED':days<=7?'🟠 EXPIRING SOON':'🟢 ACTIVE';
let used=d.active_products??prods.length,limit=20,pct=Math.min(100,used/limit*100);
let card=(t,v,sub='')=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px"><div style="color:#555;font-weight:800;font-size:13px">${t}</div><b style="font-size:24px">${v}</b><div style="color:#666">${sub}</div></div>`;
let box=(t,b)=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px;margin-top:12px"><h3>${t}</h3>${b}</div>`;
let hist=s.subscription_history||s.package_history||[];
p.innerHTML=`<h2>👑 Subscription</h2>
${days<=7?`<p style="background:${days<0?'#fee2e2':'#fef9c3'};padding:14px;border-radius:11px;font-weight:900">🔔 ${days<0?'Subscription expired. Renew to keep shop active.':'Expiry notification: '+days+' days remaining'}</p>`:''}
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px">
${card('1. CURRENT PACKAGE','⭐ BASIC SHOP')}
${card('2. PRICE','UGX 10,000','per month')}
${card('3. STATUS',status)}
${card('4. START DATE',start?new Date(start).toDateString():'—')}
${card('5. EXPIRY DATE',new Date(exp).toDateString(),days<0?'Expired':days+' days remaining')}
${card('13. ACTIVE PRODUCTS',used+' / '+limit,Math.max(0,limit-used)+' slots remaining',)}
</div>
<div style="height:12px;background:#dbeafe;border-radius:9px;margin-top:12px"><div style="height:12px;width:${pct}%;background:${pct>=90?'#dc2626':'#0066ff'};border-radius:9px"></div></div>
${box('7-10. Renew / Upgrade / Packages',`<p style="display:flex;gap:8px;flex-wrap:wrap">
<button onclick="location.href='/shop-packages?renew=basic&shop=${slug}'" style="background:#16a34a;color:#fff;border:none;padding:14px 18px;border-radius:10px;font-weight:900">🔄 8. Renew Subscription</button>
<button onclick="location.href='/shop-packages?upgrade=1&shop=${slug}'" style="background:#f59e0b;color:#fff;border:none;padding:14px 18px;border-radius:10px;font-weight:900">⬆️ 9. Upgrade Package</button>
<button onclick="location.href='/shop-packages'" style="background:#0066ff;color:#fff;border:none;padding:14px 18px;border-radius:10px;font-weight:900">👑 10. View Available Packages</button></p>`)}
${box('11-12. Package Benefits & Limits',`<p>✅ 20 active products<br>✅ Shop page + seller dashboard<br>✅ Product Reels<br>✅ Orders, Statistics, Shop Design<br>✅ Customer messages & enquiries<br>📦 Product limit: <b>${limit}</b> • Used: <b>${used}/${limit}</b></p>`)}
${box('14. Payment Confirmation',`
<input id="subTx" placeholder="Mobile Money Transaction ID" style="width:100%;padding:12px;border:1px solid #cbd5e1;border-radius:9px;margin:6px 0">
<div style="display:flex;gap:8px"><input id="subAmt" type="number" value="10000" style="flex:1;padding:12px;border:1px solid #cbd5e1;border-radius:9px">
<select id="subMethod" style="flex:1;padding:12px;border:1px solid #cbd5e1;border-radius:9px"><option>MTN Mobile Money</option><option>Airtel Money</option><option>Bank</option></select></div>
<button onclick="confirmSubPay()" style="width:100%;margin-top:10px;background:#0066ff;color:#fff;border:none;padding:13px;border-radius:10px;font-weight:900">✅ Submit Payment for Confirmation</button>`)}
${box('15-16. Notifications',`<label><input type="checkbox" id="subNotify" ${s.settings?.notify_subscription!==false?'checked':''}> <b>Subscription & expiry notifications</b></label>
<button onclick="saveSubNotify()" style="margin-left:10px;padding:10px 14px;border-radius:9px;font-weight:900">Save</button>
<p>${days<=7?'🔔 Expiry alert active: '+days+' days':'✅ No expiry alert. We notify you 7 days before expiry.'}</p>`)}
${box('6. Payment History',pay.length?pay.map(x=>`<p><b>UGX ${Number(x.amount||10000).toLocaleString()}</b> • ${x.method||x.payment_method||''} • ${x.status||'PAID'}<br><small>${x.transaction_id||x.tx_id||x.id||''} ${x.created_at?new Date(x.created_at).toLocaleString():''}</small></p>`).join(''):'<p>No payments recorded yet</p>')}
${box('17. Subscription History',hist.length?hist.map(h=>`<p>${typeof h=='string'?h:(h.package||'')+' '+(h.status||'')+' '+(h.date||h.created_at||'')}</p>`).join(''):`<p>⭐ BASIC SHOP • ${start?new Date(start).toDateString():'—'} → ${new Date(exp).toDateString()} • ${status}</p>`)}
${box('18. Package Change History',(s.package_history||[]).length?s.package_history.map(h=>`<p>${typeof h=='string'?h:JSON.stringify(h)}</p>`).join(''):'<p>No package changes yet. Current: BASIC SHOP</p>')}`;
}
async function confirmSubPay(){
if(!$('subTx').value)return alert('Enter Transaction ID');
let r=await fetch('/api/shop/'+slug+'/subscription',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({transaction_id:$('subTx').value,amount:$('subAmt').value,method:$('subMethod').value,action:'renew'})}).then(x=>x.json()).catch(()=>({}));
alert(r.success?'✅ Payment submitted. Waiting confirmation.':'❌ Failed');if(r.success)msub()}
async function saveSubNotify(){
let r=await fetch('/api/shop/'+slug+'/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({notify_subscription:$('subNotify').checked})}).then(x=>x.json()).catch(()=>({}));
alert(r.success?'✅ Notification preference saved':'❌ Failed')}
let custList=[];
async function mcust(){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Customers...';
let d=await fetch('/api/shop/'+slug+'/customers').then(r=>r.json()).catch(()=>({}));
custList=d.customers||[];
let card=(t,v,s='')=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:18px"><div style="color:#555;font-weight:800;font-size:13px">${t}</div><b style="font-size:26px">${v}</b><div style="color:#666">${s}</div></div>`;
p.innerHTML=`<h2>👥 Customers</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px">
${card('👥 TOTAL CUSTOMERS',d.total||0)}${card('🔁 REPEAT CUSTOMERS',d.repeat||0)}
${card('🆕 NEW CUSTOMERS',d.new||0)}${card('💰 CUSTOMER REVENUE','UGX '+Number(d.revenue||0).toLocaleString(),'delivered orders')}
</div>
<p style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px"><input id="custQ" placeholder="🔍 Search name, phone, email, district..." oninput="custDraw()" style="flex:1;padding:12px;border:1px solid #dbeafe;border-radius:9px">
<select id="custF" onchange="custDraw()" style="padding:12px;border:1px solid #dbeafe;border-radius:9px"><option value="">All Customers</option><option value="repeat">Repeat</option><option value="new">New</option><option value="vip">VIP</option><option value="blocked">Blocked</option></select></p>
<div id="custGrid" style="display:grid;gap:12px"></div>`;custDraw()}
function custDraw(){
let q=($('custQ')?.value||'').toLowerCase(),f=$('custF')?.value||'';
let list=custList.filter(c=>{
let txt=(c.name+' '+c.phone+' '+c.email+' '+c.district).toLowerCase();
return txt.includes(q)&&(!f||(f=='repeat'&&c.orders>1)||(f=='new'&&c.orders==1)||(f=='vip'&&c.tag=='VIP')||(f=='blocked'&&c.blocked))});
$('custGrid').innerHTML=list.length?list.map((c,i)=>`<div style="background:#fff;border:1px solid #dbeafe;border-radius:14px;padding:16px">
<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px"><b style="font-size:18px">👤 ${c.name||'Customer'} ${c.tag=='VIP'?'⭐ VIP':''} ${c.blocked?'🚫 Blocked':''}</b>
<b>UGX ${Number(c.spent).toLocaleString()} spent</b></div>
<p>📞 <a href="tel:${c.phone||''}">${c.phone||''}</a> ${c.email?'• ✉️ '+c.email:''}<br>
📍 ${c.district||''}${c.address?', '+c.address:''}<br>
🛒 ${c.orders} orders • ✅ ${c.delivered} delivered • ❌ ${c.cancelled} cancelled<br>
<small>Last order: ${c.last_order?new Date(c.last_order).toLocaleString():'—'}</small></p>
<p style="display:flex;gap:8px;flex-wrap:wrap">
<a target="_blank" href="https://wa.me/${String(c.phone||'').replace(/[^0-9]/g,'')}" style="background:#25D366;color:#fff;padding:11px 14px;border-radius:9px;font-weight:900;text-decoration:none">💬 WhatsApp</a>
<a href="tel:${c.phone||''}" style="background:#000;color:#fff;padding:11px 14px;border-radius:9px;font-weight:900;text-decoration:none">📞 Call</a>
<button onclick="custTag('${c.key}','${c.tag=='VIP'?'':'VIP'}')" style="padding:11px 14px;border-radius:9px;font-weight:900">${c.tag=='VIP'?'Remove VIP':'⭐ Mark VIP'}</button>
<button onclick="custBlock('${c.key}',${!c.blocked})" style="padding:11px 14px;border-radius:9px;font-weight:900;color:#dc2626">${c.blocked?'Unblock':'🚫 Block'}</button></p>
<details><summary style="font-weight:900;cursor:pointer">🛒 Order History (${c.orders})</summary>
${c.history.map(h=>`<div style="padding:8px 0;border-top:1px solid #e5edf9"><b>${h.ref||''}</b> • ${h.status} • UGX ${Number(h.total||0).toLocaleString()}<br><small>${h.date?new Date(h.date).toLocaleString():''}</small>
${h.items.map(x=>`<div><img src="${x.image||''}" style="width:34px;height:34px;object-fit:cover;border-radius:7px;vertical-align:middle"> ${x.name||''} × ${x.qty}</div>`).join('')}</div>`).join('')}</details>
<p><input id="note_${i}" placeholder="📝 Customer note..." value="${String(c.note||'').replaceAll('"','&quot;')}" style="width:75%;padding:11px;border:1px solid #dbeafe;border-radius:9px">
<button onclick="custNote('${c.key}',${i})" style="padding:11px 14px;border-radius:9px;font-weight:900">Save Note</button></p>
</div>`).join(''):'<p>No customers yet</p>'}
async function custSave(d){let r=await fetch('/api/shop/'+slug+'/customers',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(x=>x.json()).catch(()=>({}));
alert(r.success?'✅ Saved':'❌ Failed');if(r.success)mcust()}
function custNote(key,i){let c=custList.find(x=>x.key==key);custSave({key,note:$('note_'+i).value,tag:c.tag||'',blocked:!!c.blocked})}
function custTag(key,tag){let c=custList.find(x=>x.key==key);custSave({key,note:c.note||'',tag,blocked:!!c.blocked})}
function custBlock(key,blocked){let c=custList.find(x=>x.key==key);custSave({key,note:c.note||'',tag:c.tag||'',blocked})}
let convList=[],openConv=null;
async function mmsg(){
$('grid').style.display='none';$('designExtra').style.display='none';$('reels').style.display='none';
let p=$('panel');p.style.display='block';p.innerHTML='⏳ Loading Messages...';
let d=await fetch('/api/shop/'+slug+'/messages').then(r=>r.json()).catch(()=>({}));
convList=d.conversations||[];
if($('msgLink'))$('msgLink').innerText='💬 Messages'+(d.unread?' 🔴 '+d.unread:'');
p.innerHTML=`<h2>💬 Messages ${d.unread?'🔴 '+d.unread+' unread':''}</h2>
<p style="display:flex;gap:8px;flex-wrap:wrap"><input id="msgQ" placeholder="🔍 Search customer, phone, product..." oninput="msgDraw()" style="flex:1;padding:12px;border:1px solid #dbeafe;border-radius:9px">
<select id="msgF" onchange="msgDraw()" style="padding:12px;border:1px solid #dbeafe;border-radius:9px">
<option value="">All Conversations</option><option value="unread">Unread</option><option value="product">Product Questions</option><option value="shop">Shop Questions</option></select></p>
<div id="convGrid" style="display:grid;gap:12px"></div>`;msgDraw()}
function convUnread(c){return c.messages.filter(m=>m.sender=='customer'&&!m.read).length}
function msgDraw(){
let q=($('msgQ')?.value||'').toLowerCase(),f=$('msgF')?.value||'';
let list=convList.filter(c=>{
let txt=(c.name+' '+c.phone+' '+c.product_name+' '+c.messages.map(m=>m.text).join(' ')).toLowerCase();
return txt.includes(q)&&(!f||(f=='unread'&&convUnread(c))||c.type==f)});
$('convGrid').innerHTML=list.length?list.map(c=>{
let last=c.messages[c.messages.length-1]||{},un=convUnread(c);
return `<div style="background:#fff;border:${un?'2px solid #dc2626':'1px solid #dbeafe'};border-radius:14px;padding:16px">
<div style="display:flex;justify-content:space-between;flex-wrap:wrap"><b>👤 ${c.name||'Customer'} ${un?'🔴 '+un+' unread':'✔ Read'}</b>
<small>${last.at?new Date(last.at).toLocaleString():''}</small></div>
<p>${c.type=='product'?`📦 Product question: <a href="/product/${c.product_id}">${c.product_name||''}</a>`:'🏪 Shop question'}<br>
📞 ${c.phone||''} ${c.email?'• ✉️ '+c.email:''}</p>
${c.product_image?`<img src="${c.product_image}" style="width:70px;height:70px;object-fit:cover;border-radius:10px">`:''}
<div id="thread_${c.id}" style="display:${openConv==c.id?'block':'none'};margin-top:10px">
${c.messages.map(m=>`<div style="text-align:${m.sender=='shop'?'right':'left'};margin:8px 0">
<span style="display:inline-block;max-width:80%;padding:11px 14px;border-radius:14px;background:${m.sender=='shop'?'#0066ff':'#eef2ff'};color:${m.sender=='shop'?'#fff':'#111'}">
${m.text}<br><small>${m.at?new Date(m.at).toLocaleString():''} ${m.sender=='shop'?'✔✔':m.read?'✔ Read':'● Unread'}</small></span></div>`).join('')}
<p style="display:flex;gap:8px"><input id="reply_${c.id}" placeholder="Reply to customer..." style="flex:1;padding:12px;border:1px solid #dbeafe;border-radius:9px">
<button onclick="replyMsg('${c.id}')" style="background:#0066ff;color:#fff;border:none;padding:12px 16px;border-radius:9px;font-weight:900">📩 Reply</button></p></div>
<p style="display:flex;gap:8px;flex-wrap:wrap">
<button onclick="openThread('${c.id}')" style="padding:11px 14px;border-radius:9px;font-weight:900">${openConv==c.id?'Close':'💬 View / Reply'}</button>
<a target="_blank" href="https://wa.me/${String(c.phone||'').replace(/[^0-9]/g,'')}" style="background:#25D366;color:#fff;padding:11px 14px;border-radius:9px;font-weight:900;text-decoration:none">WhatsApp</a>
<a href="tel:${c.phone||''}" style="background:#000;color:#fff;padding:11px 14px;border-radius:9px;font-weight:900;text-decoration:none">📞 Call</a></p>
</div>`}).join(''):'<p>No messages yet. Customer enquiries will appear here.</p>'}
async function openThread(id){
openConv=openConv==id?null:id;
if(openConv)await fetch('/api/shop/'+slug+'/messages',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,action:'read'})}).catch(()=>{});
let c=convList.find(x=>x.id==id);if(c)c.messages.forEach(m=>m.read=true);msgDraw()}
async function replyMsg(id){
let text=$('reply_'+id).value;if(!text)return alert('Write reply');
let r=await fetch('/api/shop/'+slug+'/messages',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,action:'reply',text})}).then(x=>x.json()).catch(()=>({}));
if(r.success){openConv=id;mmsg()}else alert('❌ Failed')}
let pc=null,localStream=null,callId=null,callTimer=null,iceSeen=0,callSide='';
function callUI(html){
let d=$('callBox');if(!d){d=document.createElement('div');d.id='callBox';
d.style.cssText='position:fixed;inset:0;background:rgba(0,0,0,.85);z-index:9999;display:flex;align-items:center;justify-content:center';
document.body.appendChild(d)}
d.style.display='flex';
d.innerHTML=`<div style="background:#fff;border-radius:20px;padding:28px;text-align:center;width:320px;max-width:92%">
<div style="font-size:64px">📞</div>${html}
<audio id="remoteAudio" autoplay></audio></div>`}
function newPC(){
pc=new RTCPeerConnection({iceServers:[{urls:'stun:stun.l.google.com:19302'},{urls:'stun:stun1.l.google.com:19302'}]});
pc.ontrack=e=>{let a=$('remoteAudio');if(a)a.srcObject=e.streams[0]};
pc.onicecandidate=e=>{if(e.candidate&&callId)fetch('/api/call/'+callId,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ice:e.candidate,side:callSide})})};
localStream.getTracks().forEach(t=>pc.addTrack(t,localStream))}
async function sannlasCall(){
let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
if(!me?.email){alert('Login first to call shop');location.href='/login';return}
try{localStream=await navigator.mediaDevices.getUserMedia({audio:true})}
catch(e){return alert('Allow microphone to call')}
callSide='caller';iceSeen=0;newPC();
let offer=await pc.createOffer();await pc.setLocalDescription(offer);
let r=await fetch('/api/shop/'+slug+'/call/start',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({name:me.name,email:me.email,phone:me.phone,offer})}).then(x=>x.json());
callId=r.id;
callUI(`<h2>Calling ${shop.business_name||shop.name||'Shop'}...</h2><p>🔔 Ringing through SANNLAS</p>
<button onclick="endCall()" style="background:#dc2626;color:#fff;border:none;padding:14px 26px;border-radius:30px;font-weight:900">📵 End Call</button>`);
callTimer=setInterval(pollCall,2000)}
async function pollCall(){
if(!callId)return;
let d=await fetch('/api/call/'+callId).then(r=>r.json()).catch(()=>({})),c=d.call;if(!c)return;
if(c.status=='rejected'||c.status=='ended'){alert('Call '+c.status);cleanupCall();return}
if(callSide=='caller'&&c.answer&&!pc.currentRemoteDescription){
await pc.setRemoteDescription(c.answer);
callUI(`<h2>🟢 Connected</h2><p>${shop.business_name||shop.name||'Shop'}</p>
<button onclick="toggleMute()" style="padding:13px 20px;border-radius:30px;font-weight:900">🎤 Mute</button>
<button onclick="endCall()" style="background:#dc2626;color:#fff;border:none;padding:14px 26px;border-radius:30px;font-weight:900">📵 End</button>`)}
let ice=callSide=='caller'?c.callee_ice:c.caller_ice;
for(let i=iceSeen;i<(ice||[]).length;i++){try{await pc.addIceCandidate(ice[i])}catch(e){}}
iceSeen=(ice||[]).length}
async function checkIncomingCall(){
if(callId)return;
let d=await fetch('/api/shop/'+slug+'/calls/incoming').then(r=>r.json()).catch(()=>({}));
let c=(d.calls||[])[0];if(!c)return;
window._incoming=c;
callUI(`<h2>📞 Incoming Call</h2><p><b>${c.caller_name||'Customer'}</b><br>${c.caller_phone||c.caller_email||''}</p>
<button onclick="acceptCall()" style="background:#16a34a;color:#fff;border:none;padding:14px 24px;border-radius:30px;font-weight:900">✅ Accept</button>
<button onclick="rejectCall()" style="background:#dc2626;color:#fff;border:none;padding:14px 24px;border-radius:30px;font-weight:900">📵 Reject</button>`)}
async function acceptCall(){
let c=window._incoming;callId=c.id;callSide='callee';iceSeen=0;
try{localStream=await navigator.mediaDevices.getUserMedia({audio:true})}
catch(e){return alert('Allow microphone')}
newPC();await pc.setRemoteDescription(c.offer);
let ans=await pc.createAnswer();await pc.setLocalDescription(ans);
await fetch('/api/call/'+callId,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({answer:ans})});
callUI(`<h2>🟢 Connected</h2><p>${c.caller_name||'Customer'}</p>
<button onclick="toggleMute()" style="padding:13px 20px;border-radius:30px;font-weight:900">🎤 Mute</button>
<button onclick="endCall()" style="background:#dc2626;color:#fff;border:none;padding:14px 26px;border-radius:30px;font-weight:900">📵 End</button>`);
callTimer=setInterval(pollCall,2000)}
async function rejectCall(){
await fetch('/api/call/'+window._incoming.id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({status:'rejected'})});
cleanupCall()}
function toggleMute(){if(localStream)localStream.getAudioTracks().forEach(t=>t.enabled=!t.enabled)}
async function endCall(){
if(callId)await fetch('/api/call/'+callId,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({status:'ended'})}).catch(()=>{});
cleanupCall()}
function cleanupCall(){
clearInterval(callTimer);callTimer=null;callId=null;
if(pc)pc.close();pc=null;
if(localStream)localStream.getTracks().forEach(t=>t.stop());localStream=null;
let d=$('callBox');if(d)d.style.display='none'}
function showBasicLock(isOwner,acc){
let d=document.createElement('div');
d.id='basicLock';
d.style.cssText='position:fixed;inset:0;background:rgba(0,0,0,.88);z-index:9998;display:flex;align-items:center;justify-content:center;padding:16px';
d.innerHTML=`<div style="background:#fff;border-radius:20px;padding:30px;text-align:center;max-width:430px;width:100%">
<div style="font-size:70px">🔒</div>
<h2>Basic Shop Locked</h2>
<p>${acc.status=='pending_approval'?'⏳ Payment submitted. Waiting admin approval.':
acc.status=='rejected'?'❌ Payment rejected. Please pay again or contact support.':
'This shop is on Trial / unpaid Basic. Pay for Basic Shop and wait admin approval to unlock.'}</p>
<p><b>⭐ BASIC SHOP • UGX 10,000 / month</b><br><small>Higher package does not unlock Basic. Coming back to Basic requires new Basic payment.</small></p>
${isOwner?`<button onclick="document.getElementById('basicLock').remove();msub()" style="width:100%;background:#16a34a;color:#fff;border:none;padding:15px;border-radius:11px;font-weight:900">💳 Pay / Renew Basic</button>
<button onclick="location.href='/shop-packages'" style="width:100%;margin-top:8px;background:#0066ff;color:#fff;border:none;padding:14px;border-radius:11px;font-weight:900">👑 View Packages</button>`
:`<button onclick="location.href='/'" style="width:100%;background:#0066ff;color:#fff;border:none;padding:15px;border-radius:11px;font-weight:900">🏠 Back to SANNLAS</button>`}
</div>`;
document.body.appendChild(d)}
load();
</script></body></html>
"""
