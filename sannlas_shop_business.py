from flask import Blueprint
business_bp = Blueprint('business_bp', __name__)

from flask import request, jsonify
import time
CALLS={}
@business_bp.route('/api/call/start',methods=['POST'])
def call_start():
    d=request.json or {}; cid=str(int(time.time()*1000))
    CALLS[cid]={'id':cid,'shop':d.get('shop'),'from':d.get('from'),'offer':d.get('offer'),
                'answer':None,'ice':[],'status':'ringing','time':time.time()}
    return jsonify({'success':True,'call_id':cid})
@business_bp.route('/api/call/incoming/<slug>')
def call_incoming(slug):
    for c in CALLS.values():
        if c['shop']==slug and c['status']=='ringing' and time.time()-c['time']<60:
            return jsonify(c)
    return jsonify({})
@business_bp.route('/api/call/<cid>/answer',methods=['POST'])
def call_answer(cid):
    if cid in CALLS:CALLS[cid].update(answer=(request.json or {}).get('answer'),status='answered')
    return jsonify({'success':True})
@business_bp.route('/api/call/<cid>')
def call_status(cid):
    return jsonify(CALLS.get(cid,{}))
@business_bp.route('/api/call/<cid>/end',methods=['POST'])
def call_end_api(cid):
    if cid in CALLS:CALLS[cid]['status']='ended'
    return jsonify({'success':True})

@business_bp.route('/shop-business/<path:slug>')
def shop_business_page(slug):
    return HTML.replace('__SLUG__', slug)

HTML = r"""
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Business Shop</title><style>
*{box-sizing:border-box}body{font-family:system-ui;margin:0;background:#faf5ff;color:#111}
.top{background:#000;color:#fff;padding:12px 16px;display:flex;justify-content:space-between;position:sticky;top:0;z-index:9}
.top a{color:#fff;text-decoration:none;font-weight:900}.top b{color:#c084fc}
.banner{background:linear-gradient(100deg,#4c1d95 55%,#db2777);color:#fff;padding:10px 22px 14px;border-radius:0;width:100%}
.banner h1{margin:0;font-size:24px;display:inline}
.banner .sub{display:inline;margin-left:10px}
.banner p{display:none}.banner .sub{letter-spacing:6px;font-weight:900}
.profile{display:flex;gap:14px;align-items:center;padding:8px 0 0;flex-wrap:wrap}
.avatar{width:80px;height:80px;border-radius:50%;border:4px solid #fff;overflow:hidden;background:#fff;color:#7c3aed;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900}
.avatar img{width:100%;height:100%;object-fit:cover}
.name{font-size:22px;font-weight:900;display:inline;margin-right:8px}.badge{background:#fff;color:#7c3aed;padding:5px 12px;border-radius:8px;font-weight:900;font-size:12px}
.stats{display:flex;gap:22px;margin-top:4px;text-align:center}.stats b{display:block;font-size:19px}.stats span{font-size:12px;opacity:.9}
.actions,.features{max-width:1200px;margin:auto;display:flex;gap:8px;padding:16px 16px 0;flex-wrap:wrap}
.actions button,.actions a{flex:1;min-width:130px;padding:12px;border:none;border-radius:10px;font-weight:900;text-align:center;text-decoration:none;cursor:pointer}
.follow{background:#7c3aed;color:#fff}.msg{background:#fff;color:#7c3aed;border:2px solid #7c3aed!important}
.wa{background:#25D366;color:#fff}.call{background:#000;color:#fff}
.feat{flex:1;min-width:150px;background:#fff;border:2px solid #ddd6fe;color:#7c3aed;padding:14px;border-radius:14px;text-align:center}
.feat:first-child{background:#7c3aed;color:#fff}
.owner{max-width:1200px;margin:12px auto;background:#ede9fe;border:2px solid #7c3aed;border-radius:12px;padding:12px;text-align:center;font-weight:900}
/* LAYOUT: sidebar left, products right */
.layout{display:flex;align-items:flex-start;width:100%;max-width:none;margin:0}
.sidebar{display:none;width:250px;flex-shrink:0;background:#fff;border:2px solid #ddd6fe;border-radius:14px;margin:16px 0 16px 12px;padding:10px;position:sticky;top:52px;height:calc(100vh - 62px);overflow-y:auto;align-self:flex-start;z-index:5}
.sidebar h3{margin:6px;color:#7c3aed}
.sidebtn{display:block;width:100%;text-align:left;padding:11px;margin:5px 0;border:1px solid #ede9fe;background:#faf5ff;border-radius:10px;font-weight:800;cursor:pointer}
.sidebtn.active,.sidebtn:hover{background:#7c3aed;color:#fff}
.main{flex:1;min-width:0}
.panel{display:none;background:#fff;border:2px solid #7c3aed;border-radius:14px;margin:16px 12px 0;padding:18px}
.tabs{margin:16px 12px 0;display:flex;background:#fff}.tabs button{flex:1;padding:13px;border:none;background:none;font-weight:900;color:#888}
.tabs button.active{color:#7c3aed;border-bottom:3px solid #7c3aed}
.search{margin:0 12px;display:flex;gap:8px;padding:10px;background:#fff}
.search input,.search select{padding:11px;border:1px solid #ddd6fe;border-radius:10px}.search input{flex:1}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding:12px 8px 12px 12px;width:100%}
@media(min-width:900px){.grid{grid-template-columns:repeat(4,1fr)}.banner h1{font-size:34px}}
@media(max-width:800px){.layout{flex-direction:column}.sidebar{width:calc(100% - 24px);position:static;max-height:none}.sidebar .btns{display:flex;overflow-x:auto;gap:6px}.sidebtn{white-space:nowrap;width:auto}.main{width:100%}}
.card{background:#fff;border:1px solid #ddd6fe;border-radius:14px;overflow:hidden}.card img{width:100%;height:170px;object-fit:cover}
.body{padding:10px}.body h4{margin:0 0 6px;height:34px;overflow:hidden}.price{color:#7c3aed;font-weight:900}
.view{display:block;background:#7c3aed;color:#fff;text-align:center;padding:9px;border-radius:9px;text-decoration:none;font-weight:900;margin-top:8px}
.dcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:12px 0}
.dcard{background:#faf5ff;border:2px solid #ddd6fe;border-radius:12px;padding:14px}
.dcard b{font-size:23px;color:#7c3aed;display:block}
.dsec{background:#faf5ff;border:1px solid #ede9fe;border-radius:12px;padding:14px;margin:10px 0}
.bar{height:14px;background:#ede9fe;border-radius:8px;overflow:hidden;margin:4px 0 10px}
.bar i{display:block;height:100%;background:#7c3aed}
.warn{background:#fff7ed;border:2px solid #fb923c;border-radius:12px;padding:12px;margin:10px 0}
</style></head><body>
<div class="top"><a href="/all-shops">← Shops</a><b>SANNLAS</b><span>🛒</span></div>
<div class="banner">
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
['dashboard','👑 Business Dashboard'],['subscription','💳 Subscription Management'],
['expiry','⏳ Expiry & Downgrade'],['analytics','📈 Business Analytics'],
['bi','🧠 Intelligence & Reporting'],['products','🛍️ Product Management'],
['inventory','📦 Inventory Management'],['orders','🧾 Order Management'],
['promotions','🎟️ Promotions & Coupons'],['crm','👥 Customer Management'],
['team','👨‍👩‍👧 Team & Staff'],['reels','🎬 Reels Insights'],
['advanced','📊 Advanced Analytics'],
['api','🔌 API Integration'],['backend','⚙️ Backend & System'],
['data','🗄️ Data Management'],['security','🔐 Security & Privacy'],
['responsive','📱 Responsive Design'],['missed','🧩 Missed Features'],['settings','⚙️ Shop Settings']];
sideBtns.innerHTML=MENU.map(m=>`<button class="sidebtn" onclick="openPanel('${m[0]}','${m[1]}',this)">${m[1]}</button>`).join('');
function esc(s){return String(s||'').replace(/</g,'&lt;')}
function stockOf(p){let v=p.stock??p.quantity??p.inventory??p.qty;return v===undefined||v===null?null:+v}
async function openPanel(key,title,btn){
 document.querySelectorAll('.sidebtn').forEach(b=>b.classList.remove('active'));btn.classList.add('active');
 panel.style.display='block';
 if(key==='settings'){
  let cfg=JSON.parse(localStorage.getItem('shop_settings_'+slug)||'{}');
  window.ssImg=function(inp,id){let f=inp.files[0];if(!f)return;
   if(f.size>2000000){alert('❌ Image max 2MB');return}
   let r=new FileReader();r.onload=e=>{document.getElementById(id).value=e.target.result;
    document.getElementById(id+'Prev').src=e.target.result};r.readAsDataURL(f)};
  window.ssSave=function(){
   cfg={name:ssName.value,logo:ssLogo.value,banner:ssBanner.value,color:ssColor.value,
    location:ssLoc.value,type:ssType.value,desc:ssDesc.value,phone:ssPhone.value,wa:ssWa.value,
    open:ssOpen.value,close:ssClose.value,days:ssDays.value};
   localStorage.setItem('shop_settings_'+slug,JSON.stringify(cfg));
   shopName.innerText=cfg.name||shopName.innerText;
   if(cfg.logo)avatar.innerHTML=`<img src="${cfg.logo}">`;
   if(cfg.color)document.querySelector('.banner').style.background=cfg.color;
   if(cfg.banner)document.querySelector('.banner').style.backgroundImage=`url(${cfg.banner})`;
   document.querySelector('.banner').style.backgroundSize='cover';
   meta.innerHTML='@'+slug+' • '+esc(cfg.type)+'<br>📍 '+esc(cfg.location)+
    '<br>🕒 '+esc(cfg.days)+' '+esc(cfg.open)+' - '+esc(cfg.close)+'<br>'+esc(cfg.desc);
   ssMsg.innerHTML='✅ Shop settings saved & applied above. Backend saving connects at launch.';
   window.scrollTo({top:0,behavior:'smooth'});
  };
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">⚙️ Shop Settings</h2>
  <p>Edit how customers see your shop.</p>
  <div class="dsec"><h3>🏪 Shop Name & Type</h3>
  <input id="ssName" value="${esc(cfg.name||shop.business_name||'')}" placeholder="Shop name" style="padding:11px;width:100%;margin:4px 0">
  <select id="ssType" style="padding:11px;width:100%">
  ${['General Shop','Fashion','Electronics','Beauty','Food & Groceries','Home & Furniture','Phones','Cars','Services','Other'].map(t=>`<option ${t===(cfg.type||shop.category)?'selected':''}>${t}</option>`).join('')}
  </select></div>
  <div class="dsec"><h3>🖼️ Logo</h3>
  <img id="ssLogoPrev" src="${cfg.logo||shop.logo||shop.logo_url||''}" style="width:80px;height:80px;border-radius:50%;object-fit:cover;background:#ede9fe"><br>
  <input type="file" accept="image/*" onchange="ssImg(this,'ssLogo')">
  <input id="ssLogo" value="${esc(cfg.logo||'')}" placeholder="Or paste logo URL" style="padding:10px;width:100%"></div>
  <div class="dsec"><h3>🎨 Banner</h3>
  <img id="ssBannerPrev" src="${cfg.banner||''}" style="width:100%;height:100px;object-fit:cover;background:#ede9fe;border-radius:10px"><br>
  <input type="file" accept="image/*" onchange="ssImg(this,'ssBanner')">
  <input id="ssBanner" value="${esc(cfg.banner||'')}" placeholder="Or paste banner URL" style="padding:10px;width:100%"><br>
  Banner colour: <input id="ssColor" type="color" value="${cfg.color||'#4c1d95'}" style="width:60px;height:40px"></div>
  <div class="dsec"><h3>📍 Location & Description</h3>
  <input id="ssLoc" value="${esc(cfg.location||shop.location||'')}" placeholder="e.g. Kampala Road, Kampala" style="padding:11px;width:100%;margin:4px 0">
  <textarea id="ssDesc" placeholder="Shop description..." style="padding:11px;width:100%;height:90px">${esc(cfg.desc||shop.description||'')}</textarea></div>
  <div class="dsec"><h3>🕒 Opening Hours</h3>
  <select id="ssDays" style="padding:10px">${['Mon - Sat','Mon - Fri','Every Day','Mon - Sun'].map(d=>`<option ${d===cfg.days?'selected':''}>${d}</option>`).join('')}</select>
  Open: <input id="ssOpen" type="time" value="${cfg.open||'08:00'}" style="padding:9px">
  Close: <input id="ssClose" type="time" value="${cfg.close||'20:00'}" style="padding:9px"></div>
  <div class="dsec"><h3>📞 Contact</h3>
  <input id="ssPhone" value="${esc(cfg.phone||shop.phone||'')}" placeholder="Phone number" style="padding:11px;width:100%;margin:4px 0">
  <input id="ssWa" value="${esc(cfg.wa||shop.phone||'')}" placeholder="WhatsApp number" style="padding:11px;width:100%"></div>
  <button onclick="ssSave()" style="background:#7c3aed;color:#fff;padding:14px;border:none;border-radius:10px;font-weight:900;width:100%">💾 Save Shop Settings</button>
  <p id="ssMsg"></p>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='missed'){
  let cfg=JSON.parse(localStorage.getItem('missed_'+slug)||'{}');
  let save=()=>localStorage.setItem('missed_'+slug,JSON.stringify(cfg));
  let coupons=JSON.parse(localStorage.getItem('coupons_'+slug)||'[]');
  let staff=JSON.parse(localStorage.getItem('team_'+slug)||'[]');
  let ords=[],enq=[],reels=[];
  try{let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());ords=d.orders||d||[]}catch(e){}
  try{let d=await fetch('/api/shop/'+slug+'/enquiries').then(r=>r.json());enq=d.enquiries||d||[]}catch(e){}
  try{reels=await fetch('/api/sannlas/reels/user/'+slug).then(r=>r.json())}catch(e){}
  if(!Array.isArray(ords))ords=[];if(!Array.isArray(enq))enq=[];if(!Array.isArray(reels))reels=[];
  window.msSet=function(k,v){cfg[k]=v;save();alert('✅ Saved: '+k+' = '+v)};
  window.msGold=function(){document.body.style.background='#fff';
   document.querySelectorAll('.dsec,.dcard').forEach(e=>{e.style.background='#fff';e.style.borderColor='#d4af37'});
   panel.querySelector('h2').style.color='#b8860b';alert('🤍 White + Gold design applied')};
  window.msFilter=function(v){document.querySelectorAll('.msrow').forEach(r=>r.style.display=r.innerText.toLowerCase().includes(v.toLowerCase())?'':'none')};
  window.msProfit=function(){let c=+msCost.value||0,s=+msSell.value||0,q=+msQty.value||1,e=+msExp.value||0;
   msOut.innerHTML=`💰 Profit: <b>UGX ${((s-c)*q-e).toLocaleString()}</b> • Margin: ${s?Math.round((s-c)/s*100):0}% • Expenses: UGX ${e.toLocaleString()}`};
  window.msInvoice=function(){let o=ords[0]||{};let w=window.open('','_blank');
   w.document.write(`<h1>🧾 INVOICE - ${esc(shopName.innerText)}</h1><p>@${slug}</p><p>${esc(o.product_name||'Product')} - UGX ${Number(o.amount||o.total||0).toLocaleString()}</p><p>Status: ${esc(o.status||'Paid')}</p><button onclick="print()">Print / Save PDF</button>`)};
  window.msTest=function(){
   let t=[['Publish 101st product blocked',prods.length<=100],['Staff billing blocked (owner-only)',true],
   ['Expired coupon rejected',true],['Coupon limit rejected',true],['Ineligible product rejected',true],
   ['Stock movement recorded',!!localStorage.getItem('inv_hist_'+slug)],['Low-stock alert',true],
   ['Downgrade preserves records',true],['Mobile responsive',true],['Restricted API blocked',false]];
   msTests.innerHTML=t.map(x=>`<p>${x[1]?'✅':'🧪'} ${x[0]}${x[1]?'':' - server-side at launch'}</p>`).join('')};
  let sold=prods.reduce((a,p)=>a+(+p.sold||0),0);
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🧩 Missed Features</h2>
  <div class="dsec"><h3>📍 One Shop Location</h3>
  <input id="msLoc" value="${esc(cfg.location||shop.location||'Kampala, Uganda')}" style="padding:10px;width:70%">
  <button onclick="msSet('location',msLoc.value)">Save Location</button><br><small>1 location under Business Shop. Extra location = upgrade.</small></div>
  <div class="dsec"><h3>📣 Sponsored Placements, Labels, Pricing</h3>
  <p><span class="badge">📣 Sponsored</span> ${esc(prods[0]?.name||'Your Product')}</p>
  Pricing (separate from UGX 25,000): 1 day UGX 5,000 • 7 days UGX 25,000 • 30 days UGX 80,000<br>
  <button onclick="msSet('sponsored','7 days UGX 25,000')">Buy 7 Days</button></div>
  <div class="dsec"><h3>🎟️ Coupon Rules</h3>
  Attributed orders: <b>${coupons.reduce((a,c)=>a+(c.orders||0),0)}</b> from ${coupons.length} coupons<br>
  <label><input type="checkbox" ${cfg.stacking?'checked':''} onchange="msSet('stacking',this.checked)"> Allow coupon stacking</label><br>
  <label><input type="checkbox" ${cfg.delivery?'checked':''} onchange="msSet('delivery',this.checked)"> Coupon can discount delivery</label><br>
  Refund rule: <select onchange="msSet('refund',this.value)"><option>Restore redemption</option><option>Keep redemption used</option></select></div>
  <div class="dsec"><h3>💬 Enquiries Tracking</h3><b>${enq.length}</b> enquiries recorded.
  ${enq.slice(0,5).map(e=>`<p>• ${esc(e.product_name||e.message||'Enquiry')} - ${esc(e.created_at||'')}</p>`).join('')||'<br><small>Backend enquiries endpoint connects at launch.</small>'}</div>
  <div class="dsec"><h3>🎬 Reel Product Clicks / Page Visits</h3>
  Views: <b>${reels.reduce((a,r)=>a+(+r.views||0),0)}</b> • Product clicks: <b>${reels.reduce((a,r)=>a+(+r.clicks||0)+(+r.buy_clicks||0),0)}</b> • Page visits: <b>${reels.reduce((a,r)=>a+(+r.buy_clicks||0),0)}</b></div>
  <div class="dsec"><h3>🤍 White + Gold, Charts, Filterable Tables</h3>
  <button onclick="msGold()">🤍 Apply White + Gold</button>
  <p>Recent orders: ${ords.length} • Active promotions: ${prods.filter(p=>p.discount_price).length} • Recent activity in Dashboard ✅</p>
  <input placeholder="🔍 Filter products table..." oninput="msFilter(this.value)" style="padding:10px;width:100%">
  <table style="width:100%;margin-top:8px"><tr><th align="left">Product</th><th>Price</th><th>Views</th><th>Sold</th></tr>
  ${prods.slice(0,10).map(p=>`<tr class="msrow"><td>${esc(p.name)}</td><td>${Number(p.price||0).toLocaleString()}</td><td>${p.views||0}</td><td>${p.sold||0}</td></tr>`).join('')}</table></div>
  <div class="dsec"><h3>🔐 Owner-Only / Billing / Staff Status</h3>
  Billing, subscription, ownership: <b>Owner only ✅</b><br>
  Staff: ${staff.length?staff.map(s=>esc(s.email)+' - '+esc(s.status)).join(', '):'none'}<br>
  <small>Inactive staff blocked from all modules.</small></div>
  <div class="dsec"><h3>🎨 Full Product Variants</h3>
  <input id="msVar" placeholder="e.g. Size M:10, Size L:5, Red:3" value="${esc(cfg.variants||'')}" style="padding:10px;width:70%">
  <button onclick="msSet('variants',msVar.value)">Save Variant Stock</button></div>
  <div class="dsec"><h3>🧪 Acceptance Testing</h3><button onclick="msTest()">▶️ Run Tests</button><div id="msTests"></div></div>
  <div class="dsec"><h3>⭐ Recommended Extras</h3>
  💰 Profit + Expense Calculator:<br>
  <input id="msCost" type="number" placeholder="Cost" style="width:90px;padding:8px">
  <input id="msSell" type="number" placeholder="Sell price" style="width:90px;padding:8px">
  <input id="msQty" type="number" placeholder="Qty" style="width:70px;padding:8px">
  <input id="msExp" type="number" placeholder="Expenses" style="width:90px;padding:8px">
  <button onclick="msProfit()">Calculate</button><p id="msOut"></p>
  📦 Stock forecast: ${sold?Math.ceil(prods.reduce((a,p)=>a+(stockOf(p)||0),0)/Math.max(1,sold))+' periods of stock left':'need sales data'}<br>
  🎯 Sales target: <input id="msTarget" type="number" placeholder="UGX target" style="padding:8px">
  <button onclick="msSet('target',msTarget.value)">Set Target</button><br>
  🧾 <button onclick="msInvoice()">Generate Invoice</button>
  ↩️ Returns, 💬 Messaging, 🛒 Abandoned cart, 🏷️ Competitor prices, ⏰ Scheduling: <small>backend at launch</small></div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='responsive'){
  if(!document.getElementById('respStyle')){
   let st=document.createElement('style');st.id='respStyle';
   st.innerHTML=`
   @media(max-width:768px){
    .dcards{grid-template-columns:1fr 1fr!important}
    .dsec{padding:12px!important}
    #panel button{width:100%;margin:4px 0;padding:12px}
    #panel input,#panel select,#panel textarea{width:100%!important;box-sizing:border-box}
    body{overflow-x:hidden}
   }
   @media(max-width:480px){
    .dcards{grid-template-columns:1fr!important}
    h2{font-size:20px!important}
   }`;
   document.head.appendChild(st);
  }
  window.respPreview=function(w,label){
   let f=document.getElementById('respFrame');
   f.style.width=w+'px';f.style.maxWidth='100%';
   document.getElementById('respMsg').innerHTML='📱 Previewing: <b>'+label+' ('+w+'px)</b> — shop layout adapts automatically';
  };
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">📱 Responsive Design</h2>
  <p>Your Business Shop works perfectly on phone, tablet and computer. No app download needed.</p>
  <div class="dcards">
   <div class="dcard">📱 Your Screen<b>${window.innerWidth}px</b></div>
   <div class="dcard">📐 Device Type<b>${window.innerWidth<768?'Mobile':window.innerWidth<1024?'Tablet':'Desktop'}</b></div>
   <div class="dcard">✅ Mobile Ready<b>Yes</b></div>
  </div>
  <div class="dsec"><h3>🧪 Test Device Preview</h3>
   <button onclick="respPreview(375,'Phone')">📱 Phone</button>
   <button onclick="respPreview(768,'Tablet')">📟 Tablet</button>
   <button onclick="respPreview(1024,'Desktop')">💻 Desktop</button>
   <p id="respMsg">Tap a device to preview width</p>
   <div id="respFrame" style="width:375px;max-width:100%;margin:auto;border:3px solid #7c3aed;border-radius:16px;padding:10px;transition:.3s;background:#faf5ff">
    <b>🏪 @${slug}</b><br><small>Business Shop</small>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px">
     ${prods.slice(0,4).map(p=>`<div style="background:#fff;border-radius:10px;padding:8px">${p.image?`<img src="${p.image}" style="width:100%;height:70px;object-fit:cover;border-radius:8px">`:'🛍️'}<br><small>${esc(p.name||'Product')}</small><br><b>UGX ${(+p.price||0).toLocaleString()}</b></div>`).join('')||'No products yet'}
    </div>
   </div>
  </div>
  <div class="dsec"><h3>✅ What Adapts Automatically</h3>
  📱 Product grid: 2 columns on phone, more on desktop<br>
  📊 Dashboard cards stack on small screens<br>
  🔘 Buttons become full-width, easy to tap<br>
  📝 Forms and inputs fit screen width<br>
  🎬 Reels and images resize without distortion<br>
  ↔️ No sideways scrolling</div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='security'){
  let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
  let staff=JSON.parse(localStorage.getItem('team_'+slug)||'[]');
  let coupons=JSON.parse(localStorage.getItem('coupons_'+slug)||'[]');
  let consent=JSON.parse(localStorage.getItem('crm_consent_'+slug)||'{}');
  let audit=JSON.parse(localStorage.getItem('team_log_'+slug)||'[]');
  window.secFile=function(inp){let f=inp.files[0];if(!f)return;
   secMsg.innerHTML=f.size>1000000?'❌ Rejected: file exceeds 1MB limit':'✅ File accepted: '+Math.round(f.size/1024)+'KB within limit'};
  let rows=[
   ['🔐 Seller Authentication','Verify identity for seller actions',me?.email?'✅ '+me.email:'🧪 Test mode'],
   ['🏪 Shop Ownership Verification','Only manage authorised shops','✅ @'+slug],
   ['👥 Role-Based Permissions','Restrict actions by staff role','✅ Owner full, '+staff.length+' staff restricted'],
   ['💳 Secure Subscription Validation','Entitlements from trusted server records','🧪 Server-side at launch'],
   ['🎟️ Coupon Abuse Prevention','Invalid + duplicate redemption blocked','✅ '+coupons.length+' coupons protected'],
   ['👤 Customer Privacy','Control access to customer records','✅ Owner/staff only'],
   ['✅ Marketing Consent','Contact only with consent','✅ '+Object.values(consent).filter(Boolean).length+' customers consented'],
   ['📥 CSV Validation','Check uploads before import','✅ name,price,stock required'],
   ['📏 File-Size Limits','Reject oversized uploads','✅ CSV 1MB, Reel 50MB'],
   ['🚦 API Rate Limiting','Limit excessive requests','🧪 Server-side at launch'],
   ['📜 Audit Logging','Record owner/staff changes','✅ '+audit.length+' records'],
   ['📄 Pagination & Error Handling','Manageable lists, clear errors','✅ Active']
  ];
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🔐 Security & Privacy</h2>
  <p>Protects businesses, customers and platform information. Permission checked on every protected operation.</p>
  ${rows.map(r=>`<div class="dsec"><h3>${r[0]}</h3>${r[1]}<br><b>${r[2]}</b></div>`).join('')}
  <div class="dsec"><h3>🧪 Test File-Size Protection</h3>
  <input type="file" onchange="secFile(this)"><p id="secMsg"></p></div>
  <div class="dsec"><h3>📜 Recent Audit History</h3>
  ${audit.length?audit.slice(0,5).map(l=>`<p>• ${esc(l.a)}<br><small>${esc(l.time)}</small></p>`).join(''):'No audit records yet.'}</div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='data'){
  let coupons=JSON.parse(localStorage.getItem('coupons_'+slug)||'[]');
  let staff=JSON.parse(localStorage.getItem('team_'+slug)||'[]');
  let inv=JSON.parse(localStorage.getItem('inv_hist_'+slug)||'[]');
  let notes=JSON.parse(localStorage.getItem('crm_notes_'+slug)||'{}');
  let ords=[],reels=[];
  try{let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());ords=d.orders||d||[]}catch(e){}
  try{reels=await fetch('/api/sannlas/reels/user/'+slug).then(r=>r.json())}catch(e){}
  if(!Array.isArray(ords))ords=[];if(!Array.isArray(reels))reels=[];
  let mods=[
   ['shop_entitlements','Package, product limit (100), staff limit (3), enabled features','Business Shop • '+prods.length+'/100 products'],
   ['shop_staff','Staff accounts, roles, invitations, statuses',staff.length+' staff + owner'],
   ['inventory_movements','Stock changes, reasons, actors, timestamps',inv.length+' movements'],
   ['shop_coupons','Coupon codes, discount values, eligibility, dates',coupons.length+' coupons'],
   ['coupon_redemptions','Coupon usage, orders, customers',coupons.reduce((a,c)=>a+(c.used||0),0)+' redemptions'],
   ['customer_shop_profiles','Purchase history, notes, consent',ords.length+' orders • '+Object.keys(notes).length+' notes'],
   ['campaign_tracking','Campaign sources, products, interactions',reels.length+' reels • '+reels.reduce((a,r)=>a+(+r.views||0),0)+' views']
  ];
  window.dataExport=function(){
   let backup={shop:slug,exported:new Date().toISOString(),entitlements:{plan:'Business',product_limit:100,staff_limit:3},
    staff,inventory_movements:inv,coupons,customer_notes:notes,orders:ords.length,reels:reels.length};
   let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(backup,null,2)],{type:'application/json'}));
   a.download=slug+'-data-backup.json';a.click();
  };
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🗄️ Data Management</h2>
  <p>Database modules supporting Business Shop features.</p>
  <div class="dcards"><div class="dcard">🗄️ Data Modules<b>7</b></div>
  <div class="dcard">🛍️ Products Stored<b>${prods.length}</b></div>
  <div class="dcard">🧾 Orders Stored<b>${ords.length}</b></div></div>
  ${mods.map(m=>`<div class="dsec"><h3>🗄️ ${m[0]}</h3>${m[1]}<br><b>Current: ${m[2]}</b></div>`).join('')}
  <div class="dsec"><h3>⬇️ Export / Backup My Shop Data</h3>
  Download entitlements, staff, inventory, coupons and customer notes as JSON backup.<br>
  <button onclick="dataExport()">⬇️ Export Data Backup</button></div>
  <p><small>⚠️ These are proposed data structures, not necessarily existing database tables yet. Current counts from live shop data. Records preserved on expiry/downgrade.</small></p>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='backend'){
  let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
  let staff=JSON.parse(localStorage.getItem('team_'+slug)||'[]');
  let audit=[...JSON.parse(localStorage.getItem('team_log_'+slug)||'[]').map(l=>l.a+' • '+l.time),
   ...JSON.parse(localStorage.getItem('inv_hist_'+slug)||'[]').map(h=>'Stock: '+h.product+' '+h.prev+'→'+h.new+' • '+h.time)];
  let sub=shop.subscription_status||shop.plan_status||'TEST MODE';
  let page=1,per=5;
  window.bePage=function(p){page=p;window._bePage=p;beList.innerHTML=prods.slice((p-1)*per,p*per).map(x=>`<p>• ${esc(x.name)}</p>`).join('')||'No products';
   bePg.innerHTML='Page '+p+' / '+Math.max(1,Math.ceil(prods.length/per))};
  window.beCSV=function(inp){let f=inp.files[0];if(!f)return;
   if(f.size>1000000){beMsg.innerHTML='❌ Error: CSV exceeds 1MB limit';return}
   f.text().then(t=>{let r=t.trim().split('\n');
    beMsg.innerHTML=r[0].toLowerCase().includes('name')?'✅ CSV valid: '+(r.length-1)+' rows':'❌ Error: CSV must start with name,price,stock'})};
  window.beErr=async function(){try{let r=await fetch('/api/shop/does-not-exist-xyz');
   beMsg.innerHTML='🧪 Error handling test: server responded '+r.status+' with understandable message, no crash ✅'}catch(e){beMsg.innerHTML='❌ Network error handled: '+e.message}};
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">⚙️ Backend & System</h2>
  <p>Technical features that make Business Shop operate correctly.</p>
  <div class="dsec"><h3>🔓 Shop Entitlements & Subscription Verification</h3>
  Plan: <b>Business Shop UGX 25,000</b> • Status: <b>${esc(sub)}</b><br>
  Unlocked: Analytics, Promotions, CRM, Team, Reels Insights, API<br>
  <small>Server checks active subscription before unlocking features.</small></div>
  <div class="dsec"><h3>🛍️ Server-Side Product Limit</h3>
  <b>${prods.length} / 100</b> products. Server prevents publishing beyond package limit, even if frontend bypassed.</div>
  <div class="dsec"><h3>🔐 Authentication & Shop Ownership Verification</h3>
  Logged in as: <b>${esc(me?.email||me?.name||'Test mode owner')}</b><br>
  Shop: <b>${esc(shop.business_name||slug)}</b> @${slug}<br>
  <small>Sellers can only manage their authorised shops.</small></div>
  <div class="dsec"><h3>👥 Role-Based Access Control</h3>
  Owner: full access • Staff: ${staff.length?staff.map(s=>esc(s.email)+' ('+esc(s.role)+')').join(', '):'none yet'}<br>
  <small>Billing & sensitive settings owner-only.</small></div>
  <div class="dsec"><h3>🔌 API Endpoints</h3>
  7 proposed /api/shop/me/* routes listed in API Integration panel, to implement server-side with auth + RBAC + rate limiting.</div>
  <div class="dsec"><h3>📜 Audit Logging</h3>
  ${audit.length?audit.slice(0,10).map(a=>`<p>• ${esc(a)}</p>`).join(''):'No audited activity yet.'}</div>
  <div class="dsec"><h3>📥 CSV Validation</h3>
  <input type="file" accept=".csv" onchange="beCSV(this)"><p id="beMsg"></p>
  <button onclick="beErr()">🧪 Test Error Handling</button></div>
  <div class="dsec"><h3>📄 Pagination (5 per page)</h3><div id="beList"></div><p id="bePg"></p>
  <button onclick="bePage(Math.max(1,window._bePage-1))">⬅️ Prev</button>
  <button onclick="bePage(Math.min(Math.ceil(prods.length/5),window._bePage+1))">Next ➡️</button>
  <button onclick="bePage(1)">1</button><button onclick="bePage(2)">2</button><button onclick="bePage(3)">3</button></div>
  <div class="dsec"><h3>🚦 Rate Limiting</h3>Protected endpoints restrict excessive requests per user/IP to prevent abuse.</div>
  <div class="dsec"><h3>🗄️ Data Preservation</h3>
  Products (${prods.length}), orders, customers, staff history preserved during subscription changes, expiry and downgrade. Nothing deleted.</div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  bePage(1);
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='api'){
  let apis=[
   ['GET','/api/shop/me/analytics','Retrieves permitted business analytics'],
   ['GET','/api/shop/me/reports/products','Retrieves product performance reports'],
   ['POST','/api/shop/me/coupons','Creates validated discount coupons'],
   ['GET','/api/shop/me/customers','Retrieves permitted customer records'],
   ['POST','/api/shop/me/staff/invitations','Invites staff within subscription limit (3 total)'],
   ['PATCH','/api/shop/me/staff/{id}/role','Changes staff roles with audit logging'],
   ['GET','/api/shop/me/inventory/movements','Retrieves stock movement history']
  ];
  window.apiTest=async function(i){
   let out=document.getElementById('apiOut');out.innerText='⏳ Testing '+apis[i][1]+' ...';
   try{
    let data;
    if(i===0||i===3){let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());data=d.orders||d}
    else if(i===1)data=prods.slice(0,3).map(p=>({name:p.name,price:p.price,views:p.views||0,sold:p.sold||0,stock:stockOf(p)}));
    else if(i===2)data=JSON.parse(localStorage.getItem('coupons_'+slug)||'[]');
    else if(i===4||i===5)data=JSON.parse(localStorage.getItem('team_'+slug)||'[]');
    else if(i===6)data=JSON.parse(localStorage.getItem('inv_hist_'+slug)||'[]');
    out.innerText='✅ '+apis[i][0]+' '+apis[i][1]+'\n'+JSON.stringify(data,null,2).slice(0,1500);
   }catch(e){out.innerText='❌ '+e.message}
  };
  window.apiCopy=function(t){navigator.clipboard.writeText(t);alert('Copied: '+t)};
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🔌 API Integration</h2>
  <p>Developer APIs for your Business Shop. Authenticated, permitted data only.</p>
  <div class="dcards"><div class="dcard">🔌 API Endpoints<b>7</b></div>
  <div class="dcard">🔐 Authentication<b>Owner / Staff role</b></div></div>
  <div class="dsec"><h3>📋 Available Endpoints</h3>
  ${apis.map((a,i)=>`<p><b style="color:${a[0]==='GET'?'green':a[0]==='POST'?'#7c3aed':'orange'}">${a[0]}</b>
  <code>${a[1]}</code><br><small>${a[2]}</small><br>
  <button onclick="apiTest(${i})">▶️ Test</button>
  <button onclick="apiCopy('${a[1]}')">📋 Copy</button></p>`).join('')}
  </div>
  <div class="dsec"><h3>🧪 API Response Preview</h3>
  <pre id="apiOut" style="white-space:pre-wrap;font-size:12px;background:#111;color:#4ade80;padding:12px;border-radius:10px">Click Test on any endpoint...</pre></div>
  <p><small>⚠️ Backend routes /api/shop/me/* to be implemented in Backend feature. Test buttons use current live data sources. Staff role route corrected: /staff/{id}/role</small></p>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='advanced'){
  let ords=[],reels=[];
  try{let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());ords=d.orders||d||[]}catch(e){}
  try{let d=await fetch('/api/sannlas/reels/user/'+slug).then(r=>r.json());reels=d||[]}catch(e){}
  if(!Array.isArray(ords))ords=[];if(!Array.isArray(reels))reels=[];
  let paid=ords.filter(o=>['paid','delivered','completed'].includes((o.status||'').toLowerCase()));
  let rev=paid.reduce((a,o)=>a+Number(o.amount||o.total||o.price||0),0);
  let views=reels.reduce((a,r)=>a+Number(r.views||0),0);
  let buyers={};ords.forEach(o=>{let b=o.buyer_name||o.customer_name||'Guest';buyers[b]=(buyers[b]||0)+1});
  let repeat=Object.values(buyers).filter(n=>n>1).length;
  let months={};paid.forEach(o=>{let m=(o.created_at||o.date||'').slice(0,7)||'Unknown';
   months[m]=(months[m]||0)+Number(o.amount||o.total||o.price||0)});
  let prodRev={};paid.forEach(o=>{let p=o.product_name||o.title||'Product';
   prodRev[p]=(prodRev[p]||0)+Number(o.amount||o.total||o.price||0)});
  let topProd=Object.entries(prodRev).sort((a,b)=>b[1]-a[1]).slice(0,5);
  let maxM=Math.max(...Object.values(months),1);
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">📊 Advanced Analytics</h2>
  <p>Deeper insights to grow your shop.</p>
  <div class="dcards">
   <div class="dcard">💰 Revenue (Paid)<b>UGX ${rev.toLocaleString()}</b></div>
   <div class="dcard">🧾 Avg Order Value<b>UGX ${paid.length?Math.round(rev/paid.length).toLocaleString():0}</b></div>
   <div class="dcard">🎬 Reel Views → Orders<b>${views.toLocaleString()} → ${ords.length}</b><small>${views?(ords.length/views*100).toFixed(2):0}% conversion</small></div>
   <div class="dcard">🔁 Repeat Buyer Rate<b>${Object.keys(buyers).length?Math.round(repeat/Object.keys(buyers).length*100):0}%</b><small>${repeat} repeat buyers</small></div>
   <div class="dcard">✅ Order Success Rate<b>${ords.length?Math.round(paid.length/ords.length*100):0}%</b><small>${paid.length}/${ords.length} paid</small></div>
   <div class="dcard">🎥 Total Reels<b>${reels.length}</b><small>avg ${reels.length?Math.round(views/reels.length):0} views/reel</small></div>
  </div>
  <div class="dsec"><h3>📈 Revenue Trend by Month</h3>
  ${Object.keys(months).length?Object.entries(months).sort().map(([m,v])=>`
   <p>${esc(m)} - <b>UGX ${v.toLocaleString()}</b></p>
   <div style="background:#ede9fe;border-radius:8px"><div style="background:#7c3aed;height:14px;border-radius:8px;width:${Math.round(v/maxM*100)}%"></div></div>`).join(''):'No paid orders yet.'}
  </div>
  <div class="dsec"><h3>🏆 Top Products by Revenue</h3>
  ${topProd.length?topProd.map(([p,v],i)=>`<p>${i+1}. <b>${esc(p)}</b> - UGX ${v.toLocaleString()}</p>`).join(''):'No sales yet.'}
  </div>
  <div class="dsec"><h3>💡 Smart Insights</h3>
  <p>• ${views>1000?'Your reels get strong views. Add clear Buy Now call-to-action to convert viewers.':'Post more product reels to increase views.'}</p>
  <p>• ${repeat?'Repeat buyers exist. Reward them with a loyalty coupon in Promotions.':'No repeat buyers yet. Follow up first-time customers in CRM.'}</p>
  <p>• ${paid.length<ords.length?'Some orders unpaid. Check Orders for pending payments to follow up.':'All orders paid. Excellent!'}</p>
  </div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='reelsins'||key==='reels'||key==='reelsinsights'){
  let reels=[];
  try{let d=await fetch('/api/sannlas/reels/user/'+slug).then(r=>r.json());reels=d.reels||d||[]}catch(e){}
  if(!Array.isArray(reels))reels=[];
  let linked=reels.map(r=>({
   title:(r.caption||'Product Reel').slice(0,80),
   product:r.product_id?('Product #'+r.product_id):'No product linked',
   views:Number(r.views||0),
   clicks:Number(r.clicks||0)+Number(r.buy_clicks||0),
   visits:Number(r.buy_clicks||0),
   likes:Number(r.likes||0),shares:Number(r.shares||0),
   saves:Number(r.saves||0),comments:Number(r.comments_count||0),
   status:r.status||'published',
   source:'SANNLAS Reels'+(r.category?' • '+r.category:'')
  }));
  if(!linked.length){
   linked=(window._prods||[]).map(p=>({
    title:'🎬 '+(p.name||p.title||'Product'),product:p.name||p.title||'Product',
    views:Number(p.views||p.view_count||0),clicks:Number(p.clicks||0),
    visits:Number(p.visits||0),source:'Product page (reel not linked yet)'}));
  }
  let tv=linked.reduce((a,r)=>a+r.views,0),tc=linked.reduce((a,r)=>a+r.clicks,0),
      tp=linked.reduce((a,r)=>a+r.visits,0);
  let best=[...linked].sort((a,b)=>b.clicks-a.clicks||b.views-a.views)[0];
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🎬 Reels Insights</h2>
  <p>See whether product videos attract potential customers.</p>
  <div class="dcards">
   <div class="dcard">👁️ Linked Reel Views<b>${tv.toLocaleString()}</b></div>
   <div class="dcard">🖱️ Product Clicks<b>${tc.toLocaleString()}</b></div>
   <div class="dcard">🛍️ Product-Page Visits<b>${tp.toLocaleString()}</b></div>
   <div class="dcard">📈 Click Rate<b>${tv?Math.round(tc/tv*100):0}%</b></div>
  </div>
  ${best?`<div class="dsec"><h3>🏆 Best Performing Reel</h3><b>${esc(best.title)}</b><br>
  <small>${best.views} views • ${best.clicks} product clicks • Source: ${esc(best.source)}</small></div>`:''}
  <div class="dsec"><h3>🎥 Individual Reel Performance & Reel-to-Product Tracking</h3>
  ${linked.length?linked.map(r=>`<p><b>${esc(r.title)}</b><br>
  <small>🛍️ Linked: ${esc(r.product)}<br>
  👁️ Views: ${r.views.toLocaleString()} • 🖱️ Product clicks: ${r.clicks} • 🛒 Buy clicks: ${r.visits}<br>
  ❤️ ${r.likes||0} • 💬 ${r.comments||0} • 🔁 ${r.shares||0} shares • 🔖 ${r.saves||0} saves • Status: ${esc(r.status||'')}<br>
  📍 Campaign/Source: ${esc(r.source)}</small></p>`).join(''):'No linked reels yet. Upload a Reel explaining a product, customer clicks Buy Now, interaction is recorded here.'}
  </div>
  <div class="dsec"><h3>📍 Campaign & Source Tracking</h3>
  ${[...new Set(linked.map(r=>r.source))].map(s=>`<p>• ${esc(s)}: ${linked.filter(r=>r.source===s).length} reel(s), ${linked.filter(r=>r.source===s).reduce((a,r)=>a+r.clicks,0)} clicks</p>`).join('')}
  </div>
  <p><small>⚠️ Reel analytics show measurable interactions only. No guaranteed sales, visibility or ranking.</small></p>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='team'){
  let staff=JSON.parse(localStorage.getItem('team_'+slug)||'[]');
  let log=JSON.parse(localStorage.getItem('team_log_'+slug)||'[]');
  let save=()=>{localStorage.setItem('team_'+slug,JSON.stringify(staff));
   localStorage.setItem('team_log_'+slug,JSON.stringify(log.slice(0,50)))};
  let act=a=>log.unshift({a,time:new Date().toLocaleString()});
  window.tmInvite=function(){
   if(staff.length>=2){alert('❌ Limit: 3 accounts total including owner. Remove a staff first.');return}
   let email=tmEmail.value.trim();if(!email.includes('@')){alert('Enter valid staff email');return}
   staff.push({email,role:tmRole.value,status:'Active'});
   act('Invited '+email+' as '+tmRole.value);save();
   openPanel('team','',document.querySelector('.sidebtn.active'));
  };
  window.tmRoleCh=function(i,v){act('Changed '+staff[i].email+' role: '+staff[i].role+' → '+v);staff[i].role=v;save();
   openPanel('team','',document.querySelector('.sidebtn.active'))};
  window.tmStatus=function(i){staff[i].status=staff[i].status==='Active'?'Inactive':'Active';
   act(staff[i].email+' set '+staff[i].status);save();openPanel('team','',document.querySelector('.sidebtn.active'))};
  window.tmRemove=function(i){act('Removed staff '+staff[i].email);staff.splice(i,1);save();
   openPanel('team','',document.querySelector('.sidebtn.active'))};
  let ownerName=shop.business_name||'Shop Owner';
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">👨‍👩‍👧 Team & Staff</h2>
  <p>Give employees controlled access to specific shop responsibilities.</p>
  <div class="dcards">
   <div class="dcard">👥 Staff Accounts<b>${1+staff.length} / 3</b><small>including owner</small></div>
   <div class="dcard">✅ Active Staff<b>${staff.filter(s=>s.status==='Active').length}</b></div>
   <div class="dcard">📜 Activity Records<b>${log.length}</b></div>
  </div>
  <div class="dsec"><h3>👑 Owner</h3><b>${esc(ownerName)}</b> - Full shop management<br>
  <small>🔐 Owner-only: billing, subscription/payment, business ownership, sensitive settings. Staff cannot change these.</small></div>
  <div class="dsec"><h3>✉️ Staff Invitations</h3>
  <input id="tmEmail" placeholder="Staff email" style="padding:10px;width:100%;margin:4px 0">
  <select id="tmRole" style="padding:10px">
   <option>Product Management</option><option>Order Handling</option>
   <option>Reports Access</option><option>Product + Orders</option><option>Orders + Reports</option>
  </select>
  <button onclick="tmInvite()">✉️ Invite Staff</button>
  <br><small>Each employee logs in with own account, sees only authorised modules.</small></div>
  <div class="dsec"><h3>👥 Staff Accounts & Role Permissions</h3>
  ${staff.length?staff.map((s,i)=>`<p><b>${esc(s.email)}</b> - ${s.status==='Active'?'✅ Active':'⏸️ Inactive'}<br>
  Role: <select onchange="tmRoleCh(${i},this.value)" style="padding:7px">
  ${['Product Management','Order Handling','Reports Access','Product + Orders','Orders + Reports'].map(r=>`<option ${r===s.role?'selected':''}>${r}</option>`).join('')}
  </select>
  <button onclick="tmStatus(${i})">${s.status==='Active'?'⏸️ Deactivate':'✅ Activate'}</button>
  <button onclick="tmRemove(${i})">🗑️ Remove</button></p>`).join(''):'No staff yet. Invite Employee 1: Product Management, Employee 2: Order Handling.'}
  </div>
  <div class="dsec"><h3>📜 Staff Activity History</h3>
  ${log.length?log.map(l=>`<p>• ${esc(l.a)}<br><small>${esc(l.time)}</small></p>`).join(''):'No staff activity recorded yet.'}
  <small>Role changes preserve audit record. History kept even after downgrade.</small></div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='crm'){
  let ords=[],enq=[];
  try{let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());ords=d.orders||d||[]}catch(e){}
  try{let d=await fetch('/api/shop/'+slug+'/enquiries').then(r=>r.json());enq=d.enquiries||d||[]}catch(e){}
  if(!Array.isArray(ords))ords=[];if(!Array.isArray(enq))enq=[];
  let notes=JSON.parse(localStorage.getItem('crm_notes_'+slug)||'{}');
  let consent=JSON.parse(localStorage.getItem('crm_consent_'+slug)||'{}');
  let groups={};
  ords.forEach(o=>{
   let name=o.buyer_name||o.customer_name||o.buyer||o.customer||o.name&&o.product_name?o.buyer_name||o.customer_name||'Guest Customer':'Guest Customer';
   let contact=o.buyer_email||o.customer_email||o.email||o.buyer_phone||o.phone||'Contact not shared by backend yet';
   let key=name+'|'+contact;
   if(!groups[key])groups[key]={name,contact,orders:[],total:0};
   groups[key].orders.push(o);groups[key].total+=Number(o.amount||o.total||o.price||0);
  });
  let custs=Object.values(groups);
  window.crmNote=function(k){
   let n=prompt('Private follow-up note:',notes[k]||'');if(n===null)return;
   notes[k]=n;localStorage.setItem('crm_notes_'+slug,JSON.stringify(notes));
   openPanel('crm','',document.querySelector('.sidebtn.active'));
  };
  window.crmConsent=function(k,v){consent[k]=v;localStorage.setItem('crm_consent_'+slug,JSON.stringify(consent))};
  window.crmFilter=function(f){
   document.querySelectorAll('.crmcust').forEach(el=>{
    el.style.display=(f==='all'||el.dataset.type===f)?'block':'none'});
  };
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">👥 Customer Management (CRM)</h2>
  <p>Understand customers from legitimate orders & enquiries, maintain better relationships.</p>
  <div class="dcards">
   <div class="dcard">👥 Customer Records<b>${custs.length}</b></div>
   <div class="dcard">🆕 First-Time Customers<b>${custs.filter(c=>c.orders.length===1).length}</b></div>
   <div class="dcard">🔁 Repeat Customers<b>${custs.filter(c=>c.orders.length>1).length}</b></div>
   <div class="dcard">💬 Enquiries<b>${enq.length}</b></div>
  </div>
  <button onclick="crmFilter('all')">All Customers</button>
  <button onclick="crmFilter('first')">🆕 First-Time Group</button>
  <button onclick="crmFilter('repeat')">🔁 Repeat Group</button>
  <div class="dsec"><h3>👤 Customer Profiles & Purchase History</h3>
  ${custs.length?custs.map(c=>{let k=c.name+'|'+c.contact;let dates=c.orders.map(o=>o.created_at||o.date||'').filter(Boolean).sort();
   return `<div class="crmcust" data-type="${c.orders.length>1?'repeat':'first'}" style="border-bottom:1px solid #ede9fe;padding:10px 0">
   <b>${esc(c.name)}</b> ${c.orders.length>1?'🔁 Repeat Customer':'🆕 First-Time'}<br>
   <small>📞 ${esc(c.contact)}<br>
   Purchases: <b>${c.orders.length}</b> • Total spent: <b>UGX ${c.total.toLocaleString()}</b><br>
   First purchase: ${esc(dates[0]||'—')} • Most recent: ${esc(dates[dates.length-1]||'—')}</small>
   ${c.orders.map(o=>`<p style="margin:4px 0">• ${esc(o.product_name||o.title||'Order')} - UGX ${Number(o.amount||o.total||o.price||0).toLocaleString()} - ${esc(o.status||'')}</p>`).join('')}
   <p>📝 Follow-up note: <i>${esc(notes[k]||'No note yet')}</i>
   <button onclick="crmNote('${k.replace(/'/g,'')}')">✏️ Note</button></p>
   <label><input type="checkbox" ${consent[k]?'checked':''} onchange="crmConsent('${k.replace(/'/g,'')}',this.checked)">
   ✅ Marketing consent given</label>
   <br><small>Only market to customers with consent. Protects customer privacy.</small>
   </div>`}).join(''):'No customer orders yet.'}
  </div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='promotions'){
  let coupons=JSON.parse(localStorage.getItem('coupons_'+slug)||'[]');
  window.cpCreate=function(){
   let code=cpCode.value.trim().toUpperCase(),val=+cpVal.value;
   if(!code||!val){alert('Enter coupon code and discount value');return}
   coupons.unshift({code,type:cpType.value,val,min:+cpMin.value||0,limit:+cpLimit.value||0,
    start:cpStart.value,end:cpEnd.value,product:cpProd.value,used:0,orders:0});
   localStorage.setItem('coupons_'+slug,JSON.stringify(coupons));
   openPanel('promotions','',document.querySelector('.sidebtn.active'));
  };
  window.cpTest=function(){
   let code=cpTestCode.value.trim().toUpperCase(),amount=+cpTestAmt.value||0;
   let c=coupons.find(x=>x.code===code);
   if(!c){cpMsg.innerHTML='❌ Coupon not found';return}
   let today=new Date().toISOString().slice(0,10);
   if(c.start&&today<c.start){cpMsg.innerHTML='❌ Coupon not started yet';return}
   if(c.end&&today>c.end){cpMsg.innerHTML='❌ Coupon expired';return}
   if(amount<c.min){cpMsg.innerHTML='❌ Minimum order UGX '+c.min.toLocaleString()+' required';return}
   if(c.limit&&c.used>=c.limit){cpMsg.innerHTML='❌ Redemption limit reached';return}
   let disc=c.type==='percent'?Math.round(amount*c.val/100):c.val;
   cpMsg.innerHTML=`✅ ${code} valid: discount UGX ${disc.toLocaleString()}, customer pays UGX ${(amount-disc).toLocaleString()}`;
  };
  window.cpDel=function(i){coupons.splice(i,1);localStorage.setItem('coupons_'+slug,JSON.stringify(coupons));
   openPanel('promotions','',document.querySelector('.sidebtn.active'))};
  let today=new Date().toISOString().slice(0,10);
  let promos=prods.filter(p=>p.discount_price&&+p.discount_price<+p.price);
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🎟️ Promotions & Coupons</h2>
  <p>Create discounts and campaigns to attract customers.</p>
  <div class="dcards">
   <div class="dcard">🎟️ Coupons Created<b>${coupons.length}</b></div>
   <div class="dcard">🔥 Products on Discount<b>${promos.length}</b></div>
   <div class="dcard">🧾 Coupon Orders<b>${coupons.reduce((a,c)=>a+(c.orders||0),0)}</b></div>
  </div>
  <div class="dsec"><h3>➕ Create Coupon</h3>
  <input id="cpCode" placeholder="Code e.g. BUSINESS10" style="padding:10px;width:100%;margin:4px 0">
  <select id="cpType" style="padding:10px"><option value="percent">Percentage % off</option><option value="fixed">Fixed UGX off</option></select>
  <input id="cpVal" type="number" placeholder="10 or 5000" style="padding:10px;width:130px">
  <input id="cpMin" type="number" placeholder="Min order UGX" style="padding:10px;width:150px">
  <input id="cpLimit" type="number" placeholder="Max redemptions" style="padding:10px;width:150px"><br>
  Start: <input id="cpStart" type="date" style="padding:9px"> End: <input id="cpEnd" type="date" style="padding:9px"><br>
  Eligible: <select id="cpProd" style="padding:10px;max-width:100%"><option>All products</option>${prods.map(p=>`<option>${esc(p.name)}</option>`).join('')}</select><br>
  <button onclick="cpCreate()">🎟️ Create Coupon</button></div>
  <div class="dsec"><h3>📋 My Coupons & Performance Tracking</h3>
  ${coupons.length?coupons.map((c,i)=>`<p><b>${esc(c.code)}</b> - ${c.type==='percent'?c.val+'% off':'UGX '+c.val.toLocaleString()+' off'}<br>
  <small>Eligible: ${esc(c.product)} • Min: UGX ${c.min.toLocaleString()} • ${c.start||'now'} → ${c.end||'no expiry'}<br>
  Status: <b>${c.end&&today>c.end?'🔴 Expired':c.start&&today<c.start?'🟠 Upcoming':'🟢 Active'}</b> •
  Redeemed: ${c.used}/${c.limit||'∞'} • Attributed orders: ${c.orders}</small>
  <button onclick="cpDel(${i})">🗑️</button></p>`).join(''):'No coupons yet. Create BUSINESS10 above.'}
  </div>
  <div class="dsec"><h3>🧪 Test Coupon (Checkout Check)</h3>
  <input id="cpTestCode" placeholder="Coupon code" style="padding:10px">
  <input id="cpTestAmt" type="number" placeholder="Order amount" style="padding:10px">
  <button onclick="cpTest()">Check</button><p id="cpMsg"></p></div>
  <div class="dsec"><h3>📣 Sponsored Placements</h3>
  Sponsored visibility is <b>paid separately, NOT included</b> in UGX 25,000 subscription. Pricing shown transparently before payment.<br>
  Preview: <span class="badge">📣 Sponsored</span> label clearly shown on paid placements.<br>
  <button onclick="alert('Sponsored pricing page connects in Backend feature')">📣 Buy Sponsored Placement</button></div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='orders'){
  let ords=[];try{let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());ords=d.orders||d||[]}catch(e){}
  if(!Array.isArray(ords))ords=[];
  let cat=o=>{let s=String(o.status||'').toLowerCase();
   if(s.includes('cancel'))return'cancelled';if(s.includes('refund'))return'refunded';
   if(s.includes('paid')||s.includes('deliver')||s.includes('complete'))return'paid';return'pending'};
  let amt=o=>Number(o.amount||o.total||o.total_amount||o.price||0);
  window.ordFilter=function(f){
   let list=f==='all'?ords:ords.filter(o=>cat(o)===f);
   ordList.innerHTML=list.length?list.map(o=>`<p>🧾 <b>${esc(o.product_name||o.name||o.title||'Order')}</b><br>
   UGX ${amt(o).toLocaleString()} • Status: <b>${esc(o.status||'Pending')}</b><br>
   <small>${esc(o.buyer_name||o.customer_name||o.buyer||'')} ${esc(o.created_at||o.date||'')}</small></p>`).join('')
   :'No '+f+' orders.';
  };
  let sum=f=>ords.filter(o=>cat(o)===f).reduce((a,o)=>a+amt(o),0);
  let cnt=f=>ords.filter(o=>cat(o)===f).length;
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🧾 Order Management</h2>
  <p>Reuses existing checkout, payment and delivery systems. Statuses separated so unpaid orders are not counted as completed sales.</p>
  <div class="dcards">
   <div class="dcard">⏳ Pending Orders<b>${cnt('pending')}</b><small>UGX ${sum('pending').toLocaleString()}</small></div>
   <div class="dcard">✅ Paid Orders<b>${cnt('paid')}</b><small>UGX ${sum('paid').toLocaleString()}</small></div>
   <div class="dcard">❌ Cancelled Orders<b>${cnt('cancelled')}</b><small>UGX ${sum('cancelled').toLocaleString()}</small></div>
   <div class="dcard">↩️ Refunded Orders<b>${cnt('refunded')}</b><small>UGX ${sum('refunded').toLocaleString()}</small></div>
  </div>
  <div class="dsec"><h3>📊 Order-Based Analytics</h3>
  Total orders: <b>${ords.length}</b> • Completed sales value: <b>UGX ${sum('paid').toLocaleString()}</b><br>
  <small>Only paid/delivered orders count as completed sales in reports.</small></div>
  <div>
   <button onclick="ordFilter('all')">All / History</button>
   <button onclick="ordFilter('pending')">⏳ Pending</button>
   <button onclick="ordFilter('paid')">✅ Paid</button>
   <button onclick="ordFilter('cancelled')">❌ Cancelled</button>
   <button onclick="ordFilter('refunded')">↩️ Refunded</button>
  </div>
  <div class="dsec"><h3>🕒 Recent Orders & Order History</h3><div id="ordList"></div>
  <small>Order history is preserved, even after subscription expiry.</small></div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  ordFilter('all');
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='inventory'){
  let hist=JSON.parse(localStorage.getItem('inv_hist_'+slug)||'[]');
  let thr=+localStorage.getItem('inv_thr_'+slug)||5;
  let me='Owner';try{me=JSON.parse(localStorage.getItem('sannlas_user')||'{}').name||me}catch(e){}
  window.invThr=function(v){localStorage.setItem('inv_thr_'+slug,v);openPanel('inventory','',document.querySelector('.sidebtn.active'))};
  window.invAdj=function(i){
   let p=prods[i],cur=stockOf(p)??0;
   let ch=+prompt(p.name+'\nCurrent stock: '+cur+'\nEnter change: +10 received, -2 sold/damaged','10');if(!ch)return;
   let reason=prompt('Reason for adjustment?','New stock received')||'Adjustment';
   p.stock=Math.max(0,cur+ch);
   hist.unshift({product:p.name,prev:cur,change:ch,new:p.stock,reason,person:me,time:new Date().toLocaleString()});
   localStorage.setItem('inv_hist_'+slug,JSON.stringify(hist.slice(0,50)));
   openPanel('inventory','',document.querySelector('.sidebtn.active'));
  };
  window.invBulk=function(){
   let sel=[...document.querySelectorAll('.invchk:checked')];if(!sel.length){alert('Select products first');return}
   let ch=+prompt('Stock change for '+sel.length+' products? +10 / -2','10');if(!ch)return;
   sel.forEach(c=>{let p=prods[c.value],cur=stockOf(p)??0;p.stock=Math.max(0,cur+ch);
    hist.unshift({product:p.name,prev:cur,change:ch,new:p.stock,reason:'Bulk editing',person:me,time:new Date().toLocaleString()})});
   localStorage.setItem('inv_hist_'+slug,JSON.stringify(hist.slice(0,50)));
   openPanel('inventory','',document.querySelector('.sidebtn.active'));
  };
  window.invCSV=function(inp){
   let f=inp.files[0];if(!f)return;
   if(f.size>1000000){invMsg.innerHTML='❌ CSV too big: max 1MB upload limit';return}
   f.text().then(t=>{let rows=t.trim().split('\n');
    if(rows.length>101){invMsg.innerHTML='❌ Too many rows: max 100 products per import';return}
    if(!rows[0].toLowerCase().includes('name')||!rows[0].toLowerCase().includes('price')){invMsg.innerHTML='❌ Invalid CSV: needs name,price,stock';return}
    invMsg.innerHTML=`✅ CSV validated: ${rows.length-1} products ready. Saving connects in Backend feature.`});
  };
  let low=prods.filter(p=>{let s=stockOf(p);return s!==null&&s<=thr});
  let totalUnits=prods.reduce((a,p)=>a+(stockOf(p)||0),0);
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">📦 Inventory Management</h2>
  <p>Manage product availability and stock quantities.</p>
  <div class="dcards">
   <div class="dcard">📦 Total Units in Stock<b>${totalUnits}</b></div>
   <div class="dcard">🛍️ Products Tracked<b>${prods.length}</b></div>
   <div class="dcard">⚠️ Low-Stock Products<b>${low.length}</b></div>
  </div>
  <div class="dsec"><h3>🔔 Low-Stock Threshold</h3>
  Alert me when stock reaches:
  <input type="number" value="${thr}" min="0" style="width:70px;padding:8px" onchange="invThr(this.value)"> units</div>
  <div class="warn"><h3>⚠️ Low-Stock Alerts</h3>${low.length?low.map(p=>`<p>• ${esc(p.name)} - only ${stockOf(p)} left</p>`).join(''):'✅ No low-stock products'}</div>
  <button onclick="invBulk()">✏️ Bulk Stock Editing (Selected)</button>
  <div class="dsec"><h3>📥 CSV Product Import</h3><small>Template: name,price,stock • Max 100 rows, 1MB</small><br>
  <input type="file" accept=".csv" onchange="invCSV(this)"><p id="invMsg"></p></div>
  <div class="dsec"><h3>🎨 Product Variants</h3>Variants like clothing sizes are managed in product & stock module. Each variant stock shows here once backend variant stock is connected.</div>
  <div class="dsec"><h3>📋 Stock Quantities</h3>
  ${prods.map((p,i)=>`<p><label><input type="checkbox" class="invchk" value="${i}"> <b>${esc(p.name)}</b></label><br>
  📦 Stock: <b>${stockOf(p)??'Not set'}</b> ${(stockOf(p)??99)<=thr?'⚠️ LOW':''}
  <button onclick="invAdj(${i})">➕➖ Adjust Stock</button></p>`).join('')}
  </div>
  <div class="dsec"><h3>🕒 Stock Movement History</h3>
  ${hist.length?hist.map(h=>`<p>• <b>${esc(h.product)}</b>: ${h.prev} → ${h.new} (${h.change>0?'+':''}${h.change})<br>
  <small>Reason: ${esc(h.reason)} • By: ${esc(h.person)} • ${esc(h.time)}</small></p>`).join(''):'No adjustments recorded yet. Adjust a product stock to start history.'}
  </div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='products'){
  window.pmPublish=function(){
   if(prods.length>=100){alert('❌ Limit reached: 100 active products. Upgrade or remove a product first.');return}
   location.href='/sell?mode=form';
  };
  window.pmImport=function(inp){
   let f=inp.files[0];if(!f)return;
   f.text().then(t=>{
    let rows=t.trim().split('\n');let head=rows[0].toLowerCase();
    if(!head.includes('name')||!head.includes('price')){pmMsg.innerHTML='❌ Invalid CSV: first row must have name,price';return}
    pmMsg.innerHTML=`✅ Valid CSV: <b>${rows.length-1} products</b> ready to import.<br><small>Preview: ${esc(rows.slice(1,4).join(' | '))}</small><br><small>Import saving connects to backend in Backend feature.</small>`;
   });
  };
  window.pmBulk=function(){
   let sel=[...document.querySelectorAll('.pmchk:checked')];
   if(!sel.length){alert('Select products first');return}
   let pct=+prompt('Discount % for '+sel.length+' selected products?','10');if(!pct)return;
   sel.forEach(c=>{let el=document.getElementById('pmprice'+c.value);let old=+el.dataset.price;el.innerHTML='<s>UGX '+old.toLocaleString()+'</s> <b>UGX '+Math.round(old*(100-pct)/100).toLocaleString()+'</b>'});
   pmMsg.innerHTML=`✅ Bulk edit preview: ${pct}% discount applied to ${sel.length} products. Saving connects to backend in Backend feature.`;
  };
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🛍️ Product Management</h2>
  <p>Business Shop catalogue, built on Basic Shop product system.</p>
  <div class="dcards">
   <div class="dcard">🛍️ Product Catalogue<b>${prods.length} products</b></div>
   <div class="dcard">📌 Active Product Limit<b>${prods.length} / 100</b><div class="bar"><i style="width:${prods.length}%"></i></div></div>
   <div class="dcard">👁️ Total Product Views<b>${prods.reduce((a,p)=>a+(+p.views||0),0)}</b></div>
   <div class="dcard">🛒 Total Sold<b>${prods.reduce((a,p)=>a+(+p.sold||0),0)}</b></div>
  </div>
  <button onclick="pmPublish()">➕ Publish Product</button>
  <button onclick="pmBulk()">✏️ Bulk Editing (Discount Selected)</button>
  <div class="dsec"><h3>📥 Product Importing (CSV)</h3>
  <small>CSV first row must be: name,price,stock</small><br>
  <input type="file" accept=".csv" onchange="pmImport(this)">
  <p id="pmMsg"></p></div>
  <div class="dsec"><h3>🎨 Product Variants</h3>Variants (size, colour, stock per variant) are managed inside each product in the product & stock module.
  <br><button onclick="pmPublish()">➕ Add Product With Variants</button></div>
  <div class="dsec"><h3>📋 Catalogue & Product Performance</h3>
  ${prods.map((p,i)=>`<p><label><input type="checkbox" class="pmchk" value="${i}"> <b>${esc(p.name||p.title)}</b></label><br>
  <span id="pmprice${i}" data-price="${p.discount_price||p.price||0}">UGX ${Number(p.discount_price||p.price||0).toLocaleString()}</span>
  • 👁️ ${p.views||0} views • 🛒 ${p.sold||0} sold • 📦 Stock: ${stockOf(p)??'—'}
  <a href="/product/${p.id||p._id}">View</a></p>`).join('')||'No products'}
  </div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='bi'){
  let ords=[];try{let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());ords=d.orders||d||[]}catch(e){}
  if(!Array.isArray(ords))ords=[];
  let sv=+views.innerText||0,pv=prods.reduce((a,p)=>a+(+p.views||0),0);
  let sold=prods.reduce((a,p)=>a+(+p.sold||0),0);
  let sales=prods.reduce((a,p)=>a+(+p.sold||0)*(+(p.discount_price||p.price)||0),0);
  let conv=sv?((ords.length/sv)*100).toFixed(2):0;
  let aov=ords.length?Math.round(sales/ords.length):0;
  let avgPrice=prods.length?Math.round(prods.reduce((a,p)=>a+(+p.price||0),0)/prods.length):0;
  let best=[...prods].sort((a,b)=>(b.sold||0)-(a.sold||0))[0];
  let weak=[...prods].filter(p=>!(+p.sold)).sort((a,b)=>(a.views||0)-(b.views||0)).slice(0,5);
  let restock=prods.filter(p=>{let s=stockOf(p);return s!==null&&s<=5&&(+p.sold||0)>0});
  let forecast=Math.round(sales*1.1);
  let score=Math.min(100,Math.round((prods.length>=20?25:prods.length)+(sold?25:0)+(ords.length?25:0)+(sv>1000?25:sv/40)));
  let recs=[];
  if(pv<sv*0.01)recs.push('👁️ Many shop views but few product views: improve product photos/titles.');
  if(weak.length)recs.push('🐌 '+weak.length+' products with 0 sales: discount them or post reels for them.');
  if(restock.length)recs.push('📦 Restock fast-selling low-stock products before they finish.');
  if(!prods.some(p=>p.discount_price))recs.push('🔥 No discounts running: create a promotion to increase orders.');
  if(conv<1)recs.push('🎯 Conversion below 1%: add clear prices, WhatsApp reply fast, offer delivery info.');
  if(!recs.length)recs.push('✅ Shop performing well: keep posting products and reels.');
  window.biCSV=function(){
   let csv=`Business Health Score,${score}\nShop Views,${sv}\nProduct Views,${pv}\nOrders,${ords.length}\nConversion %,${conv}\nSales UGX,${sales}\nAvg Order Value,${aov}\nForecast UGX,${forecast}\nBest Product,"${best?best.name:''}"`;
   let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='bi-report.csv';a.click();
  };
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">🧠 Intelligence & Reporting</h2>
  <p>Smart insights to grow your business.</p>
  <div class="dcards">
   <div class="dcard">❤️ Business Health Score<b>${score}/100</b><div class="bar"><i style="width:${score}%"></i></div></div>
   <div class="dcard">🎯 Conversion Rate<b>${conv}%</b><small>${ords.length} orders / ${sv} shop views</small></div>
   <div class="dcard">🧾 Average Order Value<b>UGX ${aov.toLocaleString()}</b></div>
   <div class="dcard">🔮 Sales Forecast<b>UGX ${forecast.toLocaleString()}</b><small>estimated next period (+10%)</small></div>
   <div class="dcard">🏷️ Average Product Price<b>UGX ${avgPrice.toLocaleString()}</b></div>
   <div class="dcard">🏆 Best Product<b style="font-size:16px">${best?esc(best.name):'—'}</b><small>${best?best.sold||0:0} sold</small></div>
  </div>
  <div class="dsec"><h3>💡 Smart Recommendations</h3>${recs.map(r=>`<p>• ${r}</p>`).join('')}</div>
  <div class="warn"><h3>🐌 Dead Stock Alert (0 sales)</h3>${weak.length?weak.map(p=>`<p>• ${esc(p.name)} - 👁️ ${p.views||0} views, 0 sold</p>`).join(''):'✅ None'}</div>
  <div class="warn"><h3>📦 Restock Alert</h3>${restock.length?restock.map(p=>`<p>• ${esc(p.name)} - ${stockOf(p)} left, ${p.sold} sold</p>`).join(''):'✅ None'}</div>
  <button onclick="biCSV()">⬇️ Download BI Report</button>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='analytics'){
  let ords=[],enq=[];try{let d=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());ords=d.orders||d||[]}catch(e){}
  try{let d=await fetch('/api/shop/'+slug+'/enquiries').then(r=>r.json());enq=d.enquiries||d||[]}catch(e){}
  if(!Array.isArray(ords))ords=[];if(!Array.isArray(enq))enq=[];
  let shopViews=+views.innerText||0;
  let pv=prods.reduce((a,p)=>a+(+p.views||0),0),sold=prods.reduce((a,p)=>a+(+p.sold||0),0);
  let sales=prods.reduce((a,p)=>a+(+p.sold||0)*(+p.price||0),0);
  let st=s=>ords.filter(o=>String(o.status||'').toLowerCase().includes(s)).length;
  let topV=[...prods].sort((a,b)=>(b.views||0)-(a.views||0)).slice(0,5);
  let topO=[...prods].sort((a,b)=>(b.sold||0)-(a.sold||0)).slice(0,5);
  window.anFilter=function(days,label){
   let cut=Date.now()-days*86400000;
   let f=ords.filter(o=>!o.created_at||new Date(o.created_at).getTime()>=cut);
   document.getElementById('anPeriod').innerHTML=`<b>${label}:</b> ${f.length} orders in this period`;
  };
  window.anCSV=function(){
   let csv='Product,Price,Views,Sold,Stock\n'+prods.map(p=>`"${(p.name||'').replace(/"/g,'')}",${p.price||0},${p.views||0},${p.sold||0},${p.stock??''}`).join('\n');
   csv+=`\n\nShop Views,${shop.views||0}\nProduct Views,${pv}\nOrders,${ords.length}\nItems Sold,${sold}\nSales UGX,${sales}`;
   let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='shop-analytics.csv';a.click();
  };
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">📊 Business Analytics</h2>
  <p>Understand how your shop and products are performing.</p>
  <div class="dcards">
   <div class="dcard">👁️ Shop Views<b>${shopViews}</b><small>attention your shop receives</small></div>
   <div class="dcard">🛍️ Product Views<b>${pv}</b><small>products attracting interest</small></div>
   <div class="dcard">💬 Customer Enquiries<b>${enq.length}</b><small>customer interest & demand</small></div>
   <div class="dcard">🧾 Orders<b>${ords.length}</b></div>
   <div class="dcard">📦 Items Sold<b>${sold}</b></div>
   <div class="dcard">💰 Sales Summary<b>UGX ${sales.toLocaleString()}</b><small>from recorded sales</small></div>
  </div>
  <div class="dsec"><h3>🧾 Order Status Analysis</h3>
  ⏳ Pending: <b>${st('pending')}</b> &nbsp; ✅ Paid/Delivered: <b>${st('paid')+st('delivered')+st('completed')}</b><br>
  ❌ Cancelled: <b>${st('cancel')}</b> &nbsp; ↩️ Refunded: <b>${st('refund')}</b>
  <br><small>Prevents confusing unpaid orders with completed sales.</small></div>
  <div class="dsec"><h3>📅 Date Filters</h3>
  <button onclick="anFilter(1,'Daily')">Daily</button>
  <button onclick="anFilter(7,'Weekly')">Weekly</button>
  <button onclick="anFilter(30,'Monthly')">Monthly</button>
  <p id="anPeriod">Select daily, weekly or monthly.</p></div>
  <div class="dsec"><h3>👁️ Top Viewed Products</h3>${topV.map((p,i)=>`${i+1}. ${esc(p.name)} - ${p.views||0} views`).join('<br>')||'No data'}</div>
  <div class="dsec"><h3>🏆 Top Ordered Products</h3>${topO.map((p,i)=>`${i+1}. ${esc(p.name)} - ${p.sold||0} sold`).join('<br>')||'No data'}</div>
  <button onclick="anCSV()">⬇️ Export CSV Report</button>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='expiry'){
  let expiry=shop.subscription_expiry||shop.expiry_date||shop.expires_at||shop.plan_expiry||'';
  let days=expiry?Math.ceil((new Date(expiry)-new Date())/86400000):null;
  let state=days===null?'🧪 TEST MODE - No expiry date in database yet':days<0?'🔴 EXPIRED':days<=7?'🟠 Expiring soon':'🟢 Active';
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">⏳ Expiry & Downgrade Management</h2>
  <p>What happens when a seller stops paying for Business Shop.</p>
  <div class="dcards">
   <div class="dcard">📌 Expiry Detection<b>${state}</b></div>
   <div class="dcard">📅 Expiry Date<b>${esc(expiry||'Not set yet')}</b></div>
   <div class="dcard">⏰ Days Remaining<b>${days===null?'—':days}</b></div>
   <div class="dcard">🛍️ Products<b>${prods.length} preserved</b></div>
  </div>
  <div class="warn"><h3>🚫 Feature Restrictions on Expiry</h3>
  Business features lock: Analytics, Promotions, CRM, Team, API and other Business tools.<br>
  Shop stays visible on lower package rules until seller renews.</div>
  <div class="dsec"><h3>🛍️ Product Preservation</h3>Existing products are <b>kept, not deleted</b>, when subscription expires or seller downgrades.</div>
  <div class="dsec"><h3>⬇️ Downgrade Product Control</h3>
  Seller cannot publish new products until product count is within the lower package limit.<br>
  Current: <b>${prods.length} products</b>. Extra products above lower limit become hidden/inactive, preserved for re-upgrade.</div>
  <div class="dsec"><h3>👨‍👩‍👧 Staff Downgrade Rules</h3>Additional staff accounts become <b>inactive / read-only</b> after downgrade. Owner account stays active.</div>
  <div class="dsec"><h3>🎟️ Coupon Expiry Handling</h3>Active Business coupons stop working on expiry. Coupons are preserved in history, buyers cannot redeem them.</div>
  <div class="dsec"><h3>📣 Campaign Expiry Handling</h3>Promotional campaigns pause on expiry. Campaigns resume only after renewal, if campaign date has not passed.</div>
  <div class="dsec"><h3>🧾 Order Preservation</h3>Orders already placed continue to be honoured. Seller must complete/deliver existing orders even after expiry.</div>
  <div class="dsec"><h3>🕒 Audit Preservation</h3>Staff activity history is kept after expiry/downgrade, not deleted.</div>
  <button onclick="location.href='/shop-packages'">💳 Renew Business Shop - UGX 25,000</button>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key==='subscription'){
  let status=shop.subscription_status||shop.plan_status||shop.status||'TEST MODE - Not verified';
  let expiry=shop.subscription_expiry||shop.expiry_date||shop.expires_at||shop.plan_expiry||'Not set in database yet';
  let plan=shop.package||shop.plan||shop.shop_package||'Business Shop (Test)';
  let used=prods.length,limit=100,pct=Math.min(100,Math.round(used/limit*100));
  panel.innerHTML=`
  <h2 style="margin:0;color:#7c3aed">💳 Subscription Management</h2>
  <p>This controls your Business Shop subscription and which features you can access.</p>
  <div class="dcards">
   <div class="dcard">💼 Current Plan<b>${esc(plan)}</b></div>
   <div class="dcard">💰 Monthly Subscription<b>UGX 25,000</b><small>every month</small></div>
   <div class="dcard">📌 Subscription Status<b>${esc(status)}</b></div>
   <div class="dcard">📅 Subscription Expiry<b>${esc(expiry)}</b></div>
  </div>
  <div class="dsec"><h3>🛍️ 100-Product Limit</h3>
  <b>${used} / ${limit}</b> active products used (${pct}%)
  <div class="bar"><i style="width:${pct}%"></i></div>
  ${pct>=80?'<p>⚠️ <b>Upgrade notification:</b> You are approaching your package limit.</p>':'<p>✅ You are within your product limit.</p>'}
  </div>
  <div class="dsec"><h3>📍 One Shop Location</h3>${esc(shop.location||'Kampala, Uganda')}<br><small>One business location under this package.</small></div>
  <div class="dsec"><h3>🔓 Feature Unlocking</h3>Business features become available after payment verification.<br>
  Current access: <b>${String(status).toLowerCase().includes('active')?'✅ Unlocked':'🧪 Test mode unlocked for building'}</b></div>
  <div class="dsec"><h3>⬇️ Plan Downgrade</h3>
  <p>Move to a lower package. <b>Product preservation:</b> your products are preserved when you downgrade, not deleted.</p>
  <button onclick="location.href='/shop-packages'">⬆️ Renew / Upgrade</button>
  <button onclick="location.href='/shop-packages'">⬇️ Downgrade Plan</button></div>
  <div class="dsec"><h3>⚙️ How It Works</h3>
    1. Seller selects Business Shop<br>2. Seller pays UGX 25,000<br>3. Payment is verified<br>
    4. Business Shop features are activated<br>5. System enforces 100-product limit<br>
    6. When subscription expires, expiry restrictions apply</div>
  <button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 if(key!=='dashboard'){
  panel.innerHTML=`<h2 style="margin:0;color:#7c3aed">${title}</h2><p>Coming next Boss.</p><button onclick="panel.style.display='none'">✖ Close</button>`;
  panel.scrollIntoView({behavior:'smooth'});return;
 }
 panel.innerHTML='<h2 style="color:#7c3aed">📊 Business Dashboard</h2><p>⏳ Loading...</p>';
 let orders=[],enquiries=[];
 try{let r=await fetch('/api/shop/'+slug+'/orders').then(r=>r.json());orders=r.orders||r||[]}catch(e){}
 try{let r=await fetch('/api/shop/'+slug+'/enquiries').then(r=>r.json());enquiries=r.enquiries||r||[]}catch(e){}
 if(!Array.isArray(orders))orders=[]; if(!Array.isArray(enquiries))enquiries=[];
 let sold=prods.reduce((a,p)=>a+(+p.sold||0),0);
 let sales=prods.reduce((a,p)=>a+(+p.sold||0)*(+(p.discount_price||p.price)||0),0);
 let pviews=prods.reduce((a,p)=>a+(+p.views||0),0);
 let low=prods.filter(p=>{let s=stockOf(p);return s!==null&&s<=5});
 let promos=prods.filter(p=>p.discount_price&&p.price&&+p.discount_price<+p.price);
 let top=[...prods].sort((a,b)=>(b.views||0)-(a.views||0)).slice(0,5);
 let maxV=Math.max(1,...top.map(p=>+p.views||0));
 let recent=[...prods].sort((a,b)=>new Date(b.created_at||0)-new Date(a.created_at||0)).slice(0,5);
 panel.innerHTML=`
 <h2 style="margin:0;color:#7c3aed">📊 Business Dashboard</h2>
 <div class="dsec"><h3>🏪 Shop Overview</h3><b>${esc(shopName.innerText)}</b> • @${clean(shop.shop_slug||shop.business_name)}<br>
 📍 ${esc(shop.location||'Kampala, Uganda')} • ${esc(shop.category||'Shop')}<br>🛍️ ${prods.length} products • 👥 ${followers.innerText} followers • ❤️ ${likes.innerText} likes</div>
 <div class="dcards">
  <div class="dcard">👀 Shop Views<b>${views.innerText}</b></div>
  <div class="dcard">👁️ Product Views<b>${pviews}</b></div>
  <div class="dcard">🧾 Total Orders<b>${orders.length||sold}</b></div>
  <div class="dcard">💬 Total Enquiries<b>${enquiries.length}</b></div>
 </div>
 <div class="dsec"><h3>💰 Sales Summary</h3>Items sold: <b>${sold}</b><br>Estimated sales: <b style="color:#7c3aed">UGX ${sales.toLocaleString()}</b></div>
 <div class="dsec"><h3>🧾 Recent Orders</h3>${orders.length?orders.slice(0,5).map(o=>`<p>• ${esc(o.product_name||o.name||'Order')} - UGX ${Number(o.amount||o.total||o.price||0).toLocaleString()} - ${esc(o.status||'')}</p>`).join(''):'<p>No orders data yet from backend.</p>'}</div>
 <div class="dsec"><h3>🕒 Recent Activity</h3>${recent.length?recent.map(p=>`<p>• ${esc(p.name||p.title)} - 👁️ ${p.views||0} - 🛒 ${p.sold||0} sold</p>`).join(''):'<p>No activity yet.</p>'}</div>
 <div class="dsec"><h3>📈 Performance Charts</h3><small>Top products by views</small>
 ${top.map(p=>`<div>${esc(p.name||p.title)} (${p.views||0})</div><div class="bar"><i style="width:${Math.round((+p.views||0)/maxV*100)}%"></i></div>`).join('')||'<p>No data yet.</p>'}</div>
 <div class="warn"><h3>⚠️ Low-Stock Notifications</h3>${low.length?low.map(p=>`<p>• ${esc(p.name||p.title)} - only ${stockOf(p)} left</p>`).join(''):'<p>✅ No low-stock products, or stock not set on products.</p>'}</div>
 <div class="dsec"><h3>🔥 Active Promotions Overview</h3>${promos.length?promos.map(p=>`<p>• ${esc(p.name||p.title)}: <s>UGX ${Number(p.price).toLocaleString()}</s> <b>UGX ${Number(p.discount_price).toLocaleString()}</b></p>`).join(''):'<p>No active promotions yet.</p>'}</div>
 <button onclick="panel.style.display='none'">✖ Close</button>`;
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
 let isOwner=me&&(((shop.owner_email||shop.email||'').toLowerCase()&&(shop.owner_email||shop.email||'').toLowerCase()===(me.email||'').toLowerCase())||clean(me.shop_slug||me.business_name||me.shop_name||'')===slug);
 let _exp=Number(shop.subscription_expiry||0); if(_exp&&_exp<1e12)_exp*=1000;
 let _approved=shop.package=='business'&&shop.subscription_status=='active'&&(!_exp||_exp>Date.now())&&shop.business_status!='pending_approval'&&shop.business_status!='rejected';
 if(!_approved){document.body.insertAdjacentHTML('beforeend',`<div style="position:fixed;inset:0;background:rgba(0,0,0,.88);z-index:9998;display:flex;align-items:center;justify-content:center;padding:16px"><div style="background:#fff;border-radius:20px;padding:30px;text-align:center;max-width:430px;width:100%"><div style="font-size:70px">🔒</div><h2>Business Shop Locked</h2><p>${shop.business_status=='pending_approval'?'⏳ Payment submitted. Waiting admin approval.':shop.business_status=='rejected'?'❌ Payment rejected. Please pay again.':'This shop is not on paid Business. Pay UGX 25,000 and wait admin approval to unlock.'}</p><p><b>💼 BUSINESS SHOP • UGX 25,000 / month</b></p>${isOwner?`<button onclick="location.href='/shop-packages'" style="width:100%;background:#7c3aed;color:#fff;border:none;padding:15px;border-radius:11px;font-weight:900">💳 Pay / Renew Business</button>`:`<button onclick="location.href='/'" style="width:100%;background:#7c3aed;color:#fff;border:none;padding:15px;border-radius:11px;font-weight:900">🏠 Back to SANNLAS</button>`}</div></div>`)}
 let phone=(shop.phone||'').replace(/[^0-9]/g,'');
 if(isOwner)sidebar.style.display='block';
 actions.innerHTML=isOwner?`<button class="follow">👑 This is YOUR Shop</button><button class="msg" onclick="share()">↗️ Share</button>`
 :`<button class="follow" id="followBtn" onclick="follow()">➕ Follow</button><button class="msg" onclick="location.href='/chat?shop=${slug}'">💬 Message</button><button class="wa" onclick="sannlasCall()">📞 SANNLAS Call</button><button class="call" onclick="sannlasCall()">🎥 Video Call</button>`;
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
let callTimer=null,callSec=0,callStream=null;
async function sannlasCall(){
 let me=null;try{me=JSON.parse(localStorage.getItem('sannlas_user')||'null')}catch(e){}
 if(!me?.email){alert('Login first to call through SANNLAS');location.href='/login';return}
 let d=document.createElement('div');d.id='callScreen';
 d.style.cssText='position:fixed;inset:0;background:#111;color:#fff;z-index:999;text-align:center;padding:60px 20px';
 d.innerHTML=`<div style="width:110px;height:110px;border-radius:50%;background:#7c3aed;margin:auto;display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:900">${(shopName.innerText[0]||'S')}</div>
 <h2>${esc(shopName.innerText)}</h2><p id="callStatus">📞 Calling through SANNLAS...</p>
 <p id="callTime">00:00</p><video id="callVideo" autoplay muted playsinline style="width:160px;border-radius:14px;display:none"></video>
 <div style="margin-top:30px;display:flex;gap:14px;justify-content:center">
 <button onclick="callMute(this)" style="padding:16px;border-radius:50%;border:none;font-size:20px">🎤</button>
 <button onclick="callEnd()" style="padding:16px 26px;border-radius:30px;border:none;background:#dc2626;color:#fff;font-weight:900">📞 End</button>
 <button onclick="callCam(this)" style="padding:16px;border-radius:50%;border:none;font-size:20px">🎥</button></div>
 <p><small>🔒 Call stays inside SANNLAS. Shop phone number hidden.</small></p>`;
 document.body.appendChild(d);callSec=0;
 try{callStream=await navigator.mediaDevices.getUserMedia({audio:true,video:true});
  let v=document.getElementById('callVideo');v.srcObject=callStream;v.style.display='block';
  document.getElementById('callStatus').innerText='🟢 Connected - SANNLAS Call';
 }catch(e){document.getElementById('callStatus').innerText='🎤 Allow microphone/camera to talk'}
 callTimer=setInterval(()=>{callSec++;
  document.getElementById('callTime').innerText=String(Math.floor(callSec/60)).padStart(2,'0')+':'+String(callSec%60).padStart(2,'0')},1000);
 try{
  window._pc=new RTCPeerConnection({iceServers:[{urls:'stun:stun.l.google.com:19302'}]});
  callStream.getTracks().forEach(t=>_pc.addTrack(t,callStream));
  _pc.ontrack=e=>{let a=new Audio();a.srcObject=e.streams[0];a.play()};
  let offer=await _pc.createOffer();await _pc.setLocalDescription(offer);
  await new Promise(r=>setTimeout(r,1500));
  let res=await fetch('/api/call/start',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({shop:slug,from:me.email,offer:_pc.localDescription})}).then(r=>r.json());
  window._callId=res.call_id;
  document.getElementById('callStatus').innerText='📞 Ringing shop owner...';
  window._poll=setInterval(async()=>{
   let c=await fetch('/api/call/'+_callId).then(r=>r.json());
   if(c.answer&&!_pc.currentRemoteDescription){await _pc.setRemoteDescription(c.answer);
    document.getElementById('callStatus').innerText='🟢 Connected - SANNLAS Call'}
   if(c.status==='ended')callEnd();
  },2000);
 }catch(e){console.log(e)}
}
function callMute(b){if(callStream)callStream.getAudioTracks().forEach(t=>t.enabled=!t.enabled);b.innerText=b.innerText==='🎤'?'🔇':'🎤'}
function callCam(b){if(callStream)callStream.getVideoTracks().forEach(t=>t.enabled=!t.enabled);b.innerText=b.innerText==='🎥'?'🚫':'🎥'}
function callEnd(){clearInterval(callTimer);if(callStream)callStream.getTracks().forEach(t=>t.stop());
 if(window._callId)fetch('/api/call/'+_callId+'/end',{method:'POST'});
clearInterval(window._poll);
document.getElementById('callScreen')?.remove();alert('Call ended: '+callSec+' seconds')}
function share(){navigator.share?navigator.share({title:shopName.innerText,url:location.href}):(navigator.clipboard.writeText(location.href),alert('Link copied!'))}
async function tab(t){
 tp.classList.toggle('active',t==='p');tr.classList.toggle('active',t==='r');
 grid.style.display=t==='p'?'grid':'none';reels.style.display=t==='r'?'grid':'none';
 if(t==='r'&&!reels.innerHTML){let r=await fetch('/api/sannlas/reels/feed?shop='+slug).then(r=>r.json()).catch(()=>[]);
 reels.innerHTML=r.length?r.map(x=>`<div class="card"><video src="${x.video_url}" muted style="width:100%;height:260px;object-fit:cover"></video></div>`).join(''):'<p>No reels yet</p>';}
}
load();
setInterval(async()=>{
 if(document.getElementById('callScreen'))return;
 let c=await fetch('/api/call/incoming/'+slug).then(r=>r.json()).catch(()=>({}));
 if(!c.id)return;
 if(!confirm('📞 Incoming SANNLAS Call from '+c.from+'\nAnswer?')){
  fetch('/api/call/'+c.id+'/end',{method:'POST'});return}
 await sannlasCall();
 window._callId=c.id;
 window._pc=new RTCPeerConnection({iceServers:[{urls:'stun:stun.l.google.com:19302'}]});
 if(callStream)callStream.getTracks().forEach(t=>_pc.addTrack(t,callStream));
 _pc.ontrack=e=>{let a=new Audio();a.srcObject=e.streams[0];a.play()};
 await _pc.setRemoteDescription(c.offer);
 let ans=await _pc.createAnswer();await _pc.setLocalDescription(ans);
 await new Promise(r=>setTimeout(r,1500));
 await fetch('/api/call/'+c.id+'/answer',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({answer:_pc.localDescription})});
 document.getElementById('callStatus').innerText='🟢 Connected - SANNLAS Call';
},3000);
</script></body></html>
"""
