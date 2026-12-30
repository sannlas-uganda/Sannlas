from flask import Blueprint, request, jsonify, session, Response
import os, json, time

shop_packages_bp = Blueprint('shop_packages_bp', __name__)
DATABASE_URL = os.environ.get('DATABASE_URL','').replace('postgres://','postgresql://',1)

DEFAULT_PACKAGES = [
 {"id":"basic","name":"Basic Shop","price":10000,"days":30,"product_limit":20,"active":True,"features":["20 products","Personal shop link","Orders management","Basic statistics"]},
 {"id":"business","name":"Business Shop","price":25000,"days":30,"product_limit":100,"active":True,"recommended":True,"features":["100 products","Business analytics","Product performance","Promotional tools","Better visibility"]},
 {"id":"premium","name":"Premium Shop","price":50000,"days":30,"product_limit":300,"active":True,"features":["300 products","Advanced analytics","Priority visibility","Premium presentation","Priority support"]},
 {"id":"enterprise","name":"Enterprise Shop","price":0,"days":30,"product_limit":0,"active":True,"custom":True,"features":["Custom product limit","Dedicated support","Custom tools","Account manager"]}
]

FREE_EXISTING_CUTOFF = 1797552000
FREE_EXISTING_EXPIRY = FREE_EXISTING_CUTOFF + (30*24*60*60)

def _conn():
    import psycopg2
    return psycopg2.connect(DATABASE_URL, sslmode='require', connect_timeout=10)

def load_db(file, default):
    try:
        conn=_conn(); cur=conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key=%s",(file,))
        row=cur.fetchone(); cur.close(); conn.close()
        if not row: return default
        d=row[0]
        return json.loads(d) if isinstance(d,str) else d
    except Exception as e:
        print('packages load',e); return default

def save_db(file, data):
    conn=_conn(); cur=conn.cursor()
    cur.execute("INSERT INTO kv_store (key,data) VALUES (%s,%s) ON CONFLICT (key) DO UPDATE SET data=EXCLUDED.data",(file,json.dumps(data)))
    conn.commit(); cur.close(); conn.close()

def get_packages():
    pkgs=load_db('shop_packages.json', None)
    if not pkgs:
        pkgs=DEFAULT_PACKAGES
        try: save_db('shop_packages.json', pkgs)
        except: pass
    return pkgs

def my_email():
    return (session.get('email') or session.get('user_email') or '').lower().strip()
 
@shop_packages_bp.route('/api/shop-packages')
def api_packages():
    return jsonify({'success':True,'packages':[p for p in get_packages() if p.get('active',True)],'momo_number':os.environ.get('OWNER_MOMO','')})

@shop_packages_bp.route('/api/shop-packages/my')
def api_my_package():
    email=my_email()
    if not email: return jsonify({'success':False,'message':'Login first'}),401
    shops=load_db('shops.json',[]) or []
    shop=next((s for s in shops if str(s.get('owner_email','')).lower()==email),None)
    if not shop: return jsonify({'success':True,'package':'none','status':'pending','expiry':0,'used':0,'limit':0})
    pkgs={p['id']:p for p in get_packages()}
    pkg=pkgs.get(shop.get('package','none'),{})
    products=load_db('products.json',[]) or []
    # products table is separate, count via direct query fallback below if empty
    used=sum(1 for p in products if str(p.get('seller_email','')).lower()==email) if isinstance(products,list) else 0
    try:
        conn=_conn(); cur=conn.cursor()
        cur.execute("SELECT COUNT(*) FROM products WHERE LOWER(data->>'seller_email')=%s",(email,))
        used=int(cur.fetchone()[0]); cur.close(); conn.close()
    except: pass
    pkg_id=shop.get('package','none')
    status=shop.get('subscription_status','pending')
    limit=shop.get('product_limit_custom') or pkg.get('product_limit',0)
    pkg_name='Free Trial (14 days)' if pkg_id=='trial' else pkg.get('name','No Package')
    if pkg_id in ('none','',None):
        created = shop.get('created_at') or shop.get('created') or 0
        try: created = float(created)
        except: created = 0
        if not created or created <= FREE_EXISTING_CUTOFF:
            pkg_id='free'; pkg_name='Free Existing Shop (30 days)'
            if time.time() <= FREE_EXISTING_EXPIRY:
                status='active'; limit=max(used,20)
            else:
                status='expired'; limit=0
            shop_expiry = FREE_EXISTING_EXPIRY
        else:
            pkg_id='none'; pkg_name='No Package'; status='pending'; limit=0; shop_expiry=0
    else:
        shop_expiry = shop.get('subscription_expiry',0)
    if pkg_id not in ('none','free') and shop_expiry and float(shop_expiry)<=time.time(): status='expired'
    return jsonify({'success':True,'shop_slug':shop.get('shop_slug'),'business_name':shop.get('business_name') or shop.get('name','My Shop'),'logo':(shop.get('logo') if str(shop.get('logo','')).startswith('http') else ''),'package':pkg_id,'package_name':pkg_name,'status':status,'expiry':shop_expiry,'used':used,'limit':limit,'trial_used':bool(shop.get('trial_used'))})
@shop_packages_bp.route('/api/shop-packages/submit-payment',methods=['POST'])
def submit_payment():
    d=request.get_json() or {}
    email=my_email(); package_id=(d.get('package') or '').lower().strip()
    code=(d.get('momo_code') or '').strip().upper(); phone=(d.get('phone') or '').strip()
    if not email: return jsonify({'success':False,'message':'Login first'}),401
    pkg=next((p for p in get_packages() if p['id']==package_id),None)
    if not pkg: return jsonify({'success':False,'message':'Select package'}),400
    if pkg.get('custom'): return jsonify({'success':False,'message':'Enterprise: contact Sannlas admin'}),400
    if len(code)<5: return jsonify({'success':False,'message':'Enter valid MoMo code'}),400
    payments=load_db('shop_payments.json',[]) or []
    if any(str(p.get('momo_code','')).upper()==code for p in payments):
        return jsonify({'success':False,'message':'MoMo code already used'}),400
    shops=load_db('shops.json',[]) or []
    shop=next((s for s in shops if str(s.get('owner_email','')).lower()==email),{})
    used=0
    try:
        conn=_conn(); cur=conn.cursor()
        cur.execute("SELECT COUNT(*) FROM products WHERE LOWER(data->>'seller_email')=%s",(email,))
        used=int(cur.fetchone()[0]); cur.close(); conn.close()
    except: pass
    if pkg['product_limit'] < used:
        return jsonify({'success':False,'message':f"You have {used} products. {pkg['name']} allows {pkg['product_limit']}. Choose a bigger package."}),400
    if shop.get('subscription_status')=='active' and float(shop.get('subscription_expiry') or 0) > time.time():
        _cur = int(shop.get('product_limit_custom') or 0)
    if any(p.get('email')==email and p.get('status')=='pending' for p in payments):
        return jsonify({'success':False,'message':'You already have a pending payment. Wait for admin approval.'}),400
    pay={'id':int(time.time()*1000),'email':email,'phone':phone,'shop_slug':shop.get('shop_slug',''),'package':package_id,'amount':pkg['price'],'days':pkg['days'],'product_limit':pkg['product_limit'],'momo_code':code,'status':'pending','created':time.time()}
    payments.append(pay); save_db('shop_payments.json',payments)
    if package_id in ('basic','business','premium') and shop:
        shops2=load_db('shops.json',[]) or []
        for s in shops2:
            if str(s.get('owner_email','')).lower()==email:
                s[package_id+'_status']='pending_approval'
        save_db('shops.json',shops2)
    return jsonify({'success':True,'message':'Payment submitted. Admin will verify and activate your shop.','payment':pay})

@shop_packages_bp.route('/api/shop-packages/start-trial',methods=['POST'])
def start_trial():
    email=my_email()
    if not email: return jsonify({'success':False,'message':'Login first'}),401
    shops=load_db('shops.json',[]) or []
    shop=next((s for s in shops if str(s.get('owner_email','')).lower()==email),None)
    if not shop: return jsonify({'success':False,'message':'Shop not found'}),404
    if shop.get('trial_used'): return jsonify({'success':False,'message':'Free trial already used. Choose a paid package.'}),400
    if shop.get('subscription_status')=='active' and float(shop.get('subscription_expiry') or 0)>time.time(): return jsonify({'success':False,'message':'You already have an active package.'}),400
    shop['package']='trial'; shop['subscription_status']='active'; shop['subscription_expiry']=int(time.time())+14*24*60*60; shop['product_limit_custom']=20; shop['trial_used']=True
    save_db('shops.json',shops)
    return jsonify({'success':True,'message':'🎉 14-day free trial started! 20 products.'})

def is_admin():
    admins=[x.strip().lower() for x in os.environ.get('ADMIN_EMAIL','').split(',') if x.strip()]
    return bool(session.get('is_admin')) or my_email() in admins

@shop_packages_bp.route('/api/shop-packages/admin/payments')
def admin_payments():
    if not is_admin(): return jsonify({'success':False,'message':'Admin only'}),403
    pays=load_db('shop_payments.json',[]) or []
    return jsonify({'success':True,'payments':sorted(pays,key=lambda x:x.get('created',0),reverse=True)})

@shop_packages_bp.route('/api/shop-packages/admin/decide',methods=['POST'])
def admin_decide():
    if not is_admin(): return jsonify({'success':False,'message':'Admin only'}),403
    d=request.get_json() or {}; pid=d.get('id'); action=d.get('action')
    pays=load_db('shop_payments.json',[]) or []
    pay=next((p for p in pays if str(p.get('id'))==str(pid)),None)
    if not pay: return jsonify({'success':False,'message':'Payment not found'}),404
    if pay.get('status')!='pending': return jsonify({'success':False,'message':'Already '+str(pay.get('status'))}),400
    if action=='reject':
        pay['status']='rejected'; save_db('shop_payments.json',pays)
        shops=load_db('shops.json',[]) or []
        for s in shops:
            if str(s.get('owner_email','')).lower()==str(pay.get('email','')).lower():
                s[pay['package']+'_status']='rejected'
        save_db('shops.json',shops)
        return jsonify({'success':True,'message':'Rejected'})
    if action!='approve': return jsonify({'success':False,'message':'Bad action'}),400
    shops=load_db('shops.json',[]) or []
    shop=next((s for s in shops if str(s.get('owner_email','')).lower()==str(pay.get('email','')).lower()),None)
    if not shop: return jsonify({'success':False,'message':'Shop not found for '+str(pay.get('email'))}),404
    now=int(time.time()); old=int(float(shop.get('subscription_expiry') or 0))
    same_package=str(shop.get('package') or '').lower()==str(pay['package']).lower()
    base=old if (old>now and same_package) else now
    shop['package']=pay['package']; shop['subscription_status']='active'
    shop['subscription_expiry']=base+int(pay.get('days',30))*24*60*60
    shop['product_limit_custom']=int(pay.get('product_limit',0))
    for _p in ('basic','business','premium'):
        shop[_p+'_status']='approved' if pay['package']==_p else 'locked'
        shop[_p+'_approved']=pay['package']==_p
        shop[_p+'_expiry']=shop['subscription_expiry']*1000 if pay['package']==_p else 0
    save_db('shops.json',shops)
    pay['status']='approved'; pay['approved_at']=now; save_db('shop_payments.json',pays)
    return jsonify({'success':True,'message':'Approved: '+str(shop.get('business_name') or shop.get('name','shop'))+' now '+pay['package']})

@shop_packages_bp.route('/admin/shop-payments')
def admin_payments_page():
    return Response(ADMIN_HTML,mimetype='text/html')

ADMIN_HTML="""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Shop Payments</title>
<style>body{font-family:Arial;background:#f8fafc;margin:0;padding:14px}.card{background:#fff;border-radius:14px;padding:14px;margin:12px auto;max-width:700px;border:2px solid #eee}button{padding:11px 16px;border:none;border-radius:10px;font-weight:900;cursor:pointer}.ok{background:#00aa00;color:#fff}.no{background:#eee;color:#c00}</style></head>
<body><h2 style="text-align:center">💰 Shop Package Payments</h2><div id="list">Loading...</div>
<script>
async function load(){let r=await fetch('/api/shop-packages/admin/payments');let d=await r.json();
if(!d.success){document.getElementById('list').innerHTML='<p style="text-align:center;font-weight:900">'+d.message+' — login as admin first</p>';return;}
document.getElementById('list').innerHTML=d.payments.length?d.payments.map(p=>`<div class="card"><b>${p.shop_slug||p.email}</b> • ${p.package} • UGX ${Number(p.amount).toLocaleString()}<br>📧 ${p.email}<br>📱 ${p.phone||'-'}<br>🧾 MoMo: <b>${p.momo_code}</b><br>Status: <b>${p.status}</b> • ${new Date(p.created*1000).toLocaleString()}<br><br>${p.status=='pending'?`<button class="ok" onclick="decide(${p.id},'approve')">✅ Approve</button> <button class="no" onclick="decide(${p.id},'reject')">❌ Reject</button>`:''}</div>`).join(''):'<p style="text-align:center">No payments yet</p>';}
async function decide(id,action){if(!confirm(action+' this payment?'))return;
let r=await fetch('/api/shop-packages/admin/decide',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:id,action:action})});
let d=await r.json();alert(d.message);load();}
load();
</script></body></html>"""

@shop_packages_bp.route('/shop-packages')
def packages_page():
    return Response(PAGE_HTML,mimetype='text/html')

PAGE_HTML="""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Shop Packages - Sannlas</title>
<style>body{font-family:Arial;background:#f8fafc;margin:0;padding-bottom:30px}.top{background:#000;color:#FFCC02;padding:14px;display:flex;justify-content:space-between}.top a{color:#FFCC02;text-decoration:none;font-weight:900}h1{text-align:center;margin:20px 10px 4px}.sub{text-align:center;color:#666;margin:0 16px 16px}.grid{display:grid;grid-template-columns:1fr;gap:14px;padding:14px;max-width:1100px;margin:auto}@media(min-width:700px){.grid{grid-template-columns:1fr 1fr}}@media(min-width:1000px){.grid{grid-template-columns:repeat(4,1fr)}}.card{background:#fff;border-radius:18px;padding:18px;border:2px solid #eee;position:relative}.card.rec{border-color:#FFCC02;box-shadow:0 8px 24px rgba(0,0,0,.12)}.badge{position:absolute;top:-11px;right:14px;background:#FFCC02;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:900}.price{font-size:26px;font-weight:900;margin:10px 0}.card li{margin:7px 0;color:#444}.btn{width:100%;padding:13px;border:none;border-radius:12px;background:#000;color:#FFCC02;font-weight:900;cursor:pointer}.box{background:#fff;margin:14px auto;max-width:520px;padding:18px;border-radius:18px;border:2px solid #FFCC02;display:none}.box input{width:100%;padding:12px;margin:7px 0;border:1px solid #ddd;border-radius:10px;box-sizing:border-box}</style></head>
<body><div class="top"><a id="myShopTop" href="/my-shop">← My Shop</a><b>SANNLAS</b><a href="/">Home</a></div>
<h1>CHOOSE YOUR SHOP PACKAGE</h1><p class="sub">Choose the right package and grow your business with Sannlas.</p>
<div id="myPkg" style="text-align:center;font-weight:900"></div><div style="text-align:center;margin:12px"><button id="trialBtn" onclick="startTrial()" style="background:#00aa00;color:#fff;border:none;padding:14px 22px;border-radius:14px;font-weight:900;cursor:pointer">🎁 Start 14-Day Free Trial - 20 Products</button></div><div class="grid" id="grid">Loading...</div>
<div class="box" id="payBox"><h3 id="payTitle"></h3><p>Send MoMo to: <b id="momoNum"></b></p><p>Amount: <b id="payAmount"></b></p>
<input id="payPhone" placeholder="Your MoMo phone number"><input id="payCode" placeholder="Enter MoMo transaction code">
<button class="btn" onclick="submitPay()">✅ Submit Payment</button><p id="payMsg" style="text-align:center;font-weight:900"></p></div>
<script>
let pkgs=[],selected=null,me={};try{me=JSON.parse(localStorage.getItem('sannlas_user')||'{}')}catch(e){}
async function load(){let r=await fetch('/api/shop-packages');let d=await r.json();pkgs=d.packages;window._momo=d.momo_number;
document.getElementById('grid').innerHTML=pkgs.map(p=>`<div id="pkg-${p.id}" class="card ${p.recommended?'rec':''}" style="${p.id=='basic'?'border:3px solid #0066ff;background:linear-gradient(180deg,#dbeafe,#fff 55%)':p.id=='business'?'border:3px solid #7c3aed;background:linear-gradient(180deg,#ede9fe,#fff 55%)':p.id=='premium'?'border:3px solid #b45309;background:linear-gradient(180deg,#fef3c7,#fff 55%);box-shadow:0 8px 24px rgba(180,83,9,.25)':p.id=='enterprise'?'border:3px solid #111827;background:linear-gradient(180deg,#e5e7eb,#fff 55%)':''}">${p.recommended?'<span class="badge">⭐ RECOMMENDED</span>':''}<h2 style="${p.id=='basic'?'color:#003db3':p.id=='business'?'color:#4c1d95':p.id=='premium'?'color:#92400e':p.id=='enterprise'?'color:#111827':''}">${p.id=='basic'?'⭐ ':p.id=='business'?'💼 ':p.id=='premium'?'👑 ':p.id=='enterprise'?'🏢 ':''}${p.name}</h2><div class="price">${p.custom?'Custom':'UGX '+Number(p.price).toLocaleString()+'<small>/month</small>'}</div><b>${p.custom?'Custom products':p.product_limit+' products'}</b><ul>${p.features.map(f=>'<li>✅ '+f+'</li>').join('')}</ul><button id="pkgbtn-${p.id}" class="btn" style="${p.id=='basic'?'background:linear-gradient(100deg,#003db3,#38bdf8);color:#fff':p.id=='business'?'background:linear-gradient(100deg,#4c1d95,#db2777);color:#fff':p.id=='premium'?'background:linear-gradient(100deg,#000,#b45309);color:#FFCC02':p.id=='enterprise'?'background:#111827;color:#fff':''}" onclick="selectPkg('${p.id}')">${p.custom?'🔜 Coming Soon':'Select Package'}</button></div>`).join('');
if(me.email){let m=await fetch('/api/shop-packages/my?email='+encodeURIComponent(me.email)).then(r=>r.json()).catch(()=>null);
if(m&&m.success){window._my=m;let _c=document.getElementById('pkg-'+m.package),_b=document.getElementById('pkgbtn-'+m.package);
if(_c&&m.status=='active'){_c.style.border='3px solid #00aa00';_c.insertAdjacentHTML('afterbegin','<span class="badge" style="background:#00aa00;color:#fff">✅ YOUR CURRENT PACKAGE</span>');_b.innerText='✅ Current Package - Open Shop';_b.onclick=()=>location.href=(m.package=='basic'?'/shop-basic/':m.package=='business'?'/shop-business/':'/shop-premium/')+m.shop_slug;}
document.getElementById('myShopTop').href=(m.package=='basic'?'/shop-basic/':m.package=='business'?'/shop-business/':m.package=='premium'?'/shop-premium/':'/shop/')+m.shop_slug;
let exp=m.expiry?new Date(m.expiry*1000).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'}):'—';
document.getElementById('myPkg').innerHTML='🏪 Your Shop: '+m.business_name+' • '+m.used+'/'+m.limit+' products • Current: '+m.package_name+' • '+m.status+' • Expires: '+exp;
if(m.trial_used||m.status=='active')document.getElementById('trialBtn').style.display='none';
let cur=document.createElement('div');cur.className='card';cur.style.borderColor='#00aa00';
cur.innerHTML=`<span class="badge" style="background:#00aa00;color:#fff">✅ YOUR CURRENT SHOP</span><h2>${m.business_name}</h2><div class="price">${m.package=='free'?'FREE':m.package=='trial'?'🎁 TRIAL':'ACTIVE'}</div><b>${m.used}/${m.limit} products used</b><ul><li>✅ Package: ${m.package_name}</li><li>📅 Expires: ${exp} (${Math.max(0,Math.ceil((m.expiry-Date.now()/1000)/86400))} days left)</li><li>✅ Products preserved</li><li>⬆️ Upgrade for more products</li></ul><button class="btn" onclick="location.href=(m.package=='basic'?'/shop-basic/':m.package=='business'?'/shop-business/':m.package=='premium'?'/shop-premium/':'/shop/')+m.shop_slug">Open My Shop</button>`;
document.getElementById('grid').prepend(cur);
}}}
function selectPkg(id){selected=pkgs.find(p=>p.id===id);if(window._my && !selected.custom && selected.product_limit < window._my.used){alert('You have '+window._my.used+' products. '+selected.name+' allows '+selected.product_limit+'. Choose a bigger package Boss.');return;}if(selected.custom){alert('🏢 Enterprise Shop\n\n🔜 Coming Soon!\n\nCustom product limit, dedicated support and account manager are on the way.');return;}
if(!me.email){alert('Login first Boss');location.href='/?login=1&next=/shop-packages';return;}
document.getElementById('payBox').style.display='block';document.getElementById('payTitle').innerText=selected.name;
document.getElementById('momoNum').innerText=window._momo||'Ask admin';document.getElementById('payAmount').innerText='UGX '+Number(selected.price).toLocaleString();
document.getElementById('payPhone').value=me.phone||'';document.getElementById('payBox').scrollIntoView({behavior:'smooth'});}
async function submitPay(){let code=document.getElementById('payCode').value.trim();if(!code){alert('Enter MoMo code');return;}
try{let r=await fetch('/api/shop-packages/submit-payment',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:me.email,phone:document.getElementById('payPhone').value,package:selected.id,momo_code:code})});
let d=await r.json();document.getElementById('payMsg').innerText=d.message||'Done';alert(d.message||'Done');}catch(e){alert('Submit failed: '+e.message);}}
async function startTrial(){if(!me.email){alert('Login first Boss');return;}try{let r=await fetch('/api/shop-packages/start-trial',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});let d=await r.json();alert(d.message);if(d.success)location.reload();}catch(e){alert('Failed: '+e.message);}}
load();
</script></body></html>"""
