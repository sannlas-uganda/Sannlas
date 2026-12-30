from flask import Blueprint, send_from_directory, request, jsonify
import os, json, psycopg2
premium_bp = Blueprint('premium_bp', __name__)

@premium_bp.route('/premium-banner.jpg')
def premium_banner():
    return send_from_directory(os.path.join(os.path.dirname(__file__),'static'),'premium-banner.jpg')
@premium_bp.route('/shop-premium/<path:slug>')
def shop_premium_page(slug):
    return HTML.replace('__SLUG__', slug)

def _conn():
    return psycopg2.connect(os.getenv('DATABASE_URL'), sslmode='require')

@premium_bp.route('/api/premium/<slug>/data', methods=['GET','POST'])
def premium_data(slug):
    key = 'premium_' + slug.lower().strip() + '.json'
    try:
        conn = _conn(); cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB)")
        if request.method == 'GET':
            cur.execute("SELECT data FROM kv_store WHERE key=%s", (key,))
            row = cur.fetchone(); cur.close(); conn.close()
            data = row[0] if row else {}
            if isinstance(data, str): data = json.loads(data)
            return jsonify(data or {})
        data = request.get_json(silent=True) or {}
        cur.execute("""INSERT INTO kv_store (key, data) VALUES (%s,%s)
                       ON CONFLICT (key) DO UPDATE SET data=EXCLUDED.data""",
                    (key, json.dumps(data)))
        conn.commit(); cur.close(); conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print('PREMIUM DATA ERROR:', e)
        return jsonify({'success': False, 'error': str(e)}), 500

HTML = r"""
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Premium Shop</title><style>
*{box-sizing:border-box}body{font-family:system-ui;margin:0;background:#111827;color:#fff}
.top{background:#000;color:#fff;padding:12px 16px;display:flex;justify-content:space-between;position:sticky;top:0;z-index:9;border-bottom:1px solid #FFCC02}
.top a{color:#fff;text-decoration:none;font-weight:900}.top b{color:#FFCC02}
.banner{background:linear-gradient(100deg,#000 55%,#b45309);color:#fff;padding:26px 22px;border-radius:0 0 28px 0;border-bottom:2px solid #FFCC02;margin-right:250px}
.banner h1{margin:0;font-size:38px;color:#FFCC02}.banner .sub{letter-spacing:6px;font-weight:900}
.profile{display:flex;flex-direction:column;gap:8px;align-items:center;text-align:center;padding:10px 0;border-bottom:1px solid #FFCC02;margin-bottom:10px}
.avatar{width:85px;height:85px;border-radius:50%;border:4px solid #FFCC02;overflow:hidden;background:#000;color:#FFCC02;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900}
.avatar img{width:100%;height:100%;object-fit:cover}
.name{font-size:28px;font-weight:900;color:#FFCC02}.badge{background:linear-gradient(135deg,#FFCC02,#b45309);color:#000;padding:5px 12px;border-radius:8px;font-weight:900;font-size:12px}
.stats{display:flex;gap:14px;justify-content:center;margin-top:10px;text-align:center}.stats b{display:block;font-size:19px;color:#FFCC02}.stats span{font-size:12px;opacity:.9}
.actions,.features{margin-right:250px;display:flex;gap:8px;padding:16px 16px 0;flex-wrap:wrap}
.actions button,.actions a{flex:1;min-width:130px;padding:12px;border:none;border-radius:10px;font-weight:900;text-align:center;text-decoration:none;cursor:pointer}
.follow{background:#FFCC02;color:#000}.msg{background:#000;color:#FFCC02;border:2px solid #FFCC02!important}
.wa{background:#25D366;color:#fff}.call{background:#fff;color:#000}
.feat{flex:1;min-width:150px;background:#000;border:2px solid #FFCC02;color:#FFCC02;padding:14px;border-radius:14px;text-align:center}
.feat:first-child{background:#FFCC02;color:#000}
.owner{margin:12px 262px 12px 16px;background:#FFCC02;color:#000;border:2px solid #b45309;border-radius:12px;padding:12px;text-align:center;font-weight:900}
.tabs{max-width:1200px;margin:16px auto 0;display:flex;background:#000}.tabs button{flex:1;padding:13px;border:none;background:none;font-weight:900;color:#9ca3af}
.tabs button.active{color:#FFCC02;border-bottom:3px solid #FFCC02}
.search{max-width:1200px;margin:auto;display:flex;gap:8px;padding:10px;background:#000}
.search input,.search select{padding:11px;border:1px solid #FFCC02;border-radius:10px;background:#1f2937;color:#fff}.search input{flex:1}
.grid{max-width:1200px;margin:auto;display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding:12px}
@media(min-width:900px){.grid{grid-template-columns:repeat(4,1fr)}.banner h1{font-size:54px}}
.card{background:#1f2937;border:1px solid #FFCC02;border-radius:14px;overflow:hidden;color:#fff}.card img{width:100%;height:170px;object-fit:cover}
.body{padding:10px}.body h4{margin:0 0 6px;height:34px;overflow:hidden}.price{color:#FFCC02;font-weight:900}
.view{display:block;background:#000;color:#FFCC02;border:1px solid #FFCC02;text-align:center;padding:9px;border-radius:9px;text-decoration:none;font-weight:900;margin-top:8px}
.layout{display:flex;align-items:flex-start;margin-right:250px}
.main{flex:1;min-width:0}
.sidebar{position:fixed;right:0;top:46px;bottom:0;width:250px;background:#000;border-left:2px solid #FFCC02;padding:10px;overflow-y:auto;z-index:8}
.sidebar h3{margin:6px;color:#FFCC02}
.sidebtn{display:block;width:100%;text-align:left;padding:11px;margin:5px 0;border:1px solid #FFCC02;background:#1f2937;color:#fff;border-radius:10px;font-weight:800;cursor:pointer}
.sidebtn.active,.sidebtn:hover{background:#FFCC02;color:#000}
.panel{display:none;background:#000;border:2px solid #FFCC02;border-radius:14px;margin:16px 12px 0;padding:18px;color:#fff}
.tabs,.search,.grid{max-width:none;margin-left:12px;margin-right:12px}
@media(max-width:800px){.layout{flex-direction:column}.sidebar{width:calc(100% - 24px);position:static;height:auto;margin:16px 12px}.main{width:100%}.banner{margin-right:0!important;height:180px!important}.actions,.features{margin-right:0}.owner{margin-right:16px}}
</style></head><body>
<div class="top"><a href="/all-shops">← Shops</a><b>SANNLAS</b><span>🛒</span></div>
<div class="banner" style="padding:0;overflow:hidden;height:340px"><img src="/premium-banner.jpg" style="width:100%;height:100%;display:block;object-fit:cover;object-position:center 35%"></div>
<div class="features"><div class="feat"><b>⭐ Priority</b><br><small>Top Listing</small></div><div class="feat"><b>📈 Analytics</b><br><small>Advanced</small></div><div class="feat"><b>👑 VIP</b><br><small>Support</small></div></div>
<div class="actions" id="actions"></div><div id="owner"></div>
<div class="layout"><div class="main"><div class="panel" id="panel"></div><div id="productsSection" style="display:block"><div class="tabs"><button class="active" id="tp" onclick="tab('p')">🛍️ Products</button><button id="tr" onclick="tab('r')">🎬 Reels</button></div>
<div class="search"><input id="q" placeholder="🔍 Search in this shop..." oninput="render()"><select id="sort" onchange="render()"><option value="">Sort: Popular</option><option value="low">Price: Low to High</option><option value="high">Price: High to Low</option></select></div>
<div id="loading" style="text-align:center;padding:40px">⏳ Loading...</div>
<div class="grid" id="grid"></div><div class="grid" id="reels" style="display:none"></div></div></div>
<aside class="sidebar" id="sidebar"><div class="profile"><div class="avatar" id="avatar">S</div><div>
<div class="name" id="shopName">Loading...</div><span class="badge">👑 PREMIUM SHOP</span>
<div id="meta" style="margin-top:8px"></div>
<div class="stats"><div><b id="following">0</b><span>Following</span></div><div><b id="followers">0</b><span>Followers</span></div><div><b id="likes">0</b><span>Likes</span></div><div><b id="views">0</b><span>Views</span></div></div>
</div></div><div style="background:#FFCC02;color:#000;font-weight:900;font-size:18px;padding:12px 14px;border-radius:8px;margin:10px 0">▦&nbsp; Dashboard</div><div id="sideBtns"><button class="sidebtn" id="productsBtn" onclick="showProducts()"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="vertical-align:-4px;margin-right:8px"><path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/></svg>Products</button><style>.sidebtn svg{width:20px;height:20px;vertical-align:-4px;margin-right:8px}</style>
<button class="sidebtn" onclick="showFeature('Premium Storefront',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l1-5h16l1 5M4 9v11h16V9M9 20v-6h6v6"/></svg>Premium Storefront</button>
<button class="sidebtn" onclick="showFeature('Marketing Centre',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 11l14-6v14L3 13v-2zM7 13v6H4v-5"/></svg>Marketing Centre</button>
<button class="sidebtn" onclick="showFeature('Priority Visibility',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 15c-2 1-3 5-3 5s4-1 5-3M14 4c3-2 7-2 7-2s0 4-2 7l-8 8H7v-4l7-9z"/><circle cx="15" cy="9" r="2"/></svg>Priority Visibility</button>
<button class="sidebtn" onclick="showFeature('Loyalty & Rewards',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 11h16v9H4zM12 11v9M4 7h16v4H4zM12 7a3 3 0 1 1 3-3c0 2-3 3-3 3zm0 0a3 3 0 1 0-3-3c0 2 3 3 3 3z"/></svg>Loyalty & Rewards</button>
<button class="sidebtn" onclick="showFeature('Analytics & Forecasting',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/></svg>Analytics & Forecasting</button>
<button class="sidebtn" onclick="showFeature('Customers',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="8" r="3"/><path d="M3 20c0-3 3-5 6-5s6 2 6 5M16 5a3 3 0 0 1 0 6M21 20c0-3-2-4-4-5"/></svg>Customers</button><button class="sidebtn" onclick="showFeature('Bulk Catalogue',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3l9 5-9 5-9-5 9-5zM3 13l9 5 9-5"/></svg>Bulk Catalogue</button>
<button class="sidebtn" onclick="showFeature('Staff & Team',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="8" r="3"/><path d="M3 20c0-3 3-5 6-5s6 2 6 5M16 5a3 3 0 010 6M21 20c0-3-2-4-4-5"/></svg>Staff & Team</button>
<button class="sidebtn" onclick="showFeature('Reels Promotion',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M10 9l5 3-5 3z"/></svg>Reels Promotion</button>
<button class="sidebtn" onclick="showFeature('Automated Follow-ups',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>Automated Follow-ups</button>
<button class="sidebtn" onclick="showFeature('Priority Support',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 13a8 8 0 0116 0"/><rect x="3" y="13" width="4" height="6" rx="2"/><rect x="17" y="13" width="4" height="6" rx="2"/><path d="M19 19a4 4 0 01-4 3h-2"/></svg>Priority Support</button>
<button class="sidebtn" onclick="showFeature('Subscription',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 8l4 4 5-6 5 6 4-4-2 11H5L3 8z"/></svg>Subscription</button>
<button class="sidebtn" onclick="showFeature('Security & Settings',this)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3l8 3v6c0 5-3 8-8 9-5-1-8-4-8-9V6l8-3z"/><path d="M9 12l2 2 4-4"/></svg>Security & Settings</button></div></aside></div>
<script>
let slug='__SLUG__',shop={},prods=[];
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
 let isOwner=me&&(((shop.owner_email||shop.email||'').toLowerCase()&&(shop.owner_email||shop.email||'').toLowerCase()===((me.email||me.user?.email||'').toLowerCase()))||clean(me.shop_slug||me.business_name||me.shop_name||me.user?.business||'')===slug);
 let _exp=Number(shop.subscription_expiry||0); if(_exp&&_exp<1e12)_exp*=1000;
 try{sb.plan='Premium';sb.status=shop.subscription_status||'Locked';if(shop.subscription_expiry){let _e=Number(shop.subscription_expiry);if(_e<1e12)_e*=1000;sb.expiry=new Date(_e).toISOString().slice(0,10)}}catch(e){}
 let _approved=shop.package=='premium'&&shop.subscription_status=='active'&&(!_exp||_exp>Date.now())&&shop.premium_status!='pending_approval'&&shop.premium_status!='rejected';
 if(!_approved){document.body.insertAdjacentHTML('beforeend',`<div style="position:fixed;inset:0;background:rgba(0,0,0,.88);z-index:9998;display:flex;align-items:center;justify-content:center;padding:16px"><div style="background:#fff;color:#000;border-radius:20px;padding:30px;text-align:center;max-width:430px;width:100%"><div style="font-size:70px">🔒</div><h2>Premium Shop Locked</h2><p>${shop.premium_status=='pending_approval'?'⏳ Payment submitted. Waiting admin approval.':shop.premium_status=='rejected'?'❌ Payment rejected. Please pay again.':'This shop is not on paid Premium. Pay UGX 50,000 and wait admin approval to unlock.'}</p><p><b>👑 PREMIUM SHOP • UGX 50,000 / month</b></p>${isOwner?`<button onclick="location.href='/shop-packages'" style="width:100%;background:#FFCC02;color:#000;border:none;padding:15px;border-radius:11px;font-weight:900">💳 Pay / Renew Premium</button>`:`<button onclick="location.href='/'" style="width:100%;background:#FFCC02;color:#000;border:none;padding:15px;border-radius:11px;font-weight:900">🏠 Back to SANNLAS</button>`}</div></div>`)}
 if(!isOwner){document.getElementById('sidebar').style.display='none';document.querySelector('.layout').style.marginRight='0';document.querySelector('.banner').style.marginRight='0';document.querySelector('.actions').style.marginRight='0';document.querySelector('.features').style.marginRight='0'}
 let phone=(shop.phone||'').replace(/[^0-9]/g,'');
 actions.innerHTML=isOwner?`<button class="follow">👑 This is YOUR Shop</button><button class="msg" onclick="share()">↗️ Share</button>`
 :`<button class="follow" id="followBtn" onclick="follow()">➕ Follow</button><button class="msg" onclick="location.href='/chat?shop=${slug}'">💬 Message</button><a class="wa" href="https://wa.me/${phone}">💬 WhatsApp</a><a class="call" href="tel:${shop.phone||''}">📞 Call Shop</a>`;
 if(isOwner)owner.innerHTML=`<div class="owner">👑 PREMIUM OWNER<br><button onclick="location.href='/shop-packages'">⬆️ Upgrade / Renew</button> <button onclick="location.href='/sell?mode=form'">➕ Add Product</button></div>`;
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
 if(t==='r'&&!reels.innerHTML){let r=await fetch('/api/sannlas/reels/user/'+slug).then(r=>r.json()).catch(()=>[]);
 reels.innerHTML=r.length?r.map(x=>`<div class="card"><video src="${x.video_url}" muted style="width:100%;height:260px;object-fit:cover"></video></div>`).join(''):'<p>No reels yet</p>';}
}
function showProducts(){let s=document.getElementById('productsSection');let open=s.style.display==='block';s.style.display=open?'none':'block';document.getElementById('productsBtn').classList.toggle('active',!open)}
function showFeature(title,btn){
 let p=document.getElementById('panel');
 let same=p.dataset.title===title&&p.style.display==='block';
 document.querySelectorAll('#sideBtns .sidebtn').forEach(b=>b.classList.remove('active'));
 document.getElementById('productsSection').style.display='none';
 if(same){p.style.display='none';p.dataset.title='';return}
 p.dataset.title=title;p.style.display='block';
 p.innerHTML=title==='Premium Storefront'?storefrontHTML():title==='Marketing Centre'?marketingHTML():title==='Priority Visibility'?visibilityHTML():title==='Loyalty & Rewards'?loyaltyHTML():title==='Analytics & Forecasting'?analyticsHTML():title==='Customers'?customersHTML():title==='Bulk Catalogue'?bulkHTML():title==='Staff & Team'?staffHTML():title==='Reels Promotion'?reelsHTML():title==='Priority Support'?psHTML():title==='Subscription'?subscriptionHTML():title==='Security & Settings'?securityHTML():title==='Automated Follow-ups'?automationsHTML():'<h2 style="color:#FFCC02;margin:0">'+title+'</h2>';
 btn.classList.add('active');
}
let sf=JSON.parse(localStorage.getItem('sf_'+slug)||'{"tpl":"Gold","color":"#FFCC02","secs":["Banner","Collections","Products","Brand Story"]}');
function sfBox(t,inner){return `<div style="background:#1f2937;border:1px solid #FFCC02;border-radius:12px;padding:14px;margin:12px 0"><h3 style="color:#FFCC02;margin:0 0 10px">${t}</h3>${inner}</div>`}
function storefrontHTML(){
 let tpls=['Gold','Black','White','Royal'].map(t=>`<button onclick="sf.tpl='${t}';saveSF()" style="flex:1;padding:12px;border-radius:10px;font-weight:900;border:2px solid #FFCC02;background:${sf.tpl===t?'#FFCC02':'#000'};color:${sf.tpl===t?'#000':'#FFCC02'}">${t}</button>`).join('');
 let secs=['Banner','Collections','Seasonal','Products','Brand Story','Promotions'].map(s=>`<label style="display:block;padding:8px 0"><input type="checkbox" ${sf.secs.includes(s)?'checked':''} onchange="toggleSec('${s}',this.checked)"> ${s}</label>`).join('');
 return `<h2 style="color:#FFCC02;margin:0">🏪 Premium Storefront</h2>
 ${sfBox('1. Store Templates',`<div style="display:flex;gap:8px;flex-wrap:wrap">${tpls}</div>`)}
 ${sfBox('2. Custom Branding',`Brand colour <input type="color" value="${sf.color}" onchange="sf.color=this.value;saveSF()"><br><br>Logo URL<br><input id="sfLogo" value="${sf.logo||''}" style="width:100%;padding:11px;border-radius:9px"><br><br>Banner URL<br><input id="sfBanner" value="${sf.banner||''}" style="width:100%;padding:11px;border-radius:9px">`)}
 ${sfBox('3. Configurable Homepage',secs)}
 ${sfBox('4. Featured Collections / Curated Groups',`Collection name<br><input id="sfCol" value="${sf.col||'Best Sellers'}" style="width:100%;padding:11px;border-radius:9px"><div style="max-height:180px;overflow:auto;margin-top:10px">${prods.map(p=>`<label style="display:block;padding:7px 0"><input type="checkbox" class="sfProd" value="${p.id||p._id}" ${(sf.colIds||[]).includes(String(p.id||p._id))?'checked':''}> ${p.name||p.title||''}</label>`).join('')||'No products yet'}</div>`)}
 ${sfBox('5. Seasonal Sections',`<select id="sfSeason" style="width:100%;padding:11px;border-radius:9px">${['Christmas','Easter','Valentine Day','Back to School','Ramadan','Black Friday'].map(s=>`<option ${sf.season===s?'selected':''}>${s}</option>`).join('')}</select><br><br><input id="sfSeasonTitle" value="${sf.seasonTitle||''}" placeholder="Section title e.g. Christmas Deals 🎄" style="width:100%;padding:11px;border-radius:9px">`)}
 ${sfBox('6. Promotional Banners',`<input id="sfPromo" value="${sf.promo||''}" placeholder="e.g. 30% OFF Today!" style="width:100%;padding:11px;border-radius:9px"><br><br><input id="sfPromoImg" value="${sf.promoImg||''}" placeholder="Promo banner image URL" style="width:100%;padding:11px;border-radius:9px">`)}
 ${sfBox('7. Brand Story',`<textarea id="sfStory" rows="4" placeholder="Our history, identity and mission..." style="width:100%;padding:11px;border-radius:9px">${sf.story||''}</textarea>`)}
 ${sfBox('8. Rich Shop Profile',`<input id="sfSlogan" value="${sf.slogan||''}" placeholder="Slogan" style="width:100%;padding:11px;border-radius:9px"><br><br><input id="sfHours" value="${sf.hours||''}" placeholder="Opening hours e.g. Mon-Sat 8am-8pm" style="width:100%;padding:11px;border-radius:9px"><br><br><input id="sfSocial" value="${sf.social||''}" placeholder="Instagram / TikTok / Facebook link" style="width:100%;padding:11px;border-radius:9px">`)}
 ${sfBox('9. Preview',`<button onclick="previewSF('mobile')" style="padding:11px 16px;border-radius:9px;font-weight:900;background:#FFCC02;border:none">📱 Mobile</button> <button onclick="previewSF('desktop')" style="padding:11px 16px;border-radius:9px;font-weight:900;background:#fff;border:none">💻 Desktop</button><div id="sfPreview" style="margin-top:12px"></div>`)}
 <button onclick="saveSF(true)" style="width:100%;padding:15px;border:none;border-radius:11px;background:#FFCC02;color:#000;font-weight:900;font-size:16px">💾 Save & Publish Storefront</button>`
}
function toggleSec(s,on){sf.secs=on?[...new Set([...sf.secs,s])]:sf.secs.filter(x=>x!==s);saveSF()}
function saveSF(alertMe){
 ['Logo','Banner','Col','Season','SeasonTitle','Promo','PromoImg','Story','Slogan','Hours','Social'].forEach(k=>{let e=document.getElementById('sf'+k);if(e)sf[k[0].toLowerCase()+k.slice(1)]=e.value});
 sf.colIds=[...document.querySelectorAll('.sfProd:checked')].map(x=>x.value);
 localStorage.setItem('sf_'+slug,JSON.stringify(sf));
 if(alertMe)alert('✅ Storefront saved!');
 let p=document.getElementById('panel');if(p.dataset.title==='Premium Storefront'&&!alertMe)p.innerHTML=storefrontHTML();
}
function previewSF(mode){
 saveSF();let w=mode==='mobile'?'320px':'100%';
 sfPreview.innerHTML=`<div style="width:${w};max-width:100%;margin:auto;background:#000;border:3px solid ${sf.color};border-radius:16px;overflow:hidden"><img src="${sf.banner||'/premium-banner.jpg'}" style="width:100%;height:130px;object-fit:cover"><div style="padding:14px;text-align:center"><h3 style="color:${sf.color};margin:0">${shopName.innerText}</h3><p>${sf.slogan||''}</p>${sf.promo?`<div style="background:${sf.color};color:#000;font-weight:900;padding:10px;border-radius:9px">${sf.promo}</div>`:''}<p><b>${sf.col||'Collection'}</b> • ${sf.seasonTitle||sf.season||''}</p><p>${sf.story||''}</p><small>${sf.hours||''}</small></div></div>`;
}
let mk=JSON.parse(localStorage.getItem('mk_'+slug)||'{"campaigns":[],"bundles":[],"sponsored":[]}');
function saveMK(){localStorage.setItem('mk_'+slug,JSON.stringify(mk));document.getElementById('panel').innerHTML=marketingHTML()}
function mkInput(id,ph,type){return `<input id="${id}" type="${type||'text'}" placeholder="${ph}" style="width:100%;padding:11px;border-radius:9px;margin:5px 0">`}
function marketingHTML(){
 return `<h2 style="color:#FFCC02;margin:0">📣 Marketing Centre</h2>
 ${sfBox('1. Create Campaign',`
 ${mkInput('mkName','Campaign name e.g. Weekend Sale')}
 <select id="mkType" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option>Discount</option><option>Coupon</option><option>Flash Sale</option><option>Free Delivery</option></select>
 ${mkInput('mkOff','Discount % e.g. 20','number')}
 ${mkInput('mkCoupon','Coupon code e.g. SAVE20')}
 <label>Start</label>${mkInput('mkStart','','date')}
 <label>End</label>${mkInput('mkEnd','','date')}
 <select id="mkTarget" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option>All Customers</option><option>Followers</option><option>Past Buyers</option><option>New Customers</option></select>
 <label style="display:block;padding:8px 0"><input type="checkbox" id="mkConsent"> Only customers who consented to marketing</label>
 <b>Select Products</b><div style="max-height:160px;overflow:auto">${prods.map(p=>`<label style="display:block;padding:7px 0"><input type="checkbox" class="mkProd" value="${p.id||p._id}"> ${p.name||p.title||''}</label>`).join('')||'No products yet'}</div>
 <button onclick="createCampaign()" style="width:100%;padding:13px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">🚀 Create Campaign</button>`)}
 ${sfBox('2. Campaigns & Tracking',mk.campaigns.length?mk.campaigns.map((c,i)=>`<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px;margin:8px 0"><b style="color:#FFCC02">${c.name}</b> <span style="background:#FFCC02;color:#000;padding:2px 8px;border-radius:20px;font-size:12px;font-weight:900">${campaignStatus(c)}</span><br><small>${c.type} • ${c.off||0}% OFF • Code: ${c.coupon||'-'}<br>${c.start||''} to ${c.end||''} • Target: ${c.target}<br>👁️ Views ${c.views||0} • 🖱️ Clicks ${c.clicks||0} • 🎟️ Coupons ${c.couponUses||0} • 🛒 Orders ${c.orders||0}</small><br><button onclick="toggleCampaign(${i})" style="margin-top:8px;padding:8px 12px;border-radius:8px;font-weight:900">${c.paused?'▶️ Resume':'⏸️ Pause'}</button> <button onclick="deleteCampaign(${i})" style="padding:8px 12px;border-radius:8px;font-weight:900;background:#ef4444;color:#fff;border:none">🗑️ Delete</button></div>`).join(''):'No campaigns yet')}
 ${sfBox('3. Product Bundles',`
 ${mkInput('bdName','Bundle name e.g. Phone + Cover + Protector')}
 ${mkInput('bdPrice','Bundle price UGX','number')}
 <div style="max-height:140px;overflow:auto">${prods.map(p=>`<label style="display:block;padding:7px 0"><input type="checkbox" class="bdProd" value="${p.id||p._id}"> ${p.name||p.title||''} - UGX ${Number(p.price||0).toLocaleString()}</label>`).join('')}</div>
 <button onclick="createBundle()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">📦 Create Bundle</button>
 ${mk.bundles.map((b,i)=>`<p><b>${b.name}</b> - UGX ${Number(b.price).toLocaleString()} (${b.ids.length} products) <button onclick="mk.bundles.splice(${i},1);saveMK()">🗑️</button></p>`).join('')}`)}
 ${sfBox('4. Sponsored Placement',`
 <select id="spProd" style="width:100%;padding:11px;border-radius:9px;margin:5px 0">${prods.map(p=>`<option value="${p.id||p._id}">${p.name||p.title||''}</option>`).join('')}</select>
 <select id="spDays" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option value="1">1 Day - UGX 5,000</option><option value="3">3 Days - UGX 12,000</option><option value="7">7 Days - UGX 25,000</option><option value="30">30 Days - UGX 80,000</option></select>
 <button onclick="createSponsored()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">⭐ Sponsor Product</button>
 ${mk.sponsored.map((s,i)=>{let p=prods.find(x=>String(x.id||x._id)===String(s.id));return `<p><span style="background:#FFCC02;color:#000;padding:2px 7px;border-radius:6px;font-size:11px;font-weight:900">SPONSORED</span> <b>${p?p.name||p.title:'Product'}</b><br><small>${s.days} days • until ${s.until}</small> <button onclick="mk.sponsored.splice(${i},1);saveMK()">🗑️</button></p>`}).join('')}`)}`
}
function campaignStatus(c){if(c.paused)return 'Paused';let t=new Date().toISOString().slice(0,10);if(c.start&&t<c.start)return 'Scheduled';if(c.end&&t>c.end)return 'Completed';return 'Active'}
function createCampaign(){
 if(!mkName.value)return alert('Enter campaign name');
 mk.campaigns.unshift({name:mkName.value,type:mkType.value,off:mkOff.value,coupon:mkCoupon.value.toUpperCase(),start:mkStart.value,end:mkEnd.value,target:mkTarget.value,consent:mkConsent.checked,ids:[...document.querySelectorAll('.mkProd:checked')].map(x=>x.value),views:0,clicks:0,couponUses:0,orders:0,paused:false});
 saveMK();alert('✅ Campaign created!');
}
function toggleCampaign(i){mk.campaigns[i].paused=!mk.campaigns[i].paused;saveMK()}
function deleteCampaign(i){if(confirm('Delete campaign?')){mk.campaigns.splice(i,1);saveMK()}}
function createBundle(){
 let ids=[...document.querySelectorAll('.bdProd:checked')].map(x=>x.value);
 if(!bdName.value||ids.length<2)return alert('Enter name and select at least 2 products');
 mk.bundles.unshift({name:bdName.value,price:bdPrice.value,ids});saveMK();alert('✅ Bundle created!');
}
function createSponsored(){
 if(!spProd.value)return alert('No product selected');
 let d=new Date();d.setDate(d.getDate()+Number(spDays.value));
 mk.sponsored.unshift({id:spProd.value,days:spDays.value,until:d.toISOString().slice(0,10)});saveMK();alert('✅ Sponsored placement saved!');
}
let pv=JSON.parse(localStorage.getItem('pv_'+slug)||'{"apps":[]}');
function savePV(){localStorage.setItem('pv_'+slug,JSON.stringify(pv));document.getElementById('panel').innerHTML=visibilityHTML()}
let pvPrices={'Homepage Featured':30000,'Search Top':20000,'Category Top':15000,'Reels Promotion':10000,'Homepage Banner':50000};
function visibilityHTML(){
 let checks=[['Premium membership',true],['At least 1 product',prods.length>0],['Shop logo added',!!(shop.logo||shop.logo_url)],['Shop description added',!!shop.description],['Phone number added',!!shop.phone]];
 let eligible=checks.every(c=>c[1]);
 return `<h2 style="color:#FFCC02;margin:0">🚀 Priority Visibility</h2>
 <p style="background:#7f1d1d;padding:11px;border-radius:10px">⚠️ Premium does <b>not guarantee</b> higher rankings, impressions, customers, or sales.</p>
 ${sfBox('1. Promotional Eligibility',checks.map(c=>`<p>${c[1]?'✅':'❌'} ${c[0]}</p>`).join('')+`<b style="color:${eligible?'#4ade80':'#f87171'}">${eligible?'✅ Eligible to apply':'❌ Complete missing items first'}</b>`)}
 ${sfBox('2. Apply for Promotion',`
 <select id="pvPlace" onchange="pvPrice.innerText='UGX '+pvPrices[this.value].toLocaleString()+' / day'" style="width:100%;padding:11px;border-radius:9px;margin:5px 0">${Object.keys(pvPrices).map(k=>`<option>${k}</option>`).join('')}</select>
 <b id="pvPrice" style="color:#FFCC02">UGX 30,000 / day</b>
 <select id="pvProd" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option value="">Whole Shop</option>${prods.map(p=>`<option value="${p.id||p._id}">${p.name||p.title||''}</option>`).join('')}</select>
 <select id="pvDays" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option>1</option><option>3</option><option>7</option><option>14</option><option>30</option></select>
 <textarea id="pvMsg" rows="3" placeholder="Why should we approve? (optional)" style="width:100%;padding:11px;border-radius:9px"></textarea>
 <button onclick="applyPV(${eligible})" style="width:100%;padding:13px;border:none;border-radius:10px;background:#FFCC02;font-weight:900;margin-top:8px">📨 Submit Application</button>`)}
 ${sfBox('3. Promotion Status Tracking',pv.apps.length?pv.apps.map((a,i)=>`<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px;margin:8px 0"><b style="color:#FFCC02">${a.place}</b> <span style="background:${a.status==='Approved'?'#4ade80':a.status==='Rejected'?'#f87171':'#FFCC02'};color:#000;padding:2px 8px;border-radius:20px;font-size:12px;font-weight:900">${a.status}</span><br><small>${a.product||'Whole Shop'} • ${a.days} day(s)<br>Applied: ${a.date} • Ends: ${a.until}</small><br><button onclick="pv.apps.splice(${i},1);savePV()" style="margin-top:8px;padding:8px 12px;border-radius:8px;font-weight:900">🗑️ Remove</button></div>`).join(''):'No applications yet')}
 ${sfBox('4. Promotion Billing',pv.apps.length?pv.apps.map(a=>`<p>${a.place} x ${a.days} day(s)<br><b style="color:#FFCC02">UGX ${Number(a.total).toLocaleString()}</b> <small>(${a.status==='Approved'?'Payable':'Charged only if approved'})</small></p>`).join('')+`<hr><b>Total Approved: UGX ${pv.apps.filter(a=>a.status==='Approved').reduce((s,a)=>s+Number(a.total),0).toLocaleString()}</b>`:'No charges yet')}`
}
function applyPV(eligible){
 if(!eligible)return alert('Complete eligibility checklist first');
 let days=Number(pvDays.value),total=pvPrices[pvPlace.value]*days;
 if(!confirm(pvPlace.value+' for '+days+' day(s)\nTotal if approved: UGX '+total.toLocaleString()+'\nSubmit?'))return;
 let d=new Date();d.setDate(d.getDate()+days);
 let p=prods.find(x=>String(x.id||x._id)===pvProd.value);
 pv.apps.unshift({place:pvPlace.value,product:p?p.name||p.title:'',days,total,msg:pvMsg.value,status:'Pending',date:new Date().toISOString().slice(0,10),until:d.toISOString().slice(0,10)});
 savePV();alert('✅ Application submitted! Status: Pending review');
}
let ly=JSON.parse(localStorage.getItem('ly_'+slug)||'{"on":true,"per":1000,"earn":1,"signup":50,"follow":10,"review":20,"expiry":90,"redeemPts":100,"redeemVal":1000,"minRedeem":100,"tx":[]}');
function saveLY(){localStorage.setItem('ly_'+slug,JSON.stringify(ly));document.getElementById('panel').innerHTML=loyaltyHTML()}
function lyBalances(){let b={};ly.tx.forEach(t=>b[t.customer]=(b[t.customer]||0)+Number(t.points));return b}
function loyaltyHTML(){
 let bal=lyBalances(),cust=Object.keys(bal);
 let repeat=cust.filter(c=>ly.tx.filter(t=>t.customer===c&&t.type==='Earned').length>1);
 return `<h2 style="color:#FFCC02;margin:0">🎁 Loyalty & Rewards</h2>
 <p style="background:#1f2937;padding:11px;border-radius:10px">ℹ️ Optional programme. Rules must be clearly communicated to customers.</p>
 ${sfBox('1. Loyalty Points Configuration',`
 <label><input type="checkbox" id="lyOn" ${ly.on?'checked':''}> Programme ON</label><br><br>
 Earn <input id="lyEarn" type="number" value="${ly.earn}" style="width:70px;padding:9px;border-radius:8px"> point(s) per UGX <input id="lyPer" type="number" value="${ly.per}" style="width:100px;padding:9px;border-radius:8px"><br><br>
 Signup points <input id="lySignup" type="number" value="${ly.signup}" style="width:80px;padding:9px;border-radius:8px">
 Follow <input id="lyFollow" type="number" value="${ly.follow}" style="width:70px;padding:9px;border-radius:8px">
 Review <input id="lyReview" type="number" value="${ly.review}" style="width:70px;padding:9px;border-radius:8px"><br><br>
 Points expire after <input id="lyExpiry" type="number" value="${ly.expiry}" style="width:80px;padding:9px;border-radius:8px"> days
 <button onclick="saveLyConfig()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900;margin-top:12px">💾 Save Configuration</button>`)}
 ${sfBox('2. Reward Rules & Discounts',`
 <input id="lyRedeemPts" type="number" value="${ly.redeemPts}" style="width:90px;padding:10px;border-radius:8px"> points = UGX <input id="lyRedeemVal" type="number" value="${ly.redeemVal}" style="width:110px;padding:10px;border-radius:8px"> discount<br><br>
 Minimum redeem <input id="lyMin" type="number" value="${ly.minRedeem}" style="width:90px;padding:10px;border-radius:8px"> points
 <p><b>Customer rule:</b> Earn ${ly.earn} pt per UGX ${Number(ly.per).toLocaleString()}. ${ly.redeemPts} pts = UGX ${Number(ly.redeemVal).toLocaleString()} OFF. Expires in ${ly.expiry} days. Seller-funded.</p>
 <button onclick="saveLyConfig()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">💾 Save Reward Rules</button>`)}
 ${sfBox('3. Add / Redeem / Reverse Points',`
 ${mkInput('lyCust','Customer name / email')}
 <select id="lyType" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option>Earned</option><option>Redeemed</option><option>Reversed (Refund)</option><option>Expired</option><option>Adjustment</option></select>
 ${mkInput('lyPts','Points e.g. 100','number')}
 ${mkInput('lyNote','Note e.g. Order #123')}
 <button onclick="addLyTx()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">➕ Record Transaction</button>`)}
 ${sfBox('4. Customer Reward Balances',cust.length?cust.map(c=>`<p><b>${c}</b>: <span style="color:#FFCC02;font-weight:900">${bal[c]} pts</span> = UGX ${Math.floor(bal[c]/ly.redeemPts)*ly.redeemVal} value</p>`).join(''):'No customers yet')}
 ${sfBox('5. Repeat & Retention Tracking',`<p>Total customers: <b>${cust.length}</b><br>Repeat customers: <b>${repeat.length}</b> ${repeat.join(', ')}<br>Retention: <b>${cust.length?Math.round(repeat.length/cust.length*100):0}%</b></p>`)}
 ${sfBox('6. Points Ledger & Fraud Check',ly.tx.length?ly.tx.map((t,i)=>`<p>${t.date} • <b>${t.customer}</b> • ${t.type}: <b style="color:${t.points>=0?'#4ade80':'#f87171'}">${t.points>0?'+':''}${t.points}</b> ${Math.abs(t.points)>=1000?'⚠️ <b style="color:#f87171">SUSPICIOUS</b>':''}<br><small>${t.note||''}</small> <button onclick="ly.tx.splice(${i},1);saveLY()">🗑️</button></p>`).join(''):'No transactions yet')}`
}
function saveLyConfig(){
 ly.on=lyOn.checked;ly.earn=lyEarn.value;ly.per=lyPer.value;ly.signup=lySignup.value;ly.follow=lyFollow.value;ly.review=lyReview.value;ly.expiry=lyExpiry.value;
 ly.redeemPts=lyRedeemPts.value;ly.redeemVal=lyRedeemVal.value;ly.minRedeem=lyMin.value;
 saveLY();alert('✅ Loyalty rules saved!');
}
function addLyTx(){
 if(!lyCust.value||!lyPts.value)return alert('Enter customer and points');
 let pts=Math.abs(Number(lyPts.value)),type=lyType.value;
 if(['Redeemed','Reversed (Refund)','Expired'].includes(type))pts=-pts;
 if(type==='Redeemed'&&(lyBalances()[lyCust.value]||0)<Math.abs(pts))return alert('❌ Not enough points');
 if(type==='Redeemed'&&Math.abs(pts)<ly.minRedeem)return alert('❌ Minimum redeem is '+ly.minRedeem+' pts');
 ly.tx.unshift({customer:lyCust.value,type,points:pts,note:lyNote.value,date:new Date().toISOString().slice(0,10)});
 saveLY();alert('✅ Recorded!');
}
function analyticsHTML(){
 let views=prods.reduce((s,p)=>s+(p.views||0),0),sold=prods.reduce((s,p)=>s+(p.sold||0),0);
 let rev=prods.reduce((s,p)=>s+(p.sold||0)*(p.discount_price||p.price||0),0);
 let ranked=[...prods].sort((a,b)=>(b.sold||0)-(a.sold||0));
 let daily=sold/30;
 return `<h2 style="color:#FFCC02;margin:0">📊 Analytics & Forecasting</h2>
 ${sfBox('1. Overview (Last 30 Days)',`<div style="display:flex;gap:10px;flex-wrap:wrap;text-align:center">
 ${[['👁️ Views',views],['🛒 Sold',sold],['💰 Revenue','UGX '+rev.toLocaleString()],['🎯 Conversion',views?((sold/views)*100).toFixed(1)+'%':'0%']].map(x=>`<div style="flex:1;min-width:110px;background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px"><b style="color:#FFCC02;font-size:18px">${x[1]}</b><br><small>${x[0]}</small></div>`).join('')}</div>`)}
 ${sfBox('2. Product Performance',ranked.length?ranked.map((p,i)=>`<p>${i+1}. <b>${p.name||p.title||''}</b><br><small>👁️ ${p.views||0} • 🛒 ${p.sold||0} sold • 💰 UGX ${((p.sold||0)*(p.discount_price||p.price||0)).toLocaleString()} • Stock: ${p.stock??p.quantity??'?'}</small></p>`).join(''):'No products yet')}
 ${sfBox('3. Sales Trend & Forecast',`
 <p>Historical period used: <b>Last 30 days</b><br>Average: <b>${daily.toFixed(1)} sales/day</b></p>
 <p>📈 Next 7 days estimate: <b style="color:#FFCC02">${Math.round(daily*7)} sales</b> (~UGX ${Math.round(rev/30*7).toLocaleString()})<br>
 📈 Next 30 days estimate: <b style="color:#FFCC02">${Math.round(daily*30)} sales</b> (~UGX ${rev.toLocaleString()})</p>
 <p style="background:#7f1d1d;padding:10px;border-radius:9px">⚠️ Forecast only, <b>NOT guaranteed</b> revenue. ${sold<10?'⚠️ Not enough historical data yet for reliable forecast.':''}</p>`)}
 ${sfBox('4. Sell-Through, Stock Ageing & Replenishment',prods.length?prods.map(p=>{
   let stock=Number(p.stock??p.quantity??0),s=p.sold||0,rate=(s+stock)?Math.round(s/(s+stock)*100):0;
   let age=p.created_at?Math.floor((Date.now()-new Date(p.created_at))/864e5)+' days':'Unknown';
   return `<p><b>${p.name||p.title||''}</b><br><small>Sell-through: ${rate}% • Stock left: ${stock} • Age: ${age}</small><br>${stock<=5&&s>0?'<b style="color:#f87171">🔴 Restock soon!</b>':rate<10&&s===0?'<b style="color:#FFCC02">🟡 Slow moving, consider promotion</b>':'<b style="color:#4ade80">🟢 Healthy</b>'}</p>`}).join(''):'No products yet')}
 ${sfBox('5. Demand Suggestions',ranked.slice(0,3).map(p=>`<p>🔥 <b>${p.name||p.title||''}</b>: high demand (${p.views||0} views, ${p.sold||0} sold), keep in stock</p>`).join('')||'No data yet')}
 ${sfBox('6. Repeat Customers & Cohort',(()=>{let c=Object.keys(lyBalances());let r=c.filter(x=>ly.tx.filter(t=>t.customer===x&&t.type==='Earned').length>1);return `<p>Customers: <b>${c.length}</b> • Repeat: <b>${r.length}</b> • Retention: <b>${c.length?Math.round(r.length/c.length*100):0}%</b><br><small>Cohort: grouped by first loyalty transaction month in ledger.</small></p>`})())}
 ${sfBox('7. Estimate Assumptions','<p><small>• Based on views, sold count and price in SANNLAS<br>• Assumes last 30 days pattern continues<br>• Does not include seasonality, ads, price changes or stock-outs<br>• Estimates improve with more reliable historical data</small></p>')}`
}
let cs=JSON.parse(localStorage.getItem('cs_'+slug)||'{"segments":[]}');
function saveCS(){localStorage.setItem('cs_'+slug,JSON.stringify(cs));document.getElementById('panel').innerHTML=customersHTML()}
function custList(){
 let bal=lyBalances();
 return Object.keys(bal).map(name=>{
  let tx=ly.tx.filter(t=>t.customer===name);
  let buys=tx.filter(t=>t.type==='Earned').length;
  return {name,points:bal[name],buys,last:tx[0]?.date||'-',type:buys>1?'Repeat':'First-time'};
 }).sort((a,b)=>b.points-a.points);
}
function segMembers(s){
 return custList().filter(c=>
  (s.type==='All'||c.type===s.type)&&c.buys>=s.minBuys&&c.points>=s.minPts);
}
function customersHTML(){
 let list=custList();
 let auto=[['🔁 Repeat',list.filter(c=>c.type==='Repeat')],['🆕 First-time',list.filter(c=>c.type==='First-time')],['👑 VIP (500+ pts)',list.filter(c=>c.points>=500)],['💤 Inactive (0 pts)',list.filter(c=>c.points<=0)]];
 return `<h2 style="color:#FFCC02;margin:0">👥 Customers</h2>
 <p style="background:#7f1d1d;padding:11px;border-radius:10px">🔒 Privacy: only customers who bought from you / joined your loyalty. No private data shown.</p>
 ${sfBox('1. Customer List ('+list.length+')',list.length?list.map(c=>`<p><b>${c.name}</b> <span style="background:#FFCC02;color:#000;padding:2px 8px;border-radius:20px;font-size:11px;font-weight:900">${c.type}</span><br><small>⭐ ${c.points} pts • 🛒 ${c.buys} purchase(s) • Last: ${c.last}</small></p>`).join(''):'No customers yet. Add customers in Loyalty & Rewards first.')}
 ${sfBox('2. Auto Segments',auto.map(a=>`<p><b>${a[0]}</b>: ${a[1].length} customer(s)<br><small>${a[1].map(c=>c.name).join(', ')||'-'}</small></p>`).join(''))}
 ${sfBox('3. Create Rule-Based Segment',`
 ${mkInput('csName','Segment name e.g. VIP Repeat Buyers')}
 <select id="csType" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option>All</option><option>Repeat</option><option>First-time</option></select>
 ${mkInput('csMinBuys','Minimum purchases e.g. 2','number')}
 ${mkInput('csMinPts','Minimum points e.g. 100','number')}
 ${mkInput('csCat','Product category (optional) e.g. Phones')}
 <button onclick="createSegment()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">➕ Create Segment</button>`)}
 ${sfBox('4. My Segments & Marketing',cs.segments.length?cs.segments.map((s,i)=>{
   let m=segMembers(s);
   return `<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px;margin:8px 0">
   <b style="color:#FFCC02">${s.name}</b> (${m.length} customers)<br>
   <small>Criteria: ${s.type} • Min buys ${s.minBuys} • Min pts ${s.minPts}${s.cat?' • Category: '+s.cat:''}<br>${m.map(c=>c.name).join(', ')||'No matches yet'}</small><br>
   <button onclick="segmentToMarketing(${i})" style="margin-top:8px;padding:8px 12px;border-radius:8px;font-weight:900;background:#FFCC02;border:none">📣 Use in Marketing</button>
   <button onclick="if(confirm('Delete segment?')){cs.segments.splice(${i},1);saveCS()}" style="padding:8px 12px;border-radius:8px;font-weight:900;background:#ef4444;color:#fff;border:none">🗑️ Delete</button></div>`}).join(''):'No segments yet')}
 ${sfBox('5. Loyalty Connection','<p><small>Points, balances, repeat & retention, refund reversals, expiry and fraud checks are managed in <b>🎁 Loyalty & Rewards</b>. This page groups those same customers.</small></p>')}`
}
function createSegment(){
 if(!csName.value)return alert('Enter segment name');
 cs.segments.unshift({name:csName.value,type:csType.value,minBuys:Number(csMinBuys.value||0),minPts:Number(csMinPts.value||0),cat:csCat.value});
 saveCS();alert('✅ Segment created!');
}
function segmentToMarketing(i){
 let s=cs.segments[i],m=segMembers(s);
 mk.campaigns.unshift({name:'For '+s.name,type:'Discount',off:10,coupon:'',start:'',end:'',target:'Segment: '+s.name+' ('+m.length+')',consent:true,ids:[],views:0,clicks:0,couponUses:0,orders:0,paused:true});
 localStorage.setItem('mk_'+slug,JSON.stringify(mk));
 alert('✅ Draft campaign created in Marketing Centre for '+m.length+' customer(s). Edit it there before sending.');
}
let bk=JSON.parse(localStorage.getItem('bk_'+slug)||'{"drafts":[],"history":[],"errors":[],"status":"-"}');
function saveBK(){localStorage.setItem('bk_'+slug,JSON.stringify(bk));document.getElementById('panel').innerHTML=bulkHTML()}
function downloadCSV(name,text){
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/csv'}));a.download=name;a.click();
}
function bulkHTML(){
 return `<h2 style="color:#FFCC02;margin:0">📦 Bulk Catalogue</h2>
 <p>Active products: <b style="color:#FFCC02">${prods.length} / 300</b> • Imported drafts: <b>${bk.drafts.length}</b></p>
 ${sfBox('1. CSV Template & Export',`
 <button onclick="downloadCSV('sannlas-template.csv','name,price,stock,category,description\\nExample Phone,500000,10,Phones,Good phone')" style="padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">⬇️ Download Template</button>
 <button onclick="exportProducts()" style="padding:12px;border:none;border-radius:10px;background:#fff;font-weight:900">⬇️ Export My Products</button>
 <p><small>Columns: name, price, stock, category, description</small></p>`)}
 ${sfBox('2. CSV Product Import',`
 <input type="file" id="bkFile" accept=".csv" style="width:100%;padding:11px;background:#000;border:1px solid #FFCC02;border-radius:9px">
 <button onclick="importCSV()" style="width:100%;padding:13px;border:none;border-radius:10px;background:#FFCC02;font-weight:900;margin-top:10px">⬆️ Validate & Import</button>
 <p>Import status: <b style="color:#FFCC02">${bk.status}</b></p>`)}
 ${sfBox('3. Import Error Report',bk.errors.length?bk.errors.map(e=>`<p style="color:#f87171">❌ Row ${e.row}: ${e.msg}</p>`).join(''):'✅ No errors')}
 ${sfBox('4. Imported Drafts',bk.drafts.length?bk.drafts.map((p,i)=>`<p><b>${p.name}</b><br><small>UGX ${Number(p.price).toLocaleString()} • Stock ${p.stock} • ${p.category||'-'}</small> <button onclick="bk.drafts.splice(${i},1);saveBK()">🗑️</button></p>`).join(''):'No drafts yet')}
 ${sfBox('5. Bulk Editing (Drafts)',`
 ${mkInput('bkPct','Price change % e.g. 10 or -10','number')}
 ${mkInput('bkStock','Set stock for all drafts e.g. 20','number')}
 <button onclick="bulkEdit()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">✏️ Apply to All Drafts</button>
 <p><small>Live products must be edited via backend to protect prices/stock.</small></p>`)}
 ${sfBox('6. Import History',bk.history.length?bk.history.map(h=>`<p>${h.date} • <b>${h.file}</b><br><small>✅ ${h.ok} imported • ❌ ${h.bad} rejected • ${h.status}</small></p>`).join(''):'No imports yet')}`
}
function exportProducts(){
 let rows=[...prods.map(p=>[p.name||p.title||'',p.discount_price||p.price||0,p.stock??p.quantity??0,p.category||'',p.description||'']),
 ...bk.drafts.map(p=>[p.name,p.price,p.stock,p.category,p.description])];
 downloadCSV('my-products.csv','name,price,stock,category,description\n'+rows.map(r=>r.map(x=>'"'+String(x).replace(/"/g,'""')+'"').join(',')).join('\n'));
}
async function importCSV(){
 let f=bkFile.files[0];if(!f)return alert('Choose CSV file first');
 bk.status='Processing...';saveBK();
 let lines=(await f.text()).trim().split(/\r?\n/);lines.shift();
 let ok=[],errs=[];
 lines.forEach((line,i)=>{
  let c=line.split(',').map(x=>x.replace(/^"|"$/g,'').trim());
  if(!c[0])errs.push({row:i+2,msg:'Missing product name'});
  else if(!c[1]||isNaN(c[1])||Number(c[1])<=0)errs.push({row:i+2,msg:c[0]+' - invalid price'});
  else if(c[2]===''||isNaN(c[2])||Number(c[2])<0)errs.push({row:i+2,msg:c[0]+' - invalid stock'});
  else ok.push({name:c[0],price:Number(c[1]),stock:Number(c[2]),category:c[3]||'',description:c[4]||''});
 });
 if(prods.length+bk.drafts.length+ok.length>300){
  bk.status='Failed - 300 product limit';bk.errors=[{row:'-',msg:'Import would exceed 300 active products'}];
 }else{
  bk.drafts.push(...ok);bk.errors=errs;bk.status=ok.length?'Completed':'Failed';
 }
 bk.history.unshift({date:new Date().toISOString().slice(0,10),file:f.name,ok:bk.status==='Completed'?ok.length:0,bad:errs.length,status:bk.status});
 saveBK();alert(bk.status+': '+ok.length+' valid, '+errs.length+' errors');
}
function bulkEdit(){
 if(!bk.drafts.length)return alert('No drafts to edit');
 bk.drafts.forEach(p=>{
  if(bkPct.value)p.price=Math.round(p.price*(1+Number(bkPct.value)/100));
  if(bkStock.value!=='')p.stock=Number(bkStock.value);
 });
 saveBK();alert('✅ Bulk edit applied!');
}
let st=JSON.parse(localStorage.getItem('st_'+slug)||'{"staff":[],"approvals":[],"logs":[],"req":{"Product":true,"Price":true,"Publishing":true,"Campaign":true}}');
function saveST(){localStorage.setItem('st_'+slug,JSON.stringify(st));document.getElementById('panel').innerHTML=staffHTML()}
function stLog(type,msg){st.logs.unshift({date:new Date().toISOString().slice(0,16).replace('T',' '),type,msg})}
let stRoles={
 'Owner':'Full shop, billing, staff, campaigns, customers',
 'Marketing Manager':'Promotions, approved segments, campaign analytics',
 'Inventory Manager':'Products, bulk catalogue, stock',
 'Sales & Support':'Authorized orders, customer service',
 'Viewer':'View reports only, cannot modify records'
};
function staffHTML(){
 let total=st.staff.length+1;
 return `<h2 style="color:#FFCC02;margin:0">👨‍👩‍👧 Staff & Team</h2>
 <p>Accounts: <b style="color:#FFCC02">${total} / 10</b> including owner</p>
 <p style="background:#7f1d1d;padding:11px;border-radius:10px">🔒 Security: permissions must also be verified on the server. Frontend alone is not protection.</p>
 ${sfBox('1. Team Members',`<p><b>👑 You (Owner)</b><br><small>${stRoles['Owner']}</small></p>`+
 (st.staff.length?st.staff.map((s,i)=>`<p><b>${s.name}</b> <span style="background:#FFCC02;color:#000;padding:2px 8px;border-radius:20px;font-size:11px;font-weight:900">${s.role}</span><br><small>${s.email}<br>${stRoles[s.role]}</small><br><button onclick="stLog('Staff','Removed ${s.name}');st.staff.splice(${i},1);saveST()" style="margin-top:6px;padding:7px 11px;border-radius:8px;font-weight:900;background:#ef4444;color:#fff;border:none">🗑️ Remove</button></p>`).join(''):'<p>No staff yet</p>'))}
 ${sfBox('2. Add Staff Account',`
 ${mkInput('stName','Staff full name')}
 ${mkInput('stEmail','Staff email')}
 <select id="stRole" style="width:100%;padding:11px;border-radius:9px;margin:5px 0">${Object.keys(stRoles).slice(1).map(r=>`<option>${r}</option>`).join('')}</select>
 <button onclick="addStaff()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">➕ Add Staff</button>`)}
 ${sfBox('3. Role Permissions',Object.entries(stRoles).map(r=>`<p><b style="color:#FFCC02">${r[0]}</b><br><small>${r[1]}</small></p>`).join(''))}
 ${sfBox('4. Approval Workflows',Object.keys(st.req).map(k=>`<label style="display:block;padding:8px 0"><input type="checkbox" ${st.req[k]?'checked':''} onchange="st.req['${k}']=this.checked;stLog('Staff','${k} approval '+(this.checked?'ON':'OFF'));saveST()"> ${k} changes require owner approval</label>`).join(''))}
 ${sfBox('5. Request Approval',`
 <select id="stAppType" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option>Product</option><option>Price</option><option>Publishing</option><option>Campaign</option></select>
 ${mkInput('stAppBy','Requested by (staff name)')}
 ${mkInput('stAppMsg','Change e.g. Phone price 500k to 450k')}
 <button onclick="requestApproval()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">📨 Submit for Approval</button>`)}
 ${sfBox('6. Pending Approvals',st.approvals.length?st.approvals.map((a,i)=>`<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px;margin:8px 0"><b style="color:#FFCC02">${a.type}</b> <span style="background:${a.status==='Approved'?'#4ade80':a.status==='Rejected'?'#f87171':'#FFCC02'};color:#000;padding:2px 8px;border-radius:20px;font-size:11px;font-weight:900">${a.status}</span><br><small>By ${a.by} • ${a.date}<br>${a.msg}</small>${a.status==='Pending'?`<br><button onclick="decideApproval(${i},'Approved')" style="margin-top:8px;padding:8px 12px;border-radius:8px;font-weight:900;background:#4ade80;border:none">✅ Approve</button> <button onclick="decideApproval(${i},'Rejected')" style="padding:8px 12px;border-radius:8px;font-weight:900;background:#ef4444;color:#fff;border:none">❌ Reject</button>`:''}</div>`).join(''):'No approval requests')}
 ${sfBox('7. Activity & Audit Logs',st.logs.length?st.logs.slice(0,30).map(l=>`<p><small>${l.date}</small> <b style="color:#FFCC02">[${l.type}]</b> ${l.msg}</p>`).join(''):'No activity yet')}`
}
function addStaff(){
 if(!stName.value||!stEmail.value.includes('@'))return alert('Enter name and valid email');
 if(st.staff.length+1>=10)return alert('❌ Maximum 10 accounts including owner');
 if(st.staff.some(s=>s.email===stEmail.value))return alert('❌ Email already added');
 st.staff.unshift({name:stName.value,email:stEmail.value,role:stRole.value});
 stLog('Staff','Added '+stName.value+' as '+stRole.value);
 saveST();alert('✅ Staff added!');
}
function requestApproval(){
 if(!stAppBy.value||!stAppMsg.value)return alert('Enter staff name and change');
 let auto=!st.req[stAppType.value];
 st.approvals.unshift({type:stAppType.value,by:stAppBy.value,msg:stAppMsg.value,status:auto?'Approved':'Pending',date:new Date().toISOString().slice(0,10)});
 stLog(stAppType.value,stAppBy.value+': '+stAppMsg.value+' ('+(auto?'auto-approved':'pending')+')');
 saveST();alert(auto?'✅ Auto-approved (approval OFF for this type)':'📨 Sent to owner for approval');
}
function decideApproval(i,status){
 st.approvals[i].status=status;
 stLog(st.approvals[i].type,status+': '+st.approvals[i].msg);
 saveST();
}
let rp=JSON.parse(localStorage.getItem('rp_'+slug)||'{"apps":[],"reels":[]}');
function saveRP(){localStorage.setItem('rp_'+slug,JSON.stringify(rp));document.getElementById('panel').innerHTML=reelsHTML()}
let rpPrices={1:10000,3:25000,7:50000,30:150000};
async function loadMyReels(){
 rp.reels=await fetch('/api/sannlas/reels/user/'+slug).then(r=>r.json()).catch(()=>[]);
 if(!Array.isArray(rp.reels))rp.reels=[];
 localStorage.setItem('rp_'+slug,JSON.stringify(rp));saveRP();
}
function reelEligible(r){
 let checks=[['Video uploaded',!!r.video_url],['Published (AI approved)',r.status==='published'],['Not hidden',!r.is_hidden],['Linked to product',!!r.product_id]];
 return {checks,ok:checks.every(c=>c[1])};
}
async function uploadReelPremium(){
 let f=document.getElementById('rpVideo').files[0];
 let pid=document.getElementById('rpProd').value;
 if(!f)return alert('Select video first Boss!');
 if(f.size>50*1024*1024)return alert('Too big! Max 50MB');
 if(!pid)return alert('Select product first!');
 let p=prods.find(x=>String(x.id||x._id)===String(pid))||{};
 let me={};try{me=JSON.parse(localStorage.getItem('sannlas_user')||'{}');if(me.user)me=me.user}catch(e){}
 let email=me.email||shop.owner_email||shop.email||'';
 if(!email)return alert('Login first Boss!');
 let form=new FormData();
 form.append('video',f);form.append('video_filename',f.name);
 form.append('audio_text','');form.append('frame_text','');
 form.append('user_email',email);form.append('user_name',shopName.innerText);
 form.append('shop_name',shopName.innerText);form.append('shop_slug',slug);
 form.append('caption',document.getElementById('rpCaption').value||p.name||p.title||'New Reel 🔥');
 form.append('description',p.description||p.name||'');
 form.append('product_id',pid);form.append('price',p.discount_price||p.price||'');
 form.append('category',p.category||'');form.append('hashtags',document.getElementById('rpTags').value);
 form.append('location',shop.location||'Kampala');form.append('promo_link','/product/'+pid);
 let btn=document.getElementById('rpUploadBtn');btn.disabled=true;btn.innerText='⏳ Uploading...';
 let d=await fetch('/api/sannlas/reels/upload',{method:'POST',body:form}).then(r=>r.json()).catch(e=>({success:false,error:e.message}));
 btn.disabled=false;btn.innerText='🚀 Upload Reel';
 if(!d.success)return alert('❌ '+(d.error||'Upload failed'));
 alert('✅ Reel uploaded! Status: '+d.status);
 loadMyReels();
}
let ps=JSON.parse(localStorage.getItem('ps_'+slug)||'{"tickets":[]}');
function savePS(){localStorage.setItem('ps_'+slug,JSON.stringify(ps));document.getElementById('panel').innerHTML=psHTML()}
function submitTicket(){
 let cat=document.getElementById('psCat').value,msg=document.getElementById('psMsg').value.trim();
 if(!msg)return alert('Describe the problem Boss!');
 let critical=['Account access','Checkout / payments'].includes(cat);
 ps.tickets.unshift({id:'PS-'+Date.now().toString().slice(-6),cat,msg,critical,status:critical?'🚨 Escalated':'⏳ In Priority Queue',date:new Date().toLocaleString()});
 localStorage.setItem('ps_'+slug,JSON.stringify(ps));
 alert('✅ Ticket submitted to Priority Queue');savePS();
}
function psHTML(){
 let health=[['Products uploaded',prods.length>0],['Shop name set',!!shopName.innerText],['Reel published',(rp.reels||[]).some(r=>r.status==='published')],['No rejected reels waiting',!(rp.reels||[]).some(r=>r.status==='rejected')]];
 return `<div style="background:#111;border:2px solid #FFCC02;border-radius:14px;padding:16px;margin:14px 0">
 <h2 style="color:#FFCC02">⭐ 11. Priority Customer Support</h2>
 <p>Premium priority queue. Support hours: <b style="color:#FFCC02">Mon-Sat, 8am-8pm EAT</b>. Priority depends on capacity, no guaranteed response time.</p>
 ${sfBox('1. Submit Priority Ticket',`
 <select id="psCat" style="width:100%;padding:11px;border-radius:9px"><option>Account access</option><option>Checkout / payments</option><option>Products</option><option>Reels</option><option>Orders / delivery</option><option>Other</option></select>
 <textarea id="psMsg" placeholder="Describe problem clearly..." style="width:100%;padding:11px;border-radius:9px;margin:8px 0;min-height:80px"></textarea>
 <p><small>🚨 Account access + checkout problems are auto-escalated as critical.</small></p>
 <button onclick="submitTicket()" style="width:100%;padding:13px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">⭐ Submit to Priority Queue</button>`)}
 ${sfBox('2. My Support Tickets',ps.tickets.length?ps.tickets.map(t=>`<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px;margin:10px 0"><b>${t.id}</b> • ${t.cat}<br><small>${t.date}</small><p>${t.msg}</p><b style="color:#FFCC02">${t.status}</b></div>`).join(''):'<p>No tickets yet.</p>')}
 ${sfBox('3. Shop Health Checklist',health.map(h=>`<p>${h[1]?'✅':'❌'} ${h[0]}</p>`).join(''))}
 ${sfBox('4. Help Resources',`<p>📦 Upload products from My Shop<br>🎬 Upload reels in Reels Promotion above<br>💰 Check price + stock before promoting<br>🚨 Locked out / checkout broken? Submit critical ticket above</p>`)}
 </div>`;
}
function reelsHTML(){
 return `<h2 style="color:#FFCC02;margin:0">🎬 Reels Promotion</h2>
 <p style="background:#7f1d1d;padding:11px;border-radius:10px">⚠️ Reel advertising may require <b>separate payment</b> beyond Premium. Charged only if approved.</p>
 ${sfBox('1. Upload New Reel',`
 <input type="file" id="rpVideo" accept="video/*" style="width:100%;padding:11px;background:#000;border:1px solid #FFCC02;border-radius:9px">
 <p><small>MP4/MOV, max 50MB, max 100 seconds</small></p>
 <select id="rpProd" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option value="">-- Select product from your shop --</option>${prods.map(p=>`<option value="${p.id||p._id}">${p.name||p.title||''} - UGX ${Number(p.discount_price||p.price||0).toLocaleString()}</option>`).join('')}</select>
 ${mkInput('rpCaption','Caption e.g. New collection 🔥')}
 ${mkInput('rpTags','Hashtags e.g. #kampala #fashion')}
 <button id="rpUploadBtn" onclick="uploadReelPremium()" style="width:100%;padding:13px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">🚀 Upload Reel</button>
 <p><small>AI moderation checks every reel: published / pending_review / rejected.</small></p>`)}
 ${sfBox('2. My Reels',`<button onclick="loadMyReels()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">🔄 Load My Reels</button>
 ${rp.reels.length?'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:12px">'+rp.reels.map((r,i)=>{let e=reelEligible(r);return `<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:10px;min-width:0">
 <video src="${r.video_url||''}" controls muted playsinline preload="metadata" style="width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:9px;background:#000"></video>
 <p><b>${r.caption||'Reel '+(i+1)}</b><br><small>Status: <b style="color:#FFCC02">${r.status||'-'}</b> • 👁️ ${r.views||0} • ❤️ ${r.likes||0} • ↗️ ${r.shares||0}<br>${e.checks.map(c=>(c[1]?'✅':'❌')+' '+c[0]).join('<br>')}</small></p>
 <select id="rpDays${i}" style="width:100%;padding:11px;border-radius:9px;margin:5px 0">${Object.entries(rpPrices).map(x=>`<option value="${x[0]}">${x[0]} Day(s) - UGX ${x[1].toLocaleString()}</option>`).join('')}</select>
 <button onclick="submitReel(${i})" ${e.ok?'':'disabled'} style="width:100%;padding:12px;border:none;border-radius:10px;background:${e.ok?'#FFCC02':'#555'};font-weight:900">${e.ok?'📨 Submit for Promotion Review':'❌ Not Eligible'}</button></div>`}).join('')+'</div>':'<p>No reels loaded yet. Tap Load My Reels.</p>'}`)}
 ${sfBox('3. Promotion Status & Charges',rp.apps.length?rp.apps.map((a,i)=>`<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px;margin:8px 0"><b style="color:#FFCC02">${a.title}</b> <span style="background:${a.status==='Approved'?'#4ade80':a.status==='Rejected'?'#f87171':'#FFCC02'};color:#000;padding:2px 8px;border-radius:20px;font-size:11px;font-weight:900">${a.status}</span><br><small>${a.days} day(s) • UGX ${Number(a.total).toLocaleString()} (${a.status==='Approved'?'Payable':'Charged only if approved'})<br>Submitted: ${a.date} • Ends: ${a.until}</small><br><button onclick="rp.apps.splice(${i},1);saveRP()" style="margin-top:8px;padding:8px 12px;border-radius:8px;font-weight:900">🗑️ Remove</button></div>`).join('')+`<hr><b>Total Approved: UGX ${rp.apps.filter(a=>a.status==='Approved').reduce((s,a)=>s+Number(a.total),0).toLocaleString()}</b>`:'No submissions yet')}`
}
function submitReel(i){
 let r=rp.reels[i],days=Number(document.getElementById('rpDays'+i).value),total=rpPrices[days];
 if(rp.apps.some(a=>a.id===String(r.id||r._id||i)&&a.status==='Pending'))return alert('Already pending review');
 if(!confirm('Submit for '+days+' day(s)?\nUGX '+total.toLocaleString()+' if approved (separate from Premium)'))return;
 let d=new Date();d.setDate(d.getDate()+days);
 rp.apps.unshift({id:String(r.id||r._id||i),title:r.caption||r.title||'Reel '+(i+1),days,total,status:'Pending Review',date:new Date().toISOString().slice(0,10),until:d.toISOString().slice(0,10)});
 saveRP();alert('✅ Submitted! Status: Pending Review');
}
let sb=JSON.parse(localStorage.getItem('sb_'+slug)||'{"plan":"Premium","status":"Active","expiry":"","locations":1,"staffLimit":10,"autoRenewAds":false,"requests":[]}');
if(!sb.expiry){let d=new Date();d.setDate(d.getDate()+30);sb.expiry=d.toISOString().slice(0,10)}
function saveSB(){localStorage.setItem('sb_'+slug,JSON.stringify(sb));document.getElementById('panel').innerHTML=subscriptionHTML()}
function sbRequest(type){
 sb.requests.unshift({type,date:new Date().toISOString().slice(0,10),status:'Pending Payment Verification'});
 saveSB();alert('📨 '+type+' requested. Premium activates ONLY after server-verified payment.');
}
function subscriptionHTML(){
 let days=Math.ceil((new Date(sb.expiry)-Date.now())/864e5);
 let excess=Math.max(0,prods.length-300);
 return `<h2 style="color:#FFCC02;margin:0">👑 Subscription</h2>
 ${sfBox('1. Current Plan',`<p>Plan: <b style="color:#FFCC02">${sb.plan}</b> • UGX 50,000 / month<br>Status: <b>${sb.status}</b> • Expires: ${sb.expiry} (${days} days left)<br><small>Activation only after server-verified payment event. Frontend status is display only.</small></p>
 <button onclick="sbRequest('Renew Premium - UGX 50,000')" style="width:100%;padding:13px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">🔄 Renew / Pay UGX 50,000</button>`)}
 ${sfBox('2. Product Limit',`<p><b style="color:#FFCC02">${prods.length} / 300</b> active products</p>
 <div style="background:#000;border-radius:20px;height:14px;overflow:hidden"><div style="height:100%;width:${Math.min(100,prods.length/300*100)}%;background:#FFCC02"></div></div>
 <p>${excess?'<b style="color:#f87171">❌ '+excess+' excess. Existing products preserved, but no new publishing until under limit.</b>':'✅ You can publish '+(300-prods.length)+' more. Limit enforced server-side.'}</p>`)}
 ${sfBox('3. Locations & Staff Allowance',`<p>📍 Locations included: <b>${sb.locations}</b> (extra locations need separate entitlement)<br>👥 Staff allowance: <b>${sb.staffLimit}</b> incl. owner <small>(configurable, exact Premium number to confirm)</small><br>Current staff accounts: ${st.staff.length+1}</p>
 <button onclick="sbRequest('Extra Location')" style="padding:11px;border:none;border-radius:9px;background:#FFCC02;font-weight:900">➕ Request Extra Location</button>`)}
 ${sfBox('4. Upgrade / Downgrade',`
 <select id="sbPlan" style="width:100%;padding:11px;border-radius:9px"><option>Premium - UGX 50,000/mo</option><option>Business</option><option>Free</option></select>
 <p><small>✅ Business records, products and loyalty balances are preserved.<br>⏸️ Campaigns pause/end per disclosed terms on downgrade/expiry.<br>🚫 New publishing blocked until under lower plan limit.</small></p>
 <button onclick="sbRequest('Change to '+document.getElementById('sbPlan').value)" style="width:100%;padding:12px;border:none;border-radius:10px;background:#fff;font-weight:900">📨 Request Plan Change</button>
 <button onclick="mk.campaigns.forEach(c=>c.paused=true);localStorage.setItem('mk_'+slug,JSON.stringify(mk));alert('⏸️ All campaigns paused')" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900;margin-top:8px">⏸️ Pause Campaigns (Downgrade/Expiry)</button>`)}
 ${sfBox('5. Loyalty & Advertising Protection',`<p>🎁 Loyalty balances preserved after expiry/downgrade: <b>${Object.keys(lyBalances()).length} customer(s)</b>, redeemable per disclosed rules, never deleted silently.</p>
 <label><input type="checkbox" ${sb.autoRenewAds?'checked':''} onchange="sb.autoRenewAds=this.checked;saveSB()"> Auto-renew sponsored placements</label>
 <p><small>${sb.autoRenewAds?'⚠️ Ads will auto-charge on renewal.':'✅ No unauthorised continued ad charges. Ads stop at end date.'}</small></p>`)}
 ${sfBox('6. Additional Charges',`<p><small>Separate charges may apply, confirmed before launch:<br>• Paid promotions / Reels advertising<br>• Messaging services<br>• Transaction services<br>• External integrations</small></p>`)}
 ${sfBox('7. Requests & Verification',sb.requests.length?sb.requests.map((r,i)=>`<p><b>${r.type}</b><br><small>${r.date} • <span style="color:#FFCC02">${r.status}</span></small> <button onclick="sb.requests.splice(${i},1);saveSB()">🗑️</button></p>`).join(''):'No requests yet')}`;
}
let sec=JSON.parse(localStorage.getItem('sec_'+slug)||'{"vacation":false,"notifyOrders":true,"notifySupport":true,"notifyLowStock":true,"showPhone":true,"showLocation":true,"marketingConsent":true}');
function saveSEC(){localStorage.setItem('sec_'+slug,JSON.stringify(sec));document.getElementById('panel').innerHTML=securityHTML()}
function securityHTML(){
 let me={};try{me=JSON.parse(localStorage.getItem('sannlas_user')||'{}');if(me.user)me=me.user}catch(e){}
 let checks=[['Logged in (Authentication)',!!me.email],['Shop ownership email matches',!!me.email&&(me.email===(shop.owner_email||shop.email))],['Shop logo added',!!(shop.logo||shop.logo_url)],['Phone number added',!!shop.phone],['Staff roles configured',st.staff.length>0],['Approval workflows ON',Object.values(st.req).some(v=>v)],['Audit log active',st.logs.length>0],['Products within 300 limit',prods.length<=300]];
 let score=Math.round(checks.filter(c=>c[1]).length/checks.length*100);
 let toggle=(k,label)=>`<label style="display:block;padding:9px 0"><input type="checkbox" ${sec[k]?'checked':''} onchange="sec['${k}']=this.checked;saveSEC()"> ${label}</label>`;
 return `<h2 style="color:#FFCC02;margin:0">🛡️ Security & Settings</h2>
 ${sfBox('1. Security Score',`<b style="font-size:34px;color:${score>=75?'#4ade80':score>=50?'#FFCC02':'#f87171'}">${score}%</b>
 <div style="background:#000;border-radius:20px;height:14px;overflow:hidden;margin:8px 0"><div style="height:100%;width:${score}%;background:${score>=75?'#4ade80':'#FFCC02'}"></div></div>
 ${checks.map(c=>`<p>${c[1]?'✅':'❌'} ${c[0]}</p>`).join('')}`)}
 ${sfBox('2. Account & Ownership',`<p>👤 Logged in as: <b>${me.email||'Not logged in (TEST MODE)'}</b><br>🏪 Shop: <b>${shopName.innerText}</b> (@${slug})<br>📧 Owner email: ${shop.owner_email||shop.email||'-'}<br>📱 Phone: ${shop.phone||'-'}</p>
 <p style="background:#7f1d1d;padding:10px;border-radius:9px">⚠️ TEST MODE is ON in code (<b>isOwner=true</b>). Lock this before launch so only the real owner sees this dashboard.</p>`)}
 ${sfBox('3. Platform Protections (Server-Side)',`<p><small>🔐 API authentication • 👑 Server entitlement verification (browser cannot unlock Premium)<br>🏪 Shop ownership checks • 📁 File/upload validation (50MB, MP4/MOV)<br>✏️ Input validation • 🚦 Rate limiting • 📄 Pagination<br>💳 Payment verification server-side • 🔁 Idempotency (no duplicate loyalty points)<br>💾 Backups • 📡 Monitoring • ♻️ Recovery testing • 🔑 Secret protection<br><b>These must be enforced on backend, this page only displays status.</b></small></p>`)}
 ${sfBox('4. Audit Log',st.logs.length?st.logs.slice(0,15).map(l=>`<p><small>${l.date}</small> <b style="color:#FFCC02">[${l.type}]</b> ${l.msg}</p>`).join(''):'No activity recorded yet. Actions in Staff & Team appear here.')}
 ${sfBox('5. Shop Settings',toggle('vacation','🏖️ Vacation mode (pause new orders)')+toggle('showPhone','📱 Show phone number to customers')+toggle('showLocation','📍 Show shop location'))}
 ${sfBox('6. Notification Settings',toggle('notifyOrders','🛒 New order alerts')+toggle('notifySupport','🎧 Support ticket updates')+toggle('notifyLowStock','📦 Low stock alerts'))}
 ${sfBox('7. Privacy & Consent',toggle('marketingConsent','📣 Only message customers who consented')+'<p><small>Customer data: only buyers/loyalty members you are authorised to use. Respect opt-outs and quiet hours.</small></p>')}
 ${sfBox('8. Your Data',`<button onclick="syncPremium(true)" style="width:100%;padding:12px;border:none;border-radius:10px;background:#4ade80;font-weight:900;margin-bottom:8px">☁️ Save Premium Data to Server Now</button><button onclick="exportProducts()" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">⬇️ Export My Products (Backup)</button>
 <button onclick="if(confirm('Clear local Premium settings on this device? Shop data on server is NOT deleted.')){['sf_','mk_','pv_','ly_','cs_','bk_','st_','rp_','ps_','sb_','sec_','au_'].forEach(k=>localStorage.removeItem(k+slug));alert('Cleared. Reload page.')}" style="width:100%;padding:12px;border:none;border-radius:10px;background:#ef4444;color:#fff;font-weight:900;margin-top:8px">🗑️ Clear Local Settings</button>`)}`;
}
let au=JSON.parse(localStorage.getItem('au_'+slug)||'{"rules":[],"optouts":[],"sent":[],"quietFrom":"22:00","quietTo":"07:00","maxPerWeek":2}');
function saveAU(){localStorage.setItem('au_'+slug,JSON.stringify(au));document.getElementById('panel').innerHTML=automationsHTML()}
function inQuietHours(){
 let now=new Date(),mins=now.getHours()*60+now.getMinutes();
 let f=au.quietFrom.split(':'),t=au.quietTo.split(':');
 let from=+f[0]*60+ +f[1],to=+t[0]*60+ +t[1];
 return from>to?(mins>=from||mins<to):(mins>=from&&mins<to);
}
function automationsHTML(){
 return `<h2 style="color:#FFCC02;margin:0">📩 Automated Follow-ups</h2>
 <p style="background:#1f2937;padding:11px;border-radius:10px">ℹ️ Messages send only with customer consent. ${inQuietHours()?'🌙 <b>Quiet hours active now, sending paused.</b>':'☀️ Outside quiet hours.'}</p>
 ${sfBox('1. Create Automation',`
 <select id="auTrigger" style="width:100%;padding:11px;border-radius:9px;margin:5px 0"><option>After completed purchase</option><option>After eligible interaction</option><option>After marketing campaign</option><option>Abandoned cart reminder</option><option>Low stock alert to followers</option></select>
 ${mkInput('auName','Automation name e.g. Thank You Message')}
 <textarea id="auMsg" rows="3" placeholder="Template e.g. Hi {name}, thank you for buying from {shop}! ⭐ You earned loyalty points." style="width:100%;padding:11px;border-radius:9px"></textarea>
 <label style="display:block;padding:8px 0"><input type="checkbox" id="auConsent" checked> Only customers who consented</label>
 <button onclick="createAutomation()" style="width:100%;padding:13px;border:none;border-radius:10px;background:#FFCC02;font-weight:900">➕ Create Automation</button>`)}
 ${sfBox('2. My Automations',au.rules.length?au.rules.map((r,i)=>`<div style="background:#000;border:1px solid #FFCC02;border-radius:10px;padding:12px;margin:8px 0"><b style="color:#FFCC02">${r.name}</b> <span style="background:${r.on?'#4ade80':'#555'};color:#000;padding:2px 8px;border-radius:20px;font-size:11px;font-weight:900">${r.on?'ON':'OFF'}</span><br><small>Trigger: ${r.trigger}<br>${r.msg}<br>Consent only: ${r.consent?'Yes':'No'} • Sent: ${r.sent||0}</small><br>
 <button onclick="au.rules[${i}].on=!au.rules[${i}].on;saveAU()" style="margin-top:8px;padding:8px 12px;border-radius:8px;font-weight:900">${r.on?'⏸️ Pause':'▶️ Activate'}</button>
 <button onclick="testAutomation(${i})" style="padding:8px 12px;border-radius:8px;font-weight:900;background:#FFCC02;border:none">🧪 Test Send</button>
 <button onclick="if(confirm('Delete automation?')){au.rules.splice(${i},1);saveAU()}" style="padding:8px 12px;border-radius:8px;font-weight:900;background:#ef4444;color:#fff;border:none">🗑️</button></div>`).join(''):'No automations yet')}
 ${sfBox('3. Quiet Hours & Frequency Limits',`
 🌙 Quiet from <input id="auFrom" type="time" value="${au.quietFrom}" style="padding:10px;border-radius:8px"> to <input id="auTo" type="time" value="${au.quietTo}" style="padding:10px;border-radius:8px"><br><br>
 Max <input id="auMax" type="number" value="${au.maxPerWeek}" style="width:70px;padding:10px;border-radius:8px"> messages per customer per week
 <button onclick="au.quietFrom=auFrom.value;au.quietTo=auTo.value;au.maxPerWeek=auMax.value;saveAU();alert('✅ Saved')" style="width:100%;padding:12px;border:none;border-radius:10px;background:#FFCC02;font-weight:900;margin-top:12px">💾 Save Limits</button>`)}
 ${sfBox('4. Opt-Out Management',`
 ${mkInput('auOpt','Customer name / email to opt out')}
 <button onclick="if(auOpt.value){au.optouts.unshift(auOpt.value);saveAU();alert('🚫 Opted out: '+auOpt.value)}" style="width:100%;padding:12px;border:none;border-radius:10px;background:#ef4444;color:#fff;font-weight:900">🚫 Add Opt-Out</button>
 ${au.optouts.length?au.optouts.map((o,i)=>`<p>🚫 ${o} <button onclick="au.optouts.splice(${i},1);saveAU()">Remove</button></p>`).join(''):'<p>No opt-outs</p>'}`)}
 ${sfBox('5. Sent Log',au.sent.length?au.sent.slice(0,15).map(s=>`<p><small>${s.date}</small> <b>${s.name}</b> → ${s.to}<br><small>${s.msg}</small></p>`).join(''):'Nothing sent yet')}`;
}
function createAutomation(){
 if(!auName.value||!auMsg.value)return alert('Enter name and message template');
 au.rules.unshift({name:auName.value,trigger:auTrigger.value,msg:auMsg.value,consent:auConsent.checked,on:true,sent:0});
 saveAU();alert('✅ Automation created!');
}
function testAutomation(i){
 let r=au.rules[i];
 if(!r.on)return alert('Automation is OFF');
 if(inQuietHours())return alert('🌙 Quiet hours! Message queued until '+au.quietTo);
 let cust=custList().filter(c=>!au.optouts.includes(c.name));
 if(!cust.length)return alert('No eligible customers (add loyalty customers, check opt-outs)');
 let weekAgo=Date.now()-7*864e5;
 cust=cust.filter(c=>au.sent.filter(s=>s.to===c.name&&new Date(s.date)>weekAgo).length<au.maxPerWeek);
 if(!cust.length)return alert('Frequency limit reached for all customers this week');
 cust.forEach(c=>{
  au.sent.unshift({name:r.name,to:c.name,msg:r.msg.replace('{name}',c.name).replace('{shop}',shopName.innerText),date:new Date().toISOString().slice(0,16).replace('T',' ')});
  r.sent=(r.sent||0)+1;
 });
 saveAU();alert('✅ Sent to '+cust.length+' consented customer(s), opt-outs skipped');
}
function premiumBundle(){return {sf,mk,pv,ly,cs,bk,st,rp:{apps:rp.apps,reels:[]},ps,sb,sec,au}}
let _lastSync='';
async function syncPremium(show){
 let body=JSON.stringify(premiumBundle());
 if(body===_lastSync&&!show)return;
 let d=await fetch('/api/premium/'+slug+'/data',{method:'POST',headers:{'Content-Type':'application/json'},body}).then(r=>r.json()).catch(e=>({success:false,error:e.message}));
 if(d.success){_lastSync=body;if(show)alert('☁️ Premium data saved to server!')}
 else if(show)alert('❌ Save failed: '+(d.error||''));
}
async function loadPremium(){
 let d=await fetch('/api/premium/'+slug+'/data').then(r=>r.json()).catch(()=>({}));
 if(!d||!Object.keys(d).length){syncPremium();return}
 if(d.sf)sf=d.sf;if(d.mk)mk=d.mk;if(d.pv)pv=d.pv;if(d.ly)ly=d.ly;if(d.cs)cs=d.cs;
 if(d.bk)bk=d.bk;if(d.st)st=d.st;if(d.ps)ps=d.ps;if(d.sb)sb=d.sb;if(d.sec)sec=d.sec;if(d.au)au=d.au;
 if(d.rp)rp.apps=d.rp.apps||[];
 [['sf',sf],['mk',mk],['pv',pv],['ly',ly],['cs',cs],['bk',bk],['st',st],['ps',ps],['sb',sb],['sec',sec],['au',au]].forEach(x=>localStorage.setItem(x[0]+'_'+slug,JSON.stringify(x[1])));
 _lastSync=JSON.stringify(premiumBundle());
 console.log('☁️ Premium data loaded from server');
}
setInterval(()=>syncPremium(),15000);
load().then(()=>loadPremium());
</script></body></html>
"""
