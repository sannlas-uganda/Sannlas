from flask import Blueprint, request, jsonify, render_template_string
import os, json, time, random
from datetime import datetime

manufacturers_bp = Blueprint('manufacturers_bp', __name__)

# ===== NEON DB STANDALONE =====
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

def get_factories(): return load_db('manufacturers.json', [])
def save_factories(d): save_db('manufacturers.json', d)
def get_requests(): return load_db('manufacture_requests.json', [])
def save_requests(d): save_db('manufacture_requests.json', d)

# ===== API: ADD FACTORY =====
@manufacturers_bp.route('/api/manufacturers/add', methods=['POST'])
def add_factory():
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').lower().strip()
        name = data.get('name') or data.get('factory_name') or ''
        category = data.get('category') or data.get('cat') or 'Custom'
        location = data.get('location') or data.get('loc') or ''
        capacity = data.get('capacity') or data.get('cap') or ''
        min_order = data.get('min_order') or data.get('min') or ''
        price = data.get('price') or data.get('price_per_pc') or 0
        phone = data.get('phone') or data.get('factory_phone') or ''

        if not name:
            return jsonify({"success": False, "message": "Factory name required"}), 400

        factories = get_factories()
        factory = {
            "id": f"FACT-{random.randint(10000,99999)}",
            "owner_email": email,
            "name": name,
            "factory_name": name,
            "category": category,
            "cat": category,
            "location": location,
            "loc": location,
            "capacity": capacity,
            "min_order": min_order,
            "price": price,
            "price_per_pc": price,
            "phone": phone,
            "factory_phone": phone,
            "status": "VERIFIED",
            "verified": True,
            "created_at": datetime.now().isoformat(),
            "timestamp": int(time.time())
        }
        factories.append(factory)
        save_factories(factories)
        return jsonify({"success": True, "factory": factory})
    except Exception as e:
        import traceback; traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500

# ===== API: MY FACTORIES =====
@manufacturers_bp.route('/api/manufacturers/my', methods=['GET'])
def my_factories():
    email = request.args.get('email','').lower().strip()
    factories = get_factories()
    if email:
        factories = [f for f in factories if f.get('owner_email','').lower()==email]
    factories.sort(key=lambda x: x.get('timestamp',0), reverse=True)
    return jsonify({"factories": factories, "count": len(factories), "success": True})

# ===== API: SEARCH FACTORIES (BUYER) =====
@manufacturers_bp.route('/api/manufacturers/search', methods=['GET'])
def search_factories():
    q = request.args.get('q','').lower()
    cat = request.args.get('category','').lower()
    district = request.args.get('district','').lower()

    factories = get_factories()
    filtered = factories

    if cat and cat!='all':
        filtered = [f for f in filtered if cat in f.get('category','').lower() or cat in f.get('cat','').lower()]
    if q:
        filtered = [f for f in filtered if q in f.get('name','').lower() or q in f.get('category','').lower() or q in f.get('location','').lower()]
    if district:
        filtered = [f for f in filtered if district in f.get('location','').lower() or district in f.get('loc','').lower()]

    filtered.sort(key=lambda x: x.get('timestamp',0), reverse=True)
    return jsonify({"factories": filtered[:50], "count": len(filtered), "success": True})

# ===== API: BUYER REQUEST MANUFACTURING =====
@manufacturers_bp.route('/api/manufacturers/request', methods=['POST'])
def request_manufacture():
    try:
        data = request.get_json() or {}
        need = data.get('need') or data.get('product') or ''
        qty = data.get('qty') or data.get('quantity') or ''
        budget = data.get('budget') or ''
        district = data.get('district') or ''
        phone = data.get('phone') or ''
        email = (data.get('email') or '').lower()
        category = data.get('category') or ''

        if not need or not phone:
            return jsonify({"success": False, "message": "Product and Phone required"}), 400

        requests = get_requests()
        req = {
            "id": f"REQ-{random.randint(100000,999999)}",
            "buyer_email": email,
            "product": need,
            "need": need,
            "quantity": qty,
            "qty": qty,
            "budget": budget,
            "district": district,
            "phone": phone,
            "category": category,
            "status": "OPEN",
            "created_at": datetime.now().isoformat(),
            "timestamp": int(time.time())
        }
        requests.append(req)
        save_requests(requests)
        return jsonify({"success": True, "request": req})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

# ===== API: DELETE FACTORY =====
@manufacturers_bp.route('/api/manufacturers/delete/<fid>', methods=['POST','DELETE'])
def delete_factory(fid):
    factories = get_factories()
    new_fact = [f for f in factories if f.get('id')!=fid]
    save_factories(new_fact)
    return jsonify({"success": True})

# ===== PHASE 1: DIRECTORY =====
import re, secrets
CATEGORIES=['Food & Beverages','Textiles & Clothing','Furniture & Wood Products','Construction Materials','Plastics & Packaging','Electronics & Electrical Products','Agriculture & Agricultural Processing','Cosmetics & Beauty Products','Automotive & Vehicle Parts','Pharmaceuticals & Medical Products','Paper & Printing','Metal & Machinery','Chemicals & Cleaning Products','Leather Products','Industrial Equipment','Building & Hardware Products','Mining & Mineral Processing','Other Manufacturing']
def slugify(s):
    s=re.sub(r'[^a-z0-9]+','-',(s or '').lower()).strip('-')
    return s or 'manufacturer'
def norm_factory(f):
    f=dict(f)
    f.setdefault('slug',slugify(f.get('name','')))
    f.setdefault('categories',[f.get('category','Other Manufacturing')])
    f.setdefault('country','Uganda'); f.setdefault('district',f.get('location',''))
    f.setdefault('description',''); f.setdefault('logo',''); f.setdefault('photos',[])
    f.setdefault('capabilities',[]); f.setdefault('featured',False)
    if f.get('status')=='VERIFIED': f['status']='approved'; f['verified']=True
    f.setdefault('status','approved')
    return f
def public_factory(f):
    f=norm_factory(f)
    for k in ['documents','owner_email','payments','plan_expiry']: f.pop(k,None)
    return f
def admin_ok(pwd):
    return pwd and secrets.compare_digest(str(pwd),os.environ.get('ADMIN_PASSWORD',''))

@manufacturers_bp.route('/api/manufacturers/home')
def manufacturers_home():
    fs=[norm_factory(f) for f in get_factories()]
    approved=[f for f in fs if f.get('status')=='approved']
    return jsonify({'success':True,'categories':CATEGORIES,
      'stats':{'total':len(approved),'verified':len([f for f in approved if f.get('verified')]),
      'categories':len(CATEGORIES),'products':sum(len(f.get('products',[])) for f in approved),
      'countries':len(set(f.get('country','Uganda') for f in approved))},
      'featured':[public_factory(f) for f in approved if f.get('featured')][:8],
      'recent':[public_factory(f) for f in sorted(approved,key=lambda x:x.get('timestamp',0),reverse=True)][:8]})

@manufacturers_bp.route('/api/manufacturers/register',methods=['POST'])
def register_manufacturer():
    d=request.get_json() or {}
    if not d.get('name') or not d.get('email') or not d.get('phone'):
        return jsonify({'success':False,'message':'Company name, email and phone required'}),400
    if not d.get('terms'):
        return jsonify({'success':False,'message':'Accept terms and declaration'}),400
    if not valid_uploads(d.get('photos')) or not valid_uploads(d.get('documents'),5):
        return jsonify({'success':False,'message':'Upload too large or invalid'}),400
    fs=get_factories()
    if any((f.get('owner_email','').lower()==d['email'].lower() and slugify(f.get('name',''))==slugify(d['name'])) for f in fs):
        return jsonify({'success':False,'message':'This factory already registered'}),400
    ref='SANN-MFG-'+secrets.token_hex(3).upper()
    slug=slugify(d['name']); base=slug; n=2
    while any(norm_factory(f).get('slug')==slug for f in fs): slug=f'{base}-{n}'; n+=1
    factory={'id':'FACT-'+secrets.token_hex(4).upper(),'reference':ref,'slug':slug,
      'owner_email':d['email'].lower().strip(),'name':d['name'],'factory_name':d['name'],
      'reg_number':d.get('reg_number',''),'year':d.get('year',''),'description':d.get('description',''),
      'logo':d.get('logo',''),'email':d.get('business_email') or d['email'],'phone':d['phone'],
      'alt_phone':d.get('alt_phone',''),'website':d.get('website',''),'socials':d.get('socials',''),
      'country':d.get('country','Uganda'),'region':d.get('region',''),'district':d.get('district',''),
      'city':d.get('city',''),'location':d.get('district') or d.get('city',''),'address':d.get('address',''),
      'gps':d.get('gps',''),'photos':d.get('photos',[])[:6],
      'category':(d.get('categories') or ['Other Manufacturing'])[0],'categories':d.get('categories') or [],
      'products_made':d.get('products_made',''),'raw_materials':d.get('raw_materials',''),
      'processes':d.get('processes',''),'capacity':d.get('capacity',''),'employees':d.get('employees',''),
      'equipment':d.get('equipment',''),'technology':d.get('technology',''),'products':[],
      'capabilities':d.get('capabilities',[]),'status':'pending','verified':False,'featured':False,
      'created_at':datetime.now().isoformat(),'timestamp':int(time.time())}
    fs.append(factory); save_factories(fs)
    docs=load_db('manufacturer_documents.json',[])
    docs.append({'factory_id':factory['id'],'reference':ref,'documents':d.get('documents',[])[:5],'time':time.time()})
    save_db('manufacturer_documents.json',docs)
    return jsonify({'success':True,'reference':ref,'message':'Registration submitted, awaiting verification'})

@manufacturers_bp.route('/api/manufacturers/profile/<slug>')
def manufacturer_profile_api(slug):
    for f in get_factories():
        f=norm_factory(f)
        if f.get('slug')==slug and f.get('status')=='approved':
            fs=get_factories()
            for x in fs:
                if x.get('id')==f.get('id'):
                    x['profile_views']=x.get('profile_views',0)+1
                    x['product_views']=x.get('product_views',0)+len(x.get('products',[]))
            save_factories(fs)
            return jsonify({'success':True,'factory':public_factory(f)})
    return jsonify({'success':False,'message':'Manufacturer not found'}),404

@manufacturers_bp.route('/api/manufacturers/admin/list',methods=['POST'])
def manufacturers_admin_list():
    d=request.get_json() or {}
    if not admin_ok(d.get('password')): return jsonify({'success':False,'message':'Wrong admin password'}),401
    return jsonify({'success':True,'factories':[norm_factory(f) for f in get_factories()]})

@manufacturers_bp.route('/api/manufacturers/admin/action',methods=['POST'])
def manufacturers_admin_action():
    d=request.get_json() or {}
    if not admin_ok(d.get('password')): return jsonify({'success':False,'message':'Wrong admin password'}),401
    fs=get_factories(); action=d.get('action')
    for f in fs:
        if f.get('id')==d.get('id'):
            if action=='approve': f['status']='approved'; f['verified']=True
            elif action=='reject': f['status']='rejected'; f['verified']=False
            elif action=='suspend': f['status']='suspended'
            elif action=='restore': f['status']='approved'
            elif action=='feature': f['featured']=not f.get('featured',False)
            elif action=='unverify': f['verified']=False
            elif action=='delete': fs.remove(f)
            break
    save_factories(fs)
    return jsonify({'success':True})

# ===== PHASE 2: DASHBOARD & PRODUCTS =====
def owner_factory(email,fid=None):
    email=(email or '').lower().strip()
    for f in get_factories():
        if f.get('owner_email','').lower()==email and (not fid or f.get('id')==fid):
            return f
    return None

@manufacturers_bp.route('/api/manufacturers/dashboard',methods=['POST'])
def manufacturer_dashboard():
    d=request.get_json() or {}
    f=owner_factory(d.get('email'))
    if not f: return jsonify({'success':False,'message':'No factory for this email. Register first.'}),404
    return jsonify({'success':True,'factory':norm_factory(f),'categories':CATEGORIES})

@manufacturers_bp.route('/api/manufacturers/update',methods=['POST'])
def manufacturer_update():
    d=request.get_json() or {}
    fs=get_factories()
    for f in fs:
        if f.get('id')==d.get('id') and f.get('owner_email','').lower()==(d.get('email') or '').lower():
            for k in ['name','description','phone','alt_phone','website','socials','country','region','district','city','address','gps','products_made','raw_materials','processes','capacity','employees','equipment','technology','year','marketplace_url','reels_url','transport_url']:
                if k in d: f[k]=d[k]
            if d.get('logo'): f['logo']=d['logo']
            if d.get('photos'): f['photos']=(f.get('photos',[])+d['photos'])[:12]
            if d.get('categories'): f['categories']=d['categories']; f['category']=d['categories'][0]
            if 'capabilities' in d: f['capabilities']=d['capabilities']
            f['location']=f.get('district') or f.get('city','')
            save_factories(fs)
            return jsonify({'success':True,'factory':norm_factory(f)})
    return jsonify({'success':False,'message':'Owner check failed'}),403

@manufacturers_bp.route('/api/manufacturers/product/save',methods=['POST'])
def manufacturer_product_save():
    d=request.get_json() or {}
    if not d.get('name'): return jsonify({'success':False,'message':'Product name required'}),400
    fs=get_factories()
    for f in fs:
        if f.get('id')==d.get('factory_id') and f.get('owner_email','').lower()==(d.get('email') or '').lower():
            products=f.get('products',[])
            plan=factory_plan(f)
            if not d.get('id') and len(products)>=plan['product_limit']:
                return jsonify({'success':False,'message':f"Product limit reached ({plan['product_limit']}). Upgrade plan."}),403
            product={'id':d.get('id') or 'MPROD-'+secrets.token_hex(4).upper(),
              'name':d['name'],'images':d.get('images',[])[:5],'description':d.get('description',''),
              'category':d.get('category',''),'specs':d.get('specs',''),'sizes':d.get('sizes',''),
              'variations':d.get('variations',''),'moq':d.get('moq',''),'wholesale':d.get('wholesale',''),
              'retail':d.get('retail',''),'availability':d.get('availability','Available'),
              'customisation':bool(d.get('customisation')),'timestamp':int(time.time())}
            products=[p for p in products if p.get('id')!=product['id']]
            products.insert(0,product); f['products']=products
            save_factories(fs)
            return jsonify({'success':True,'product':product})
    return jsonify({'success':False,'message':'Owner check failed'}),403

@manufacturers_bp.route('/api/manufacturers/product/delete',methods=['POST'])
def manufacturer_product_delete():
    d=request.get_json() or {}; fs=get_factories()
    for f in fs:
        if f.get('id')==d.get('factory_id') and f.get('owner_email','').lower()==(d.get('email') or '').lower():
            f['products']=[p for p in f.get('products',[]) if p.get('id')!=d.get('id')]
            save_factories(fs); return jsonify({'success':True})
    return jsonify({'success':False,'message':'Owner check failed'}),403

# ===== PHASE 3: ENQUIRIES & QUOTATIONS =====
def get_enquiries(): return load_db('manufacturer_enquiries.json',[])
def save_enquiries(d): save_db('manufacturer_enquiries.json',d)

@manufacturers_bp.route('/api/manufacturers/enquiry',methods=['POST'])
def manufacturer_enquiry():
    d=request.get_json() or {}
    if not d.get('factory_id') or not d.get('name') or not d.get('phone') or not d.get('product'):
        return jsonify({'success':False,'message':'Name, phone and product required'}),400
    factory=next((norm_factory(f) for f in get_factories() if f.get('id')==d['factory_id'] and norm_factory(f).get('status')=='approved'),None)
    if not factory: return jsonify({'success':False,'message':'Manufacturer not found'}),404
    enq={'id':'ENQ-'+secrets.token_hex(4).upper(),'factory_id':factory['id'],'factory_name':factory['name'],
      'owner_email':factory.get('owner_email',''),'type':d.get('type','Quotation'),
      'name':d['name'],'company':d.get('company',''),'email':(d.get('email') or '').lower(),
      'phone':d['phone'],'product':d['product'],'quantity':d.get('quantity',''),
      'message':d.get('message',''),'attachment':d.get('attachment',''),
      'status':'New','quotation':None,'created_at':datetime.now().isoformat(),'timestamp':int(time.time())}
    enqs=get_enquiries(); enqs.insert(0,enq); save_enquiries(enqs)
    return jsonify({'success':True,'id':enq['id'],'message':'Enquiry sent to manufacturer'})

@manufacturers_bp.route('/api/manufacturers/enquiries/my',methods=['POST'])
def manufacturer_enquiries_my():
    d=request.get_json() or {}; email=(d.get('email') or '').lower()
    mine=[e for e in get_enquiries() if e.get('owner_email','').lower()==email]
    return jsonify({'success':True,'enquiries':mine,
      'pending':len([e for e in mine if e.get('status') in ('New','Viewed')])})

@manufacturers_bp.route('/api/manufacturers/enquiry/status',methods=['POST'])
def manufacturer_enquiry_status():
    d=request.get_json() or {}; email=(d.get('email') or '').lower()
    if d.get('status') not in ('New','Viewed','Responded','Quotation Sent','Negotiation','Completed','Closed'):
        return jsonify({'success':False,'message':'Invalid status'}),400
    enqs=get_enquiries()
    for e in enqs:
        if e.get('id')==d.get('id') and e.get('owner_email','').lower()==email:
            e['status']=d['status']; save_enquiries(enqs); return jsonify({'success':True})
    return jsonify({'success':False,'message':'Owner check failed'}),403

@manufacturers_bp.route('/api/manufacturers/quotation/send',methods=['POST'])
def manufacturer_quotation_send():
    d=request.get_json() or {}; email=(d.get('email') or '').lower()
    if not d.get('price'): return jsonify({'success':False,'message':'Quotation price required'}),400
    enqs=get_enquiries()
    for e in enqs:
        if e.get('id')==d.get('id') and e.get('owner_email','').lower()==email:
            e['quotation']={'price':d['price'],'unit':d.get('unit',''),'moq':d.get('moq',''),
              'delivery_time':d.get('delivery_time',''),'terms':d.get('terms',''),
              'message':d.get('message',''),'sent_at':datetime.now().isoformat()}
            e['status']='Quotation Sent'; save_enquiries(enqs)
            return jsonify({'success':True,'enquiry':e})
    return jsonify({'success':False,'message':'Owner check failed'}),403

@manufacturers_bp.route('/api/manufacturers/enquiry/view',methods=['POST'])
def manufacturer_enquiry_view():
    d=request.get_json() or {}
    for e in get_enquiries():
        if e.get('id')==(d.get('id') or '').upper() and (e.get('phone')==d.get('phone') or e.get('email')==(d.get('email') or '').lower()):
            safe=dict(e); safe.pop('owner_email',None)
            return jsonify({'success':True,'enquiry':safe})
    return jsonify({'success':False,'message':'Enquiry not found. Check ID and phone.'}),404

# ===== PHASE 4: REQUEST A MANUFACTURER =====
@manufacturers_bp.route('/api/manufacturers/request/create',methods=['POST'])
def manufacturer_request_create():
    d=request.get_json() or {}
    if not d.get('product') or not d.get('name') or not d.get('phone'):
        return jsonify({'success':False,'message':'Product, name and phone required'}),400
    req={'id':'MREQ-'+secrets.token_hex(4).upper(),'product':d['product'],'need':d['product'],
      'description':d.get('description',''),'quantity':d.get('quantity',''),'qty':d.get('quantity',''),
      'specs':d.get('specs',''),'category':d.get('category',''),'location':d.get('location',''),
      'district':d.get('location',''),'budget':d.get('budget',''),'delivery_date':d.get('delivery_date',''),
      'name':d['name'],'phone':d['phone'],'email':(d.get('email') or '').lower(),
      'images':d.get('images',[])[:4],'status':'OPEN','quotations':[],'chosen_factory_id':'',
      'created_at':datetime.now().isoformat(),'timestamp':int(time.time())}
    reqs=get_requests(); reqs.insert(0,req); save_requests(reqs)
    return jsonify({'success':True,'id':req['id'],'message':'Request posted to manufacturers'})

def request_matches(req,factory):
    f=norm_factory(factory)
    if f.get('status')!='approved': return False
    cat=(req.get('category') or '').lower()
    if cat and cat in [c.lower() for c in f.get('categories',[])]: return True
    text=(f.get('products_made','')+' '+f.get('description','')+' '+' '.join([p.get('name','') for p in f.get('products',[])])).lower()
    words=[w for w in re.split(r'\W+',(req.get('product') or '').lower()) if len(w)>3]
    if any(w in text for w in words): return True
    loc=(req.get('location') or '').lower()
    return bool(loc and loc in (f.get('district','')+' '+f.get('city','')).lower() and not cat)

@manufacturers_bp.route('/api/manufacturers/requests/matching',methods=['POST'])
def manufacturer_requests_matching():
    d=request.get_json() or {}; f=owner_factory(d.get('email'))
    if not f: return jsonify({'success':False,'message':'No factory for this email'}),404
    mine=[r for r in get_requests() if r.get('status')=='OPEN' and request_matches(r,f)]
    return jsonify({'success':True,'requests':mine})

@manufacturers_bp.route('/api/manufacturers/request/quote',methods=['POST'])
def manufacturer_request_quote():
    d=request.get_json() or {}; f=owner_factory(d.get('email'))
    if not f or not d.get('price'): return jsonify({'success':False,'message':'Factory and price required'}),400
    reqs=get_requests()
    for r in reqs:
        if r.get('id')==d.get('request_id') and r.get('status')=='OPEN':
            r.setdefault('quotations',[])
            r['quotations']=[q for q in r['quotations'] if q.get('factory_id')!=f.get('id')]
            r['quotations'].append({'factory_id':f['id'],'factory_name':f.get('name'),
              'slug':norm_factory(f).get('slug'),'phone':f.get('phone'),'price':d['price'],
              'unit':d.get('unit',''),'delivery_time':d.get('delivery_time',''),
              'message':d.get('message',''),'timestamp':int(time.time())})
            save_requests(reqs); return jsonify({'success':True})
    return jsonify({'success':False,'message':'Request not open'}),404

@manufacturers_bp.route('/api/manufacturers/request/view',methods=['POST'])
def manufacturer_request_view():
    d=request.get_json() or {}
    for r in get_requests():
        if r.get('id')==(d.get('id') or '').upper() and (r.get('phone')==d.get('phone') or r.get('email')==(d.get('email') or '').lower()):
            return jsonify({'success':True,'request':r})
    return jsonify({'success':False,'message':'Request not found. Check ID and phone.'}),404

@manufacturers_bp.route('/api/manufacturers/request/choose',methods=['POST'])
def manufacturer_request_choose():
    d=request.get_json() or {}; reqs=get_requests()
    for r in reqs:
        if r.get('id')==(d.get('id') or '').upper() and r.get('phone')==d.get('phone'):
            r['chosen_factory_id']=d.get('factory_id'); r['status']='CHOSEN'
            save_requests(reqs); return jsonify({'success':True})
    return jsonify({'success':False,'message':'Request not found'}),404

@manufacturers_bp.route('/api/manufacturers/requests/admin',methods=['POST'])
def manufacturer_requests_admin():
    d=request.get_json() or {}
    if not admin_ok(d.get('password')): return jsonify({'success':False,'message':'Wrong admin password'}),401
    if d.get('action') and d.get('id'):
        reqs=get_requests()
        for r in reqs:
            if r.get('id')==d['id']:
                if d['action']=='close': r['status']='CLOSED'
                elif d['action']=='open': r['status']='OPEN'
                elif d['action']=='delete': reqs.remove(r)
                break
        save_requests(reqs)
    return jsonify({'success':True,'requests':get_requests()})

# ===== PHASE 5: SUBSCRIPTIONS & ANALYTICS =====
DEFAULT_PLANS=[
 {'id':'free','name':'Free','price':0,'days':3650,'product_limit':3,'photo_limit':6,'featured':False,'analytics':False},
 {'id':'business','name':'Business','price':50000,'days':30,'product_limit':20,'photo_limit':20,'featured':False,'analytics':True},
 {'id':'enterprise','name':'Enterprise','price':150000,'days':30,'product_limit':999,'photo_limit':50,'featured':True,'analytics':True}]
def get_plans(): return load_db('manufacturer_plans.json',DEFAULT_PLANS)
def factory_plan(f):
    plan_id=f.get('plan','free')
    if f.get('plan_expiry') and f['plan_expiry']<int(time.time()): plan_id='free'
    return next((p for p in get_plans() if p['id']==plan_id),DEFAULT_PLANS[0])

@manufacturers_bp.route('/api/manufacturers/plans')
def manufacturer_plans():
    return jsonify({'success':True,'plans':get_plans()})

@manufacturers_bp.route('/api/manufacturers/plans/admin',methods=['POST'])
def manufacturer_plans_admin():
    d=request.get_json() or {}
    if not admin_ok(d.get('password')): return jsonify({'success':False,'message':'Wrong admin password'}),401
    if d.get('plans'): save_db('manufacturer_plans.json',d['plans'])
    return jsonify({'success':True,'plans':get_plans()})

@manufacturers_bp.route('/api/manufacturers/subscription/upgrade',methods=['POST'])
def manufacturer_subscription_upgrade():
    d=request.get_json() or {}; fs=get_factories()
    plan=next((p for p in get_plans() if p['id']==d.get('plan')),None)
    if not plan: return jsonify({'success':False,'message':'Invalid plan'}),400
    for f in fs:
        if f.get('owner_email','').lower()==(d.get('email') or '').lower():
            payment={'id':'PAY-'+secrets.token_hex(4).upper(),'plan':plan['id'],'amount':plan['price'],
              'method':d.get('method','Mobile Money'),'reference':d.get('reference',''),
              'status':'pending','timestamp':int(time.time())}
            f.setdefault('payments',[]).insert(0,payment)
            save_factories(fs)
            return jsonify({'success':True,'payment':payment,'message':'Payment submitted, awaiting admin approval'})
    return jsonify({'success':False,'message':'No factory for this email'}),404

@manufacturers_bp.route('/api/manufacturers/subscription/admin',methods=['POST'])
def manufacturer_subscription_admin():
    d=request.get_json() or {}
    if not admin_ok(d.get('password')): return jsonify({'success':False,'message':'Wrong admin password'}),401
    fs=get_factories()
    for f in fs:
        if f.get('id')==d.get('factory_id'):
            for p in f.get('payments',[]):
                if p.get('id')==d.get('payment_id'):
                    if d.get('action')=='approve':
                        plan=next((x for x in get_plans() if x['id']==p['plan']),DEFAULT_PLANS[0])
                        p['status']='approved'; f['plan']=plan['id']
                        f['plan_expiry']=int(time.time())+plan['days']*86400
                        if plan.get('featured'): f['featured']=True
                    elif d.get('action')=='reject': p['status']='rejected'
            save_factories(fs); return jsonify({'success':True})
    return jsonify({'success':False,'message':'Factory not found'}),404

@manufacturers_bp.route('/api/manufacturers/analytics',methods=['POST'])
def manufacturer_analytics():
    d=request.get_json() or {}; f=owner_factory(d.get('email'))
    if not f: return jsonify({'success':False,'message':'No factory for this email'}),404
    email=f.get('owner_email','').lower()
    enqs=[e for e in get_enquiries() if e.get('owner_email','').lower()==email]
    quotes=len([e for e in enqs if e.get('quotation')])
    req_quotes=sum(1 for r in get_requests() for q in r.get('quotations',[]) if q.get('factory_id')==f.get('id'))
    chosen=len([r for r in get_requests() if r.get('chosen_factory_id')==f.get('id')])
    views=f.get('profile_views',0)
    return jsonify({'success':True,'plan':factory_plan(f),'plan_expiry':f.get('plan_expiry',0),
      'payments':f.get('payments',[]),
      'analytics':{'profile_views':views,'product_views':f.get('product_views',0),
      'products':len(f.get('products',[])),'enquiries':len(enqs),'quotations_sent':quotes,
      'request_quotations':req_quotes,'chosen':chosen,
      'conversion':round((quotes/len(enqs)*100) if enqs else 0,1),
      'view_to_enquiry':round((len(enqs)/views*100) if views else 0,1)}})

# ===== PHASE 6+7: ECOSYSTEM, ADMIN, SECURITY =====
def get_log(): return load_db('manufacturer_activity.json',[])
def log_activity(action,detail=''):
    try:
        logs=get_log(); logs.insert(0,{'action':action,'detail':str(detail)[:200],'time':int(time.time())})
        save_db('manufacturer_activity.json',logs[:300])
    except: pass
def valid_uploads(items,max_mb=3):
    for x in items or []:
        data=x.get('data','') if isinstance(x,dict) else x
        if data and (len(data)>max_mb*1400000 or not str(data).startswith('data:')): return False
    return True

@manufacturers_bp.route('/api/manufacturers/ai',methods=['POST'])
def manufacturers_ai():
    d=request.get_json() or {}; q=(d.get('question') or '').lower()
    words=[w for w in re.split(r'\W+',q) if len(w)>2]
    matches=[]
    for f in get_factories():
        f=norm_factory(f)
        if f.get('status')!='approved': continue
        text=json.dumps(public_factory(f)).lower()
        score=sum(1 for w in words if w in text)
        if score: matches.append((score,public_factory(f)))
    matches=[m[1] for m in sorted(matches,key=lambda x:-x[0])[:5]]
    if not matches:
        return jsonify({'success':True,'answer':'No approved manufacturer found for that yet. Post a Request a Manufacturer and factories will quote you.','matches':[]})
    lines=[f"• {m['name']} ({m.get('district','')}) - {', '.join(m.get('categories',[]))} - Products: {m.get('products_made','')} - {m.get('phone','')} - /manufacturers/profile/{m.get('slug')}" for m in matches]
    return jsonify({'success':True,'answer':'Approved manufacturers matching:\n'+'\n'.join(lines),'matches':matches})

@manufacturers_bp.route('/api/manufacturers/admin/reports',methods=['POST'])
def manufacturers_admin_reports():
    d=request.get_json() or {}
    if not admin_ok(d.get('password')): return jsonify({'success':False,'message':'Wrong admin password'}),401
    if d.get('action')=='delete_enquiry':
        save_enquiries([e for e in get_enquiries() if e.get('id')!=d.get('id')]); log_activity('delete_enquiry',d.get('id'))
    if d.get('action')=='delete_product':
        fs=get_factories()
        for f in fs: f['products']=[p for p in f.get('products',[]) if p.get('id')!=d.get('id')]
        save_factories(fs); log_activity('delete_product',d.get('id'))
    fs=[norm_factory(f) for f in get_factories()]
    cats={}
    for f in fs:
        for c in f.get('categories',[]): cats[c]=cats.get(c,0)+1
    products=[{'factory':f['name'],'id':p.get('id'),'name':p.get('name')} for f in fs for p in f.get('products',[])]
    return jsonify({'success':True,'reports':{
      'factories':len(fs),'approved':len([f for f in fs if f['status']=='approved']),
      'pending':len([f for f in fs if f['status']=='pending']),'products':len(products),
      'enquiries':len(get_enquiries()),'requests':len(get_requests()),
      'payments':sum(len(f.get('payments',[])) for f in fs),
      'revenue':sum(p.get('amount',0) for f in fs for p in f.get('payments',[]) if p.get('status')=='approved')},
      'categories':cats,'products_list':products,'enquiries':get_enquiries()[:50],'activity':get_log()[:50]})

# ===== PAGE ROUTE =====
@manufacturers_bp.route('/manufacturers')
@manufacturers_bp.route('/manufacturers/explore')
@manufacturers_bp.route('/manufacturers/ai')
@manufacturers_bp.route('/manufacturers/register')
@manufacturers_bp.route('/manufacturers/admin')
@manufacturers_bp.route('/manufacturers/dashboard')
@manufacturers_bp.route('/manufacturer/dashboard')
@manufacturers_bp.route('/manufacturers/enquiry')
@manufacturers_bp.route('/manufacturers/request')
@manufacturers_bp.route('/manufacturers/category/<slug>')
@manufacturers_bp.route('/manufacturers/profile/<slug>')
def manufacturers_page(slug=None):
    return render_template_string(MANUFACTURERS_HTML)

MANUFACTURERS_HTML = r"""<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Manufacturers - Sannlas</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#f4f4f4;color:#111}
.top{background:#000;color:#FFCC02;padding:15px;display:flex;justify-content:space-between;position:sticky;top:0;z-index:9}
.top a{color:#FFCC02;text-decoration:none;font-weight:900}.hero{background:#000;color:#fff;text-align:center;padding:42px 16px}
.hero h1{color:#FFCC02;margin:0 0 10px}.btn{display:inline-block;background:#FFCC02;color:#000;padding:12px 16px;border-radius:22px;font-weight:900;text-decoration:none;border:none;margin:5px;cursor:pointer}
.btn.dark{background:#111;color:#FFCC02}.wrap{max-width:1050px;margin:auto;padding:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:13px}
.card,.section{background:#fff;border-radius:16px;padding:18px;box-shadow:0 3px 14px rgba(0,0,0,.07);margin:12px 0}
.card img,.logo{width:70px;height:70px;object-fit:cover;border-radius:14px;background:#eee}
input,select,textarea{width:100%;padding:12px;border:1.5px solid #ddd;border-radius:11px;margin:6px 0 12px}
label{font-weight:800;font-size:13px}.tag{background:#FFCC02;padding:3px 9px;border-radius:12px;font-size:11px;font-weight:900}
.stat{text-align:center}.stat b{font-size:26px;display:block}.check{display:block;font-weight:400}
.check input{width:auto}.card img.photo,.photo{width:100%;height:180px;object-fit:cover;border-radius:14px}
</style></head><body>
<header class="top"><a href="/">◆ SANNLAS</a><span>🏭 MANUFACTURERS</span><a href="/">HOME</a></header>
<div id="app"><p style="text-align:center;padding:40px">Loading...</p></div>
<script>
let DATA=null,path=location.pathname;
function esc(s){return String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function card(f){return `<div class="card">${f.logo?`<img src="${f.logo}">`:'<div class="logo" style="display:flex;align-items:center;justify-content:center;font-size:32px">🏭</div>'}
<h3>${esc(f.name)} ${f.verified?'✅':''}</h3><p>📍 ${esc(f.district||f.location)}, ${esc(f.country||'Uganda')}</p>
<p><span class="tag">${esc((f.categories||[f.category])[0]||'')}</span></p><p>${esc((f.description||'').slice(0,110))}</p>
<a class="btn dark" href="/manufacturers/profile/${f.slug}">View Profile</a></div>`}
async function home(){
 DATA=await (await fetch('/api/manufacturers/home')).json();let s=DATA.stats;
 document.getElementById('app').innerHTML=`
 <section class="hero"><h1>DISCOVER MANUFACTURERS.<br>CONNECT WITH PRODUCERS.</h1>
 <p>Find factories, manufacturing companies and locally produced products.</p>
 <a class="btn" href="/manufacturers/explore">Explore Manufacturers</a>
 <a class="btn" href="/manufacturers/register">Register Your Factory</a>
 <a class="btn" href="/manufacturers/request">Request a Manufacturer</a>
 <p><b>Discover. Connect. Manufacture. Grow.</b></p></section>
 <main class="wrap"><div class="grid">
 ${[['Manufacturers',s.total],['Verified',s.verified],['Categories',s.categories],['Products',s.products],['Countries',s.countries]].map(x=>`<div class="card stat"><b>${x[1]}</b>${x[0]}</div>`).join('')}
 </div><h2>⭐ Featured Manufacturers</h2><div class="grid">${DATA.featured.map(card).join('')||'<p>None yet</p>'}</div>
 <h2>🏭 Manufacturing Categories</h2><div class="grid">${DATA.categories.map(c=>`<a class="card" style="text-decoration:none;color:#111" href="/manufacturers/explore?category=${encodeURIComponent(c)}"><h3>${c}</h3></a>`).join('')}</div>
 <h2>🆕 Recently Registered</h2><div class="grid">${DATA.recent.map(card).join('')||'<p>None yet</p>'}</div>
 <section class="section" style="background:#000;color:#fff;text-align:center"><h2 style="color:#FFCC02">DO YOU OWN OR OPERATE A FACTORY?</h2>
 <p>Register and connect with customers and business partners.</p><a class="btn" href="/manufacturers/register">REGISTER YOUR FACTORY</a></section></main>`;
}
async function explore(){
 DATA=await (await fetch('/api/manufacturers/home')).json();
 let r=await (await fetch('/api/manufacturers/search')).json();let all=r.factories||[];
 let qcat=new URLSearchParams(location.search).get('category')||'';
 document.getElementById('app').innerHTML=`<main class="wrap"><h1>Explore Manufacturers</h1>
 <input id="q" placeholder="Search name, product, district..." oninput="draw()">
 <select id="cat" onchange="draw()"><option value="">All Categories</option>${DATA.categories.map(c=>`<option ${c==qcat?'selected':''}>${c}</option>`).join('')}</select>
 <select id="filter" onchange="draw()"><option value="">All</option><option value="verified">Verified</option>
 <option value="bulk">Bulk Suppliers</option><option value="export">Exporters</option>
 <option value="private-label">Private-Label</option><option value="custom">Custom Manufacturers</option></select>
 <div id="list" class="grid"></div></main>`;
 window.ALL=all;draw();
}
function draw(){
 let q=document.getElementById('q').value.toLowerCase(),cat=document.getElementById('cat').value,fil=document.getElementById('filter').value;
 let list=ALL.filter(f=>(!q||JSON.stringify(f).toLowerCase().includes(q))&&(!cat||(f.categories||[]).includes(cat)||f.category==cat)
 &&(!fil||(fil=='verified'?f.verified:(f.capabilities||[]).includes(fil))));
 document.getElementById('list').innerHTML=list.map(card).join('')||'<p>No manufacturers found</p>';
}
function file64(file){return new Promise(res=>{if(!file)return res('');let r=new FileReader();r.onload=()=>res(r.result);r.readAsDataURL(file)})}
async function registerPage(){
 DATA=await (await fetch('/api/manufacturers/home')).json();
 let caps=[['wholesale','Supply wholesalers'],['retail','Supply retailers'],['bulk','Accept bulk orders'],['on-order','Manufacture on order'],['export','Export internationally'],['distributors','Accept distributors'],['private-label','Private-label manufacturing'],['custom','Custom manufacturing'],['delivery','Provide delivery']];
 document.getElementById('app').innerHTML=`<main class="wrap"><h1>Register Your Factory</h1><form id="reg">
 <section class="section"><h2>1. Company Information</h2>
 <label>Company/Factory Name*</label><input name="name" required>
 <label>Registration Number</label><input name="reg_number"><label>Year Established</label><input name="year">
 <label>Description</label><textarea name="description"></textarea><label>Logo</label><input type="file" id="logo" accept="image/*">
 <label>Your Login Email*</label><input name="email" type="email" required><label>Business Email</label><input name="business_email">
 <label>Phone*</label><input name="phone" required><label>Alternative Phone</label><input name="alt_phone">
 <label>Website</label><input name="website"><label>Social Links</label><input name="socials"></section>
 <section class="section"><h2>2. Factory Location</h2>
 <label>Country</label><input name="country" value="Uganda"><label>Region</label><input name="region">
 <label>District</label><input name="district"><label>City/Town</label><input name="city">
 <label>Physical Address</label><input name="address"><label>GPS</label><input name="gps">
 <label>Factory Photos</label><input type="file" id="photos" accept="image/*" multiple></section>
 <section class="section"><h2>3. Manufacturing Information</h2><label>Categories*</label>
 ${DATA.categories.map(c=>`<label class="check"><input type="checkbox" class="catbox" value="${c}"> ${c}</label>`).join('')}
 <label>Products Manufactured</label><textarea name="products_made"></textarea>
 <label>Raw Materials</label><input name="raw_materials"><label>Processes</label><input name="processes">
 <label>Production Capacity</label><input name="capacity"><label>Employees</label><input name="employees">
 <label>Equipment</label><input name="equipment"><label>Technology</label><input name="technology"></section>
 <section class="section"><h2>4. Products</h2><p>Add products later in dashboard, Phase 2.</p></section>
 <section class="section"><h2>5. Business Operations</h2>
 ${caps.map(c=>`<label class="check"><input type="checkbox" class="capbox" value="${c[0]}"> ${c[1]}</label>`).join('')}</section>
 <section class="section"><h2>6. Documents & Verification</h2>
 <label>Certificates/Licences (private, PDF/image)</label><input type="file" id="docs" multiple>
 <label class="check"><input type="checkbox" id="terms" required> I accept Terms, Privacy and declare information is accurate*</label>
 <button class="btn" style="width:100%">SUBMIT REGISTRATION</button><p id="msg"></p></section></form></main>`;
 document.getElementById('reg').onsubmit=async e=>{e.preventDefault();
  let d=Object.fromEntries(new FormData(e.target).entries());
  d.categories=[...document.querySelectorAll('.catbox:checked')].map(x=>x.value);
  d.capabilities=[...document.querySelectorAll('.capbox:checked')].map(x=>x.value);
  d.terms=document.getElementById('terms').checked;
  d.logo=await file64(document.getElementById('logo').files[0]);
  d.photos=[];for(let f of [...document.getElementById('photos').files].slice(0,6))d.photos.push(await file64(f));
  d.documents=[];for(let f of [...document.getElementById('docs').files].slice(0,5))d.documents.push({name:f.name,data:await file64(f)});
  let r=await fetch('/api/manufacturers/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
  let res=await r.json();
  document.getElementById('msg').innerHTML=res.success?`<b>✅ SUBMITTED SUCCESSFULLY<br>Reference: ${res.reference}<br>Awaiting SANNLAS verification.</b>`:'❌ '+res.message;
 };
}
async function profile(){
 let slug=path.split('/').pop();
 let res=await (await fetch('/api/manufacturers/profile/'+slug)).json();
 if(!res.success){document.getElementById('app').innerHTML='<main class="wrap"><h1>Not found</h1></main>';return}
 let f=res.factory,wa=(f.phone||'').replace(/[^0-9]/g,'');
 document.getElementById('app').innerHTML=`<main class="wrap"><section class="section">
 ${f.logo?`<img class="logo" src="${f.logo}">`:'🏭'}<h1>${esc(f.name)} ${f.verified?'✅ Verified':''}</h1>
 <p>📍 ${esc(f.district||f.location)}, ${esc(f.country)} ${f.year?'• Since '+esc(f.year):''}</p>
 <p>${(f.categories||[]).map(c=>`<span class="tag">${esc(c)}</span>`).join(' ')}</p>
 <a class="btn" href="https://wa.me/${wa}">💬 Contact Manufacturer</a>
 <a class="btn dark" href="https://wa.me/${wa}?text=${encodeURIComponent('Hi '+f.name+', I need a quotation from Sannlas')}">Request Quotation</a>
 ${f.website?`<a class="btn dark" href="${esc(f.website)}">Visit Website</a>`:''}</section>
 <section class="section"><h2>📩 Send Enquiry</h2><form id="enqf">
 <label>Type</label><select name="type"><option>Quotation</option><option>Contact</option><option>Bulk Supply</option></select>
 <label>Your Name*</label><input name="name" required><label>Company</label><input name="company">
 <label>Email</label><input name="email" type="email"><label>Phone*</label><input name="phone" required>
 <label>Product Required*</label><input name="product" required><label>Quantity</label><input name="quantity">
 <label>Message</label><textarea name="message"></textarea>
 <label>Attachment</label><input type="file" id="enqfile">
 <button class="btn" style="width:100%">SEND ENQUIRY</button><p id="enqmsg"></p></form></section>
 <section class="section"><h2>About</h2><p>${esc(f.description)}</p><p><b>Products:</b> ${esc(f.products_made)}</p></section>
 <section class="section"><h2>Production Capabilities</h2><p>Capacity: ${esc(f.capacity)}</p><p>${(f.capabilities||[]).join(', ')}</p></section>
  <section class="section"><h2>Manufactured Products</h2><div class="grid">
 ${(f.products||[]).map(p=>`<div class="card">${p.images&&p.images[0]?`<img class="photo" src="${p.images[0]}">`:''}
 <h3>${esc(p.name)}</h3><p>${esc(p.description)}</p>
 <p><b>MOQ:</b> ${esc(p.moq)}<br><b>Wholesale:</b> ${esc(p.wholesale)}<br><b>Retail:</b> ${esc(p.retail)}</p>
 <p>${esc(p.sizes)} ${esc(p.variations)}<br>${esc(p.availability)} ${p.customisation?'• Customisation ✅':''}</p>
 <a class="btn" href="https://wa.me/${wa}?text=${encodeURIComponent('Hi '+f.name+', I need '+p.name+' from Sannlas')}">Enquire</a></div>`).join('')||'<p>No products yet</p>'}
 </div></section>
 <section class="section"><h2>Factory Gallery</h2><div class="grid">${(f.photos||[]).map(p=>`<img class="photo" src="${p}">`).join('')||'No photos'}</div></section>
 <section class="section"><h2>Contact</h2><p>📞 ${esc(f.phone)}<br>📧 ${esc(f.email)}<br>📍 ${esc(f.address||f.district)}</p></section></main>`;
  document.getElementById('enqf').onsubmit=async e=>{e.preventDefault();
  let d=Object.fromEntries(new FormData(e.target).entries());d.factory_id=f.id;
  d.attachment=await file64(document.getElementById('enqfile').files[0]);
  let r=await (await fetch('/api/manufacturers/enquiry',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})).json();
  document.getElementById('enqmsg').innerHTML=r.success?`✅ Sent! Enquiry ID: <b>${r.id}</b><br><a href="/manufacturers/enquiry">Track quotation here</a>`:'❌ '+r.message;};
}
async function adminPage(){
 document.getElementById('app').innerHTML=`<main class="wrap"><h1>Manufacturers Admin</h1>
 <input type="password" id="pwd" placeholder="Admin password"> <button class="btn" onclick="loadAdmin()">Open</button><div id="list"></div><h2>Manufacturing Requests</h2><div id="reqlist"></div><h2>Subscription Plans & Payments</h2><div id="planlist"></div><div id="paylist"></div></main>`;
}
async function loadAdmin(){
 let pwd=document.getElementById('pwd').value;
 let res=await (await fetch('/api/manufacturers/admin/list',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({password:pwd})})).json();
 if(!res.success)return alert(res.message);
 document.getElementById('list').innerHTML=res.factories.map(f=>`<div class="card"><h3>${esc(f.name)}</h3>
 <p>${esc(f.status)} ${f.verified?'✅':''} ${f.featured?'⭐':''} • ${esc(f.district||f.location)} • ${esc(f.reference||'')}</p>
 ${['approve','reject','suspend','restore','feature','unverify','delete'].map(a=>`<button class="btn dark" onclick="act('${f.id}','${a}')">${a}</button>`).join('')}</div>`).join('');
 loadAdminRequests();
 loadPlansAdmin(res.factories);
}
async function loadAdminRequests(){
 let res=await (await fetch('/api/manufacturers/requests/admin',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({password:document.getElementById('pwd').value})})).json();
 if(!res.success)return;
 document.getElementById('reqlist').innerHTML=(res.requests||[]).map(r=>`<div class="card">
 <h3>${esc(r.product)}</h3><p>${esc(r.id)} • ${esc(r.status)} • Qty ${esc(r.quantity)} • ${esc(r.location)}</p>
 <p>${esc(r.name)} 📞 ${esc(r.phone)} • Quotes: ${(r.quotations||[]).length}</p>
 ${['open','close','delete'].map(a=>`<button class="btn dark" onclick="reqAdmin('${r.id}','${a}')">${a}</button>`).join('')}</div>`).join('')||'<p>No requests</p>';
}
async function reqAdmin(id,action){
 await fetch('/api/manufacturers/requests/admin',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({password:document.getElementById('pwd').value,id:id,action:action})});loadAdminRequests();
}
async function act(id,action){
 if(action=='delete'&&!confirm('Delete?'))return;
 await fetch('/api/manufacturers/admin/action',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({password:document.getElementById('pwd').value,id:id,action:action})});loadAdmin();
}
let MY=null,MYEMAIL='';
async function dashboardPage(){
 let u={};try{u=JSON.parse(localStorage.getItem('sannlas_user')||localStorage.getItem('user')||'{}')}catch(e){}
 document.getElementById('app').innerHTML=`<main class="wrap"><h1>🏭 Manufacturer Dashboard</h1>
 <input id="demail" type="email" placeholder="Owner email used in registration" value="${esc(u.email||'')}">
 <button class="btn" onclick="loadDash()">Open Dashboard</button><div id="dash"></div></main>`;
 if(u.email)loadDash();
}
async function loadDash(){
 MYEMAIL=document.getElementById('demail').value.trim().toLowerCase();
 let res=await (await fetch('/api/manufacturers/dashboard',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:MYEMAIL})})).json();
 if(!res.success)return alert(res.message);
 MY=res.factory;let f=MY;
 let caps=[['wholesale','Wholesale'],['retail','Retail'],['bulk','Bulk'],['on-order','On order'],['export','Export'],['distributors','Distributors'],['private-label','Private-label'],['custom','Custom'],['delivery','Delivery']];
 document.getElementById('dash').innerHTML=`
 <section class="section"><h2>${esc(f.name)} ${f.verified?'✅':''}</h2>
 <p>Status: <b>${esc(f.status)}</b> • Products: ${(f.products||[]).length} • <a href="/manufacturers/profile/${f.slug}">View Profile</a></p></section>
 <section class="section"><h2>💎 Subscription & Analytics</h2><div id="subbox">Loading...</div></section>
 <section class="section"><h2>🎯 Matching Manufacturing Requests</h2><div id="matching">Loading...</div></section>
 <section class="section"><h2>📥 Enquiries Inbox</h2><div id="inbox">Loading...</div></section>
 <section class="section"><h2>Edit Profile</h2><form id="editf">
 ${['name','description','phone','alt_phone','website','socials','country','district','city','address','products_made','capacity','employees'].map(k=>`<label>${k}</label><input name="${k}" value="${esc(f[k]||'')}">`).join('')}
 <label>Categories</label>${res.categories.map(c=>`<label class="check"><input type="checkbox" class="dcat" value="${c}" ${(f.categories||[]).includes(c)?'checked':''}> ${c}</label>`).join('')}
 <label>Capabilities</label>${caps.map(c=>`<label class="check"><input type="checkbox" class="dcap" value="${c[0]}" ${(f.capabilities||[]).includes(c[0])?'checked':''}> ${c[1]}</label>`).join('')}
 <label>New Logo</label><input type="file" id="dlogo" accept="image/*">
 <label>Add Gallery Photos</label><input type="file" id="dphotos" accept="image/*" multiple>
 <button class="btn" style="width:100%">SAVE PROFILE</button></form></section>
 <section class="section"><h2>Add / Edit Product</h2><form id="prodf"><input type="hidden" name="id">
 ${['name','category','description','specs','sizes','variations','moq','wholesale','retail','availability'].map(k=>`<label>${k}</label><input name="${k}">`).join('')}
 <label>Product Images</label><input type="file" id="pimgs" accept="image/*" multiple>
 <label class="check"><input type="checkbox" id="pcustom"> Customisation available</label>
 <button class="btn" style="width:100%">SAVE PRODUCT</button></form></section>
 <section class="section"><h2>My Products</h2><div class="grid">
 ${(f.products||[]).map(p=>`<div class="card">${p.images&&p.images[0]?`<img class="photo" src="${p.images[0]}">`:''}
 <h3>${esc(p.name)}</h3><p>MOQ ${esc(p.moq)} • Wholesale ${esc(p.wholesale)}</p>
 <button class="btn dark" onclick='editProduct(${JSON.stringify(p).replace(/'/g,"&#39;")})'>✏️ Edit</button>
 <button class="btn dark" onclick="delProduct('${p.id}')">🗑️ Delete</button></div>`).join('')||'<p>No products yet</p>'}
 </div></section>`;
  loadInbox();
  loadMatching();
  loadSubscription();
  document.getElementById('editf').onsubmit=async e=>{e.preventDefault();
  let d=Object.fromEntries(new FormData(e.target).entries());d.id=MY.id;d.email=MYEMAIL;
  d.categories=[...document.querySelectorAll('.dcat:checked')].map(x=>x.value);
  d.capabilities=[...document.querySelectorAll('.dcap:checked')].map(x=>x.value);
  d.logo=await file64(document.getElementById('dlogo').files[0]);
  d.photos=[];for(let x of document.getElementById('dphotos').files)d.photos.push(await file64(x));
  let r=await (await fetch('/api/manufacturers/update',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})).json();
  alert(r.success?'✅ Profile saved':r.message);loadDash();};
 document.getElementById('prodf').onsubmit=async e=>{e.preventDefault();
  let d=Object.fromEntries(new FormData(e.target).entries());d.factory_id=MY.id;d.email=MYEMAIL;
  d.customisation=document.getElementById('pcustom').checked;d.images=[];
  for(let x of [...document.getElementById('pimgs').files].slice(0,5))d.images.push(await file64(x));
  if(!d.images.length&&d.id){let old=(MY.products||[]).find(p=>p.id==d.id);if(old)d.images=old.images||[]}
  let r=await (await fetch('/api/manufacturers/product/save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})).json();
  alert(r.success?'✅ Product saved':r.message);loadDash();};
}
function editProduct(p){
 let form=document.getElementById('prodf');
 Object.keys(p).forEach(k=>{if(form.elements[k])form.elements[k].value=p[k]||''});
 document.getElementById('pcustom').checked=!!p.customisation;
 form.scrollIntoView({behavior:'smooth'});
}
async function delProduct(id){
 if(!confirm('Delete product?'))return;
 await fetch('/api/manufacturers/product/delete',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({email:MYEMAIL,factory_id:MY.id,id:id})});loadDash();
}
async function loadInbox(){
 let res=await (await fetch('/api/manufacturers/enquiries/my',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:MYEMAIL})})).json();
 let list=res.enquiries||[];
 document.getElementById('inbox').innerHTML=list.map(e=>`<div class="card">
 <h3>${esc(e.type)}: ${esc(e.product)}</h3><p><b>${esc(e.id)}</b> • ${esc(e.status)}</p>
 <p>${esc(e.name)} ${esc(e.company)}<br>📞 ${esc(e.phone)} 📧 ${esc(e.email)}<br>Qty: ${esc(e.quantity)}<br>${esc(e.message)}</p>
 ${e.attachment?`<a href="${e.attachment}" download>📎 Attachment</a>`:''}
 ${e.quotation?`<p><b>Quotation:</b> ${esc(e.quotation.price)} ${esc(e.quotation.unit)}</p>`:''}
 <select id="st-${e.id}">${['New','Viewed','Responded','Quotation Sent','Negotiation','Completed','Closed'].map(s=>`<option ${s==e.status?'selected':''}>${s}</option>`).join('')}</select>
 <button class="btn dark" onclick="setStatus('${e.id}')">Update Status</button>
 <input id="qp-${e.id}" placeholder="Quotation price e.g. UGX 15,000">
 <input id="qu-${e.id}" placeholder="Unit e.g. per piece">
 <input id="qd-${e.id}" placeholder="Delivery time e.g. 7 days">
 <input id="qm-${e.id}" placeholder="Quotation message/terms">
 <button class="btn" onclick="sendQuote('${e.id}')">Send Quotation</button></div>`).join('')||'<p>No enquiries yet</p>';
}
async function setStatus(id){
 await fetch('/api/manufacturers/enquiry/status',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({email:MYEMAIL,id:id,status:document.getElementById('st-'+id).value})});loadInbox();
}
async function sendQuote(id){
 let r=await (await fetch('/api/manufacturers/quotation/send',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({email:MYEMAIL,id:id,price:document.getElementById('qp-'+id).value,
 unit:document.getElementById('qu-'+id).value,delivery_time:document.getElementById('qd-'+id).value,
 message:document.getElementById('qm-'+id).value})})).json();
 alert(r.success?'✅ Quotation sent':r.message);loadInbox();
}
function enquiryPage(){
 document.getElementById('app').innerHTML=`<main class="wrap"><h1>Track Enquiry / Quotation</h1>
 <input id="eid" placeholder="Enquiry ID e.g. ENQ-XXXX"><input id="ephone" placeholder="Your phone used">
 <button class="btn" onclick="trackEnquiry()">Track</button><div id="eresult"></div></main>`;
}
async function trackEnquiry(){
 let r=await (await fetch('/api/manufacturers/enquiry/view',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({id:document.getElementById('eid').value.trim(),phone:document.getElementById('ephone').value.trim()})})).json();
 if(!r.success)return alert(r.message);let e=r.enquiry;
 document.getElementById('eresult').innerHTML=`<section class="section"><h2>${esc(e.factory_name)}</h2>
 <p>Product: ${esc(e.product)}<br>Status: <b>${esc(e.status)}</b></p>
 ${e.quotation?`<h3>💰 Quotation: ${esc(e.quotation.price)} ${esc(e.quotation.unit)}</h3>
 <p>Delivery: ${esc(e.quotation.delivery_time)}<br>${esc(e.quotation.message)}</p>`:'<p>Waiting for quotation...</p>'}</section>`;
}
async function loadMatching(){
 let res=await (await fetch('/api/manufacturers/requests/matching',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:MYEMAIL})})).json();
 let list=res.requests||[];
 document.getElementById('matching').innerHTML=list.map(r=>`<div class="card">
 <h3>${esc(r.product)}</h3><p><b>${esc(r.id)}</b> • ${esc(r.category)} • Qty ${esc(r.quantity)}</p>
 <p>${esc(r.description)}<br>Specs: ${esc(r.specs)}<br>📍 ${esc(r.location)} • Budget: ${esc(r.budget)} • Needed: ${esc(r.delivery_date)}</p>
 ${(r.images||[]).map(i=>`<img class="photo" src="${i}">`).join('')}
 <input id="rq-p-${r.id}" placeholder="Your price e.g. UGX 12,000">
 <input id="rq-u-${r.id}" placeholder="Unit e.g. per bottle">
 <input id="rq-d-${r.id}" placeholder="Delivery time">
 <input id="rq-m-${r.id}" placeholder="Message">
 <button class="btn" onclick="quoteRequest('${r.id}')">Submit Quotation</button></div>`).join('')||'<p>No matching requests yet</p>';
}
async function quoteRequest(id){
 let r=await (await fetch('/api/manufacturers/request/quote',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({email:MYEMAIL,request_id:id,price:document.getElementById('rq-p-'+id).value,
 unit:document.getElementById('rq-u-'+id).value,delivery_time:document.getElementById('rq-d-'+id).value,
 message:document.getElementById('rq-m-'+id).value})})).json();
 alert(r.success?'✅ Quotation submitted':r.message);
}
async function requestPage(){
 DATA=await (await fetch('/api/manufacturers/home')).json();
 document.getElementById('app').innerHTML=`<main class="wrap"><h1>🎯 Request a Manufacturer</h1>
 <section class="section"><form id="reqf">
 <label>Product Required*</label><input name="product" required>
 <label>Description</label><textarea name="description"></textarea>
 <label>Quantity</label><input name="quantity"><label>Specifications</label><input name="specs">
 <label>Category</label><select name="category"><option value="">Any</option>${DATA.categories.map(c=>`<option>${c}</option>`).join('')}</select>
 <label>Preferred Location</label><input name="location"><label>Budget</label><input name="budget">
 <label>Required Delivery Date</label><input name="delivery_date" type="date">
 <label>Your Name*</label><input name="name" required><label>Phone*</label><input name="phone" required>
 <label>Email</label><input name="email" type="email">
 <label>Images</label><input type="file" id="reqimgs" accept="image/*" multiple>
 <button class="btn" style="width:100%">POST REQUEST</button><p id="reqmsg"></p></form></section>
 <section class="section"><h2>Track My Request & Quotations</h2>
 <input id="rid" placeholder="Request ID e.g. MREQ-XXXX"><input id="rphone" placeholder="Your phone">
 <button class="btn" onclick="trackRequest()">Track</button><div id="rresult"></div></section></main>`;
 document.getElementById('reqf').onsubmit=async e=>{e.preventDefault();
  let d=Object.fromEntries(new FormData(e.target).entries());d.images=[];
  for(let x of [...document.getElementById('reqimgs').files].slice(0,4))d.images.push(await file64(x));
  let r=await (await fetch('/api/manufacturers/request/create',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})).json();
  document.getElementById('reqmsg').innerHTML=r.success?`✅ Posted! Request ID: <b>${r.id}</b>`:'❌ '+r.message;};
}
async function trackRequest(){
 let id=document.getElementById('rid').value.trim(),phone=document.getElementById('rphone').value.trim();
 let r=await (await fetch('/api/manufacturers/request/view',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:id,phone:phone})})).json();
 if(!r.success)return alert(r.message);let q=r.request;
 document.getElementById('rresult').innerHTML=`<h3>${esc(q.product)} • ${esc(q.status)}</h3>`+
 ((q.quotations||[]).map(x=>`<div class="card"><h3>${esc(x.factory_name)} ${q.chosen_factory_id==x.factory_id?'✅ CHOSEN':''}</h3>
 <p><b>${esc(x.price)} ${esc(x.unit)}</b><br>Delivery: ${esc(x.delivery_time)}<br>${esc(x.message)}</p>
 <a class="btn" href="/manufacturers/profile/${x.slug}">View Factory</a>
 <a class="btn dark" href="https://wa.me/${(x.phone||'').replace(/[^0-9]/g,'')}">WhatsApp</a>
 <button class="btn" onclick="chooseQuote('${q.id}','${phone}','${x.factory_id}')">Choose This</button></div>`).join('')||'<p>Waiting for manufacturer quotations...</p>');
}
async function chooseQuote(id,phone,factory_id){
 await fetch('/api/manufacturers/request/choose',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({id:id,phone:phone,factory_id:factory_id})});trackRequest();
}
async function loadSubscription(){
 let r=await (await fetch('/api/manufacturers/analytics',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:MYEMAIL})})).json();
 if(!r.success){document.getElementById('subbox').innerHTML='❌ '+JSON.stringify(r);return}
 let plans=(await (await fetch('/api/manufacturers/plans')).json()).plans;let a=r.analytics;
 document.getElementById('subbox').innerHTML=`
 <p>Current: <b>${esc(r.plan.name)}</b> ${r.plan_expiry?'• Expires '+new Date(r.plan_expiry*1000).toLocaleDateString():''}
 • Product limit ${r.plan.product_limit}</p>
 <div class="grid">${[['Profile Views',a.profile_views],['Product Views',a.product_views],['Products',a.products],
 ['Enquiries',a.enquiries],['Quotations Sent',a.quotations_sent],['Request Quotes',a.request_quotations],
 ['Chosen',a.chosen],['Conversion %',a.conversion],['View→Enquiry %',a.view_to_enquiry]]
 .map(x=>`<div class="card stat"><b>${x[1]}</b>${x[0]}</div>`).join('')}</div>
 <h3>Upgrade</h3><div class="grid">${plans.map(p=>`<div class="card"><h3>${esc(p.name)}</h3>
 <p><b>UGX ${Number(p.price).toLocaleString()}</b> / ${p.days} days<br>${p.product_limit} products<br>${p.photo_limit} photos<br>
 Analytics ${p.analytics?'✅':'❌'} Featured ${p.featured?'✅':'❌'}</p>
 <button class="btn" onclick="upgradePlan('${p.id}')">Choose ${esc(p.name)}</button></div>`).join('')}</div>
 <input id="paymethod" placeholder="Payment method e.g. MTN MoMo">
 <input id="payref" placeholder="Payment reference / transaction ID">
 <h3>Payment History</h3>${(r.payments||[]).map(p=>`<p>${esc(p.id)} • ${esc(p.plan)} • UGX ${Number(p.amount).toLocaleString()} • <b>${esc(p.status)}</b> • ${esc(p.reference)}</p>`).join('')||'<p>No payments</p>'}`;
}
async function upgradePlan(plan){
 let r=await (await fetch('/api/manufacturers/subscription/upgrade',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({email:MYEMAIL,plan:plan,method:document.getElementById('paymethod').value,
 reference:document.getElementById('payref').value})})).json();
 alert(r.success?'✅ '+r.message:r.message);loadSubscription();
}
async function loadPlansAdmin(factories){
 let plans=(await (await fetch('/api/manufacturers/plans')).json()).plans;
 document.getElementById('planlist').innerHTML=plans.map((p,i)=>`<div class="card"><h3>${esc(p.name)}</h3>
 <label>Price UGX</label><input id="plan-price-${i}" type="number" value="${p.price}">
 <label>Days</label><input id="plan-days-${i}" type="number" value="${p.days}">
 <label>Product Limit</label><input id="plan-limit-${i}" type="number" value="${p.product_limit}">
 </div>`).join('')+`<button class="btn" onclick='savePlans(${JSON.stringify(plans)})'>Save Plans</button>`;
 let pays=[];
 (factories||[]).forEach(f=>(f.payments||[]).forEach(p=>pays.push({f:f,p:p})));
 document.getElementById('paylist').innerHTML='<h3>Payments</h3>'+(pays.map(x=>`<div class="card">
 <p><b>${esc(x.f.name)}</b> • ${esc(x.p.plan)} • UGX ${Number(x.p.amount).toLocaleString()} • ${esc(x.p.status)}<br>
 ${esc(x.p.method)} Ref: ${esc(x.p.reference)}</p>
 <button class="btn" onclick="payAdmin('${x.f.id}','${x.p.id}','approve')">Approve</button>
 <button class="btn dark" onclick="payAdmin('${x.f.id}','${x.p.id}','reject')">Reject</button></div>`).join('')||'<p>No payments</p>');
}
async function savePlans(plans){
 plans.forEach((p,i)=>{p.price=+document.getElementById('plan-price-'+i).value;
 p.days=+document.getElementById('plan-days-'+i).value;p.product_limit=+document.getElementById('plan-limit-'+i).value});
 await fetch('/api/manufacturers/plans/admin',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({password:document.getElementById('pwd').value,plans:plans})});alert('✅ Plans saved');
}
async function payAdmin(factory_id,payment_id,action){
 await fetch('/api/manufacturers/subscription/admin',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({password:document.getElementById('pwd').value,factory_id:factory_id,payment_id:payment_id,action:action})});
 loadAdmin();
}
if(path=='/manufacturers')home();
else if(path.includes('/explore')||path.includes('/category/'))explore();
else if(path.includes('/register'))registerPage();
else if(path.includes('/profile/'))profile();
else if(path.includes('/admin'))adminPage();
else if(path.includes('/dashboard'))dashboardPage();
else if(path.includes('/enquiry'))enquiryPage();
else if(path.includes('/request'))requestPage();
</script></body></html>"""
