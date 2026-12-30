from flask import Blueprint, request, jsonify, render_template
import random, time, os, json, re
from datetime import datetime
from collections import defaultdict

orders_bp = Blueprint('orders_bp', __name__)
import threading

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

def load_db(file, default):
    try:
        if DATABASE_URL:
            conn = get_conn()
            try:
                from psycopg.rows import dict_row
                cur = conn.cursor(row_factory=dict_row)
                if file == 'products.json':
                    cur.execute("SELECT data FROM products ORDER BY id ASC"); rows = cur.fetchall(); cur.close(); conn.close()
                    return [r['data'] if not isinstance(r['data'], str) else json.loads(r['data']) for r in rows]
                else:
                    cur.execute("SELECT data FROM kv_store WHERE key=%s", (file,)); row = cur.fetchone(); cur.close(); conn.close()
                    if not row: return default
                    d=row['data']; return d if not isinstance(d,str) else json.loads(d)
            except:
                import psycopg2.extras
                cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
                if file == 'products.json':
                    cur.execute("SELECT data FROM products ORDER BY id ASC"); rows = cur.fetchall(); cur.close(); conn.close()
                    return [r['data'] if not isinstance(r['data'],str) else json.loads(r['data']) for r in rows]
                else:
                    cur.execute("SELECT data FROM kv_store WHERE key=%s", (file,)); row = cur.fetchone(); cur.close(); conn.close()
                    if not row: return default
                    d=row['data']; return d if not isinstance(d,str) else json.loads(d)
        else:
            path=f'data/{file}'
            if os.path.exists(path):
                return json.load(open(path))
            return default
    except:
        return default

def save_db(file, data):
    if DATABASE_URL:
        try:
            conn = get_conn(); cur = conn.cursor()
            try:
                from psycopg.types.json import Jsonb
                if file == 'products.json':
                    cur.execute("DELETE FROM products")
                    for item in data: cur.execute("INSERT INTO products (data) VALUES (%s)", [Jsonb(item)])
                else:
                    cur.execute("INSERT INTO kv_store (key, data) VALUES (%s, %s) ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data", (file, Jsonb(data)))
            except ImportError:
                import json as js
                if file == 'products.json':
                    cur.execute("DELETE FROM products")
                    for item in data: cur.execute("INSERT INTO products (data) VALUES (%s)", [js.dumps(item)])
                else:
                    cur.execute("INSERT INTO kv_store (key, data) VALUES (%s, %s) ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data", (file, js.dumps(data)))
            conn.commit(); cur.close(); conn.close(); return
        except Exception as e: print("SAVE ERROR", e)
    os.makedirs('data', exist_ok=True)
    json.dump(data, open(f'data/{file}','w'), indent=2)

def get_orders(): return load_db('orders.json', [])
def save_orders(d): save_db('orders.json', d)
def gen_tracking(): return f"SN-{random.randint(100000, 999999)}"
def _apply_sold(o):
    if o.get('sold_applied'): return
    o['sold_applied'] = True
    try:
        conn = get_conn(); cur = conn.cursor()
        for it in (o.get('items') or []):
            pid = it.get('product_id') or it.get('id')
            qty = max(1, int(it.get('qty') or it.get('quantity') or 1))
            if pid:
                cur.execute("UPDATE products SET data = jsonb_set(jsonb_set(data, '{sold}', to_jsonb(COALESCE(NULLIF(data->>'sold','')::int,0)+%s)), '{stock}', to_jsonb(GREATEST(COALESCE(NULLIF(data->>'stock','')::int,0)-%s,0))) WHERE (data->>'id')=%s", (qty, qty, str(pid)))
        conn.commit(); cur.close(); conn.close()
    except Exception as e:
        print("apply sold fail", e)
def clean_slug(s): return re.sub(r'[^a-z0-9]+','-',str(s or '').lower()).strip('-') or 'shop'

# ===== FIND REAL SELLER FROM PRODUCT + SHOP =====
def find_seller(product_id, item):
    # 1. Item already has seller?
    for k in ['real_seller_email','seller_email','shop_email','owner_email','email']:
        v = (item.get(k) or '').strip().lower()
        if v and '@' in v: 
            shop_name = item.get('real_shop_name') or item.get('shop_name') or item.get('business') or 'Sannlas'
            return v, shop_name
    # 2. Lookup in products.json by ID
    pid = str(product_id or item.get('product_id') or item.get('id') or '').strip()
    if pid:
        for p in load_db('products.json', []):
            if not isinstance(p, dict): continue
            if str(p.get('id')) == pid or str(p.get('product_id')) == pid:
                em = (p.get('seller_email') or p.get('shop_email') or p.get('owner_email') or '').lower().strip()
                nm = p.get('business') or p.get('shop_name') or p.get('business_name') or 'Sannlas'
                # Enrich item with real product data - FIX UGX 0!
                if not item.get('name'): item['name'] = p.get('name') or p.get('title') or ''
                if not item.get('product_name'): item['product_name'] = p.get('name') or p.get('title') or ''
                if not item.get('price') or float(item.get('price') or 0)==0:
                    item['price'] = p.get('discount_price') or p.get('price') or 0
                if not item.get('image'): item['image'] = p.get('image') or ''
                if em: return em, nm
                # No email in product? Try shop_slug -> shops.json
                slug = p.get('shop_slug') or clean_slug(nm)
                for s in load_db('shops.json', []):
                    if clean_slug(s.get('shop_slug') or s.get('business_name')) == clean_slug(slug):
                        if s.get('owner_email'): return s['owner_email'].lower().strip(), s.get('business_name') or nm
                return "", nm
    # 3. Lookup by shop_slug in shops.json
    slug = item.get('shop_slug') or clean_slug(item.get('shop_name') or item.get('business'))
    if slug:
        for s in load_db('shops.json', []):
            if clean_slug(s.get('shop_slug') or s.get('business_name')) == clean_slug(slug):
                if s.get('owner_email'): return s['owner_email'].lower().strip(), s.get('business_name') or 'Sannlas'
    return "admin@sannlas.com", item.get('shop_name') or item.get('business') or 'Sannlas'

# ===== PAGE - FIX NOT FOUND =====
@orders_bp.route('/my-orders')
def my_orders_page():
    return render_template('my-orders.html')

# ===== CREATE ORDER - GOOD VERSION =====
@orders_bp.route('/api/orders/create', methods=['POST'])
@orders_bp.route('/api/orders/place', methods=['POST'])
def create_orders():
    try:
        data = request.get_json() or {}
        email = (data.get('email') or data.get('buyer_email') or '').lower().strip()
        buyer_name = data.get('buyer_name','').strip() or (data.get('buyer') or {}).get('name','').strip()
        buyer_phone = data.get('buyer_phone','').strip() or (data.get('buyer') or {}).get('phone','').strip()
        district = data.get('district','').strip() or (data.get('buyer') or {}).get('district','')
        address = data.get('address','').strip()
        if not buyer_name or not buyer_phone:
            b = data.get('buyer') or {}
            buyer_name = buyer_name or b.get('name','')
            buyer_phone = buyer_phone or b.get('phone','')
            email = email or b.get('email','').lower()
        if not buyer_name or not buyer_phone:
            return jsonify({"success": False, "message": "Name & Phone required"}), 400

        # --- GET ITEMS - FIX CART BUG ---
        direct = data.get('items') or []
        if direct:
            raw_items = direct
        else:
            raw_items = []
            carts = load_db('carts.json', [])
            for c in carts:
                if (c.get('email','').lower()==email) or (c.get('phone','')==buyer_phone):
                    # Cart can be {items:[...]} OR single item itself
                    if isinstance(c.get('items'), list):
                        raw_items.extend(c['items'])
                    elif c.get('product_id') or c.get('id'):
                        raw_items.append(c)
                    break
            # Also try cart from sannlas_cart: carts = [{email, items}] already handled
        if not raw_items:
            return jsonify({"success": False, "message": "Cart empty"}), 400

        # --- NORMALIZE + GROUP BY SELLER ---
        shops = defaultdict(list)
        for it in raw_items:
            if not isinstance(it, dict): continue
            # Normalize fields
            pid = str(it.get('product_id') or it.get('id') or '').strip()
            name = it.get('name') or it.get('title') or it.get('product_name') or ''
            price = float(it.get('price') or it.get('discount_price') or 0)
            qty = int(it.get('qty') or it.get('quantity') or 1)
            if qty < 1: qty = 1
            # If price 0, try lookup from products.json NOW
            if price == 0 and pid:
                for p in load_db('products.json', []):
                    if str(p.get('id')) == pid:
                        price = float(p.get('discount_price') or p.get('price') or 0)
                        if not name: name = p.get('name') or p.get('title') or ''
                        if not it.get('image'): it['image'] = p.get('image') or ''
                        break
            seller_email, shop_name = find_seller(pid, it)
            clean_item = {
                "product_id": pid,
                "id": pid,
                "name": name,
                "product_name": name,
                "title": name,
                "price": price,
                "qty": qty,
                "quantity": qty,
                "image": it.get('image') or it.get('product_image') or '',
                "shop_slug": it.get('shop_slug') or clean_slug(shop_name),
                "shop_name": shop_name,
                "seller_email": seller_email,
                "real_seller_email": seller_email,
                "real_shop_name": shop_name,
                "size": it.get('size',''),
                "color": it.get('color',''),
            }
            shops[seller_email].append(clean_item)

        orders = get_orders()
        created = []
        for seller_email, items in shops.items():
            tid = gen_tracking()
            while any(o.get('tracking_id')==tid for o in orders): tid = gen_tracking()
            total = sum(float(i['price'])*int(i['qty']) for i in items)
            order = {
                "order_id": tid, "tracking_id": tid, "id": tid,
                "buyer_email": email, "buyer_name": buyer_name, "buyer_phone": buyer_phone,
                "district": district, "address": address,
                "full_address": f"{district}, {address}",
                "seller_email": seller_email, "shop_email": seller_email, "shop_owner_email": seller_email,
                "shop_key": seller_email, "shop_name": items[0]['real_shop_name'],
                "items": items,
                "product_name": items[0]['name'], "name": items[0]['name'],
                "image": items[0]['image'], "product_image": items[0]['image'],
                "price": items[0]['price'], "qty": sum(i['qty'] for i in items), "quantity": sum(i['qty'] for i in items),
                "total": total, "amount": total,
                "status": "PENDING",
                "broker_agent_phone": data.get('broker_agent_phone') or data.get('ref') or request.args.get('ref') or request.cookies.get('ref_code') or '',
                "created_at": datetime.now().isoformat(), "timestamp": int(time.time()), "time": int(time.time()),
            }
            orders.append(order); created.append(order)
            # Notification for seller
            try:
                notifs = load_db('notifications.json', [])
                notifs.append({"id": f"NTF-{random.randint(100000,999999)}","recipient_email": seller_email,"type": "NEW_ORDER","title": f"🔥 NEW ORDER! {tid}","message": f"New: {items[0]['name']} - {buyer_name} {buyer_phone} UGX {total}","order_id": tid,"is_read": False,"created_at": datetime.now().isoformat(),"timestamp": int(time.time())})
                save_db('notifications.json', notifs[-500:])
            except: pass

        save_orders(orders)
                    # --- 🔔 USER-TO-USER: Buyer -> ONLY Seller ---
        try:
            from push import send_to_email
            for o in created:
                send_to_email(o.get('seller_email',''), f"🔔 NEW ORDER! {o['tracking_id']}", f"{o['items'][0]['name']} - {o['buyer_name']} UGX {o['total']}", url="/my-shop")
        except Exception as e:
            print("Push error:", e)
        # Clear cart
        if not direct:
            try:
                carts = load_db('carts.json', [])
                carts = [c for c in carts if not ((c.get('email','').lower()==email) or (c.get('phone','')==buyer_phone))]
                save_db('carts.json', carts)
            except: pass
        # Commission
        try:
            from sannlas_commission import split_and_record
            for o in created:
                split_and_record("broker_sale", o['total'], o.get('broker_agent_phone') or None, o.get('shop_email'), meta={"order_id": o['tracking_id']})
        except Exception as e: print("Commission", e)
        return jsonify({"success": True, "orders": created, "tracking_ids": [o['tracking_id'] for o in created]})
    except Exception as e:
        import traceback; traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500

# ===== BUYER - MY ORDERS =====
@orders_bp.route('/api/orders/my', methods=['GET'])
def my_orders_api():
    email = request.args.get('email','').lower().strip()
    phone = request.args.get('phone','').strip()
    orders = get_orders()
    my = [o for o in orders if (email and str(o.get('buyer_email','')).lower()==email) or (phone and str(o.get('buyer_phone',''))==phone)]
    my.sort(key=lambda x: x.get('timestamp',0), reverse=True)
    return jsonify({"orders": my[:50], "success": True})

# ===== SELLER - FOR SHOP PAGE /my-shop =====
@orders_bp.route('/api/orders/seller', methods=['GET'])
def seller_orders():
    shop_email = (request.args.get('shop_email','') or request.args.get('email','') or request.args.get('shop','')).lower().strip()
    slug = request.args.get('slug','').strip()
    orders = get_orders()
    if slug and not shop_email:
        for s in load_db('shops.json', []):
            if clean_slug(s.get('shop_slug') or s.get('business_name')) == clean_slug(slug):
                shop_email = (s.get('owner_email') or '').lower().strip()
                break
    filtered = []
    for o in orders:
        if not shop_email:
            filtered.append(o); continue
        if shop_email in [(o.get('seller_email','') or '').lower(), (o.get('shop_email','') or '').lower(), (o.get('shop_owner_email','') or '').lower(), (o.get('shop_key','') or '').lower()]:
            filtered.append(o); continue
        for it in o.get('items', []):
            if shop_email == (it.get('real_seller_email','') or it.get('seller_email','') or '').lower():
                filtered.append(o); break
    filtered.sort(key=lambda x: x.get('timestamp',0), reverse=True)
    return jsonify({"orders": filtered[:100], "count": len(filtered), "success": True})

# ===== SHOP OWNER DASHBOARD - FOR shops.py owner panel =====
@orders_bp.route('/api/shop-owner/dashboard')
def shop_owner_dashboard():
    email = (request.args.get('email','') or '').lower().strip()
    slug = request.args.get('slug','').strip()
    shop_email = email
    if slug:
        for s in load_db('shops.json', []):
            if clean_slug(s.get('shop_slug') or s.get('business_name')) == clean_slug(slug):
                shop_email = (s.get('owner_email') or email).lower().strip()
                break
    orders = get_orders()
    my = [o for o in orders if shop_email in [(o.get('seller_email','') or '').lower(), (o.get('shop_email','') or '').lower()]]
    # Flatten for shops.py panel - it expects list of single-item orders
    flat = []
    for o in my:
        for it in o.get('items', []) or [{}]:
            flat.append({
                "id": o.get('tracking_id'), "tracking_id": o.get('tracking_id'),
                "product_name": it.get('name') or o.get('product_name'), "name": it.get('name') or o.get('product_name'),
                "image": it.get('image') or o.get('image'), "product_image": it.get('image') or o.get('image'),
                "total": float(it.get('price',0))*int(it.get('qty',1)) if o.get('items') else o.get('total',0),
                "price": it.get('price', o.get('total',0)), "qty": it.get('qty',1), "quantity": it.get('qty',1),
                "status": o.get('status','PENDING'), "buyer_name": o.get('buyer_name'), "buyer_phone": o.get('buyer_phone'),
                "created_at": o.get('created_at'), "buyer_email": o.get('buyer_email'),
            })
    flat.sort(key=lambda x: x.get('created_at',''), reverse=True)
    products = [p for p in load_db('products.json', []) if (p.get('seller_email','').lower()==shop_email)]
    return jsonify({"success": True, "orders": flat, "stats": {"total_orders": len(my), "total_products": len(products), "total_earnings": sum(o.get('total',0) for o in my if str(o.get('status','')).upper()=='DELIVERED'), "total_views": sum(int(p.get('views',0) or 0) for p in products), "total_likes": sum(int(p.get('likes',0) or 0) for p in products)}})

@orders_bp.route('/api/shop-owner/update-order', methods=['POST'])
def shop_owner_update_order():
    data = request.get_json() or {}
    oid = str(data.get('id') or data.get('tracking_id') or '')
    status = (data.get('status') or '').upper()
    orders = get_orders()
    for o in orders:
        if str(o.get('tracking_id'))==oid or str(o.get('id'))==oid:
            old_status = str(o.get('status','')).upper()
            o['status']=status; o['updated_at']=datetime.now().isoformat()
            if status=='DELIVERED' and old_status!='DELIVERED': _apply_sold(o)
            save_orders(orders)
                        # --- 🔔 Seller -> ONLY Buyer ---
            try:
                from push import send_to_email
                send_to_email(o.get('buyer_email',''), f"📦 Order {status} - {o.get('tracking_id')}", f"Your order {o.get('items',[{}])[0].get('name','')} is now {status}", url="/my-orders")
            except: pass
            return jsonify({"success": True})
    return jsonify({"success": False, "message": "Order not found"}), 404

@orders_bp.route('/api/orders/track/<tracking_id>')
def track_order(tracking_id):
    o = next((x for x in get_orders() if str(x.get('tracking_id'))==str(tracking_id)), None)
    if not o: return jsonify({"success": False}), 404
    return jsonify({"success": True, "order": o})

@orders_bp.route('/api/orders/seller/<tracking_id>/status', methods=['POST'])
def update_status(tracking_id):
    data = request.get_json() or {}
    orders = get_orders()
    for o in orders:
        if str(o.get('tracking_id'))==str(tracking_id):
            old_status = str(o.get('status','')).upper()
            if data.get('status'): o['status']=data.get('status').upper()
            if o.get('status')=='DELIVERED' and old_status!='DELIVERED': _apply_sold(o)
            save_orders(orders)
            try:
                from push import send_to_email
                send_to_email(o.get('buyer_email',''), f"📦 Order {o.get('status')} - {o.get('tracking_id')}", f"Your order is now {o.get('status')}", url="/my-orders")
            except: pass
            return jsonify({"success": True})
    return jsonify({"success": False}), 404

@orders_bp.route('/api/notifications/seller/count')
def notif_count():
    email = (request.args.get('email','') or request.args.get('shop_email','')).lower().strip()
    notifs = load_db('notifications.json', [])
    unread = len([n for n in notifs if n.get('recipient_email','').lower()==email and not n.get('is_read')])
    return jsonify({"unread": unread, "count": unread})

@orders_bp.route('/api/notifications/mark-read', methods=['POST'])
def mark_read():
    data = request.get_json() or {}
    email = data.get('email','').lower()
    notifs = load_db('notifications.json', [])
    for n in notifs:
        if n.get('recipient_email','').lower()==email: n['is_read']=True
    save_db('notifications.json', notifs)
    return jsonify({"success": True})

@orders_bp.route('/api/notifications')
def get_notifications_list():
    email = (request.args.get('email') or '').lower().strip()
    if not email:
        return jsonify({"notifications": [], "unread": 0})
    notifs = load_db('notifications.json', [])
    mine = [n for n in notifs if str(n.get('recipient_email','')).lower() == email]
    mine.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
    unread = len([n for n in mine if not n.get('is_read')])
    return jsonify({"notifications": mine[:30], "unread": unread, "count": len(mine), "success": True})

@orders_bp.route('/track/<tracking_id>')
def track_page(tracking_id):
    return render_template('track.html', tracking_id=tracking_id)

@orders_bp.route('/api/shop/<slug>/overview')
def shop_overview(slug):
    shop={}
    for s in load_db('shops.json',[]):
        if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):
            shop=s;break
    email=(shop.get('owner_email') or shop.get('email') or '').lower().strip()
    orders=[]
    for o in get_orders():
        if email and email in [(o.get('seller_email') or '').lower(),(o.get('shop_email') or '').lower(),(o.get('shop_owner_email') or '').lower()]:
            orders.append(o)
        elif any(clean_slug(i.get('shop_slug') or i.get('shop_name'))==clean_slug(slug) for i in o.get('items',[])):
            orders.append(o)
    now=int(time.time())
    def cnt(days=None,sts=None):
        return len([o for o in orders if (not sts or str(o.get('status','')).upper() in sts) and (not days or now-int(o.get('timestamp') or 0)<=days*86400)])
    prods=[p for p in load_db('products.json',[]) if email and (p.get('seller_email') or p.get('owner_email') or '').lower()==email]
    units={}
    for o in orders:
        if str(o.get('status','')).upper()=='CANCELLED': continue
        for i in o.get('items',[]):
            k=str(i.get('product_id') or i.get('id') or i.get('name'))
            units[k]=units.get(k,0)+int(i.get('qty') or i.get('quantity') or 1)
    mo=None
    if units:
        pid=max(units,key=units.get)
        mo=next((dict(p,units_ordered=units[pid]) for p in prods if str(p.get('id'))==pid),{'name':pid,'units_ordered':units[pid]})
    notifs=[n for n in load_db('notifications.json',[]) if email and (n.get('recipient_email') or '').lower()==email]
    notifs.sort(key=lambda x:x.get('timestamp',0),reverse=True)
    acts=[{'description':f"🛒 Order {o.get('tracking_id')} - {o.get('status')} - {o.get('product_name','')}",'created_at':o.get('created_at')} for o in sorted(orders,key=lambda x:x.get('timestamp',0),reverse=True)[:10]]
    return jsonify({
      'orders':{'total':len(orders),'pending':cnt(sts=['PENDING','NEW','CONFIRMED','PACKED']),'completed':cnt(sts=['DELIVERED']),'today':cnt(1),'week':cnt(7),'month':cnt(30)},
      'enquiries':{'total':0,'unread':0,'replied':0},
      'product_views':sum(int(p.get('views') or 0) for p in prods),
      'shop_views':shop.get('views') or shop.get('total_views'),
      'most_ordered':mo,
      'subscription':shop,
      'activities':acts,
      'notifications':[{'title':n.get('title'),'description':n.get('message'),'created_at':n.get('created_at')} for n in notifs if not n.get('is_read')][:10]
    })

def _shop_email(slug):
    for s in load_db('shops.json',[]):
        if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):
            return (s.get('owner_email') or s.get('email') or '').lower().strip(),s
    return '',{}

@orders_bp.route('/api/shop/<slug>/my-products')
def my_products_api(slug):
    email,shop=_shop_email(slug)
    ps=[p for p in load_db('products.json',[]) if email and (p.get('seller_email') or p.get('owner_email') or '').lower()==email and not p.get('archived')]
    return jsonify({'products':ps,'limit':int(shop.get('product_limit_custom') or 20)})

@orders_bp.route('/api/shop/<slug>/product/<pid>',methods=['POST'])
def product_action(slug,pid):
    email,shop=_shop_email(slug); d=request.get_json() or {}; act=d.get('action')
    ps=load_db('products.json',[])
    p=next((x for x in ps if str(x.get('id'))==str(pid) and (x.get('seller_email') or x.get('owner_email') or '').lower()==email),None)
    if not p: return jsonify({'success':False,'message':'Product not found / not yours'}),404
    if act=='archive': p['archived']=True;p['is_hidden']=True
    elif act=='unpublish': p['is_hidden']=True;p['hidden']=True
    elif act=='publish':
        limit=int(shop.get('product_limit_custom') or 20)
        active=len([x for x in ps if (x.get('seller_email') or '').lower()==email and not x.get('archived') and not x.get('is_hidden') and not x.get('hidden')])
        if active>=limit: return jsonify({'success':False,'message':f'You reached {limit} active products. Upgrade your package to publish more.','upgrade':True}),403
        p['is_hidden']=False;p['hidden']=False
    elif act=='edit':
        for k in ['name','description','category','currency','sku','variations','availability','location']:
            if k in d: p[k]=d[k]
        for k in ['price','discount_price','stock','quantity']:
            if k in d:
                try:p[k]=float(d[k]) if k.endswith('price') else int(d[k])
                except:pass
        if 'stock' in d: p['quantity']=p['stock']
    else: return jsonify({'success':False,'message':'Bad action'}),400
    save_db('products.json',ps)
    return jsonify({'success':True,'product':p})

def _reel_owner(r,email,slug):
    return (r.get('seller_email') or r.get('owner_email') or '').lower()==email or clean_slug(r.get('shop_slug') or '')==clean_slug(slug)

@orders_bp.route('/api/shop/<slug>/my-reels')
def my_reels_api(slug):
    email,shop=_shop_email(slug)
    ps=load_db('products.json',[]); rs=load_db('reels.json',[]); changed=False
    pmap={str(p.get('id')):p for p in ps}
    mine=[]
    for r in rs:
        if not _reel_owner(r,email,slug): continue
        p=pmap.get(str(r.get('product_id') or ''))
        # 43: archived product -> auto-hide reel
        if p and p.get('archived') and r.get('status')!='archived_product':
            r['status']='archived_product';r['auto_hidden']=True;changed=True
        if p and not p.get('archived') and r.get('status')=='archived_product':
            r['status']='pending';r['auto_hidden']=False;changed=True
        r['product_name']=(p.get('name') or p.get('title') or '') if p else ''
        r['product_archived']=bool(p and p.get('archived'))
        mine.append(r)
    if changed: save_db('reels.json',rs)
    sname=clean_slug(shop.get('business_name') or shop.get('name') or '')
    def _my_prod(p):
        return (email and (p.get('seller_email') or p.get('owner_email') or '').lower()==email) or clean_slug(p.get('shop_slug') or '')==clean_slug(slug) or (sname and clean_slug(p.get('business_name') or p.get('shop_name') or '')==sname)
    myps=[{'id':p.get('id'),'name':p.get('name') or p.get('title'),'archived':bool(p.get('archived'))} for p in ps if _my_prod(p)]
    return jsonify({'reels':mine,'products':myps})

@orders_bp.route('/api/shop/<slug>/reel/<rid>',methods=['POST'])
def reel_action(slug,rid):
    email,shop=_shop_email(slug); d=request.get_json() or {}; act=d.get('action')
    rs=load_db('reels.json',[])
    r=next((x for x in rs if str(x.get('id'))==str(rid) and _reel_owner(x,email,slug)),None)
    if not r: return jsonify({'success':False,'message':'Reel not found / not yours'}),404
    if act=='delete': rs=[x for x in rs if x is not r]
    elif act=='hide': r['status']='hidden'
    elif act=='publish': r['status']='pending'  # 44: moderation first
    elif act=='edit':
        if 'caption' in d: r['caption']=d['caption']
        if 'product_id' in d: r['product_id']=d['product_id']  # 36,37: many reels -> one product
        if r.get('status')=='approved': r['status']='pending'
    else: return jsonify({'success':False,'message':'Bad action'}),400
    save_db('reels.json',rs)
    return jsonify({'success':True,'reel':r,'message':'⏳ Sent for moderation' if r.get('status')=='pending' else '✅ Done'})

@orders_bp.route('/api/reel/<rid>/track',methods=['POST'])
def reel_track(rid):
    d=request.get_json() or {}; t=d.get('type')
    key={'view':'views','click':'clicks','buy':'buy_clicks','like':'likes','share':'shares'}.get(t)
    if not key: return jsonify({'success':False}),400
    rs=load_db('reels.json',[])
    r=next((x for x in rs if str(x.get('id'))==str(rid)),None)
    if not r: return jsonify({'success':False}),404
    r[key]=int(r.get(key) or 0)+1
    save_db('reels.json',rs)
    return jsonify({'success':True,key:r[key]})

@orders_bp.route('/api/product/<pid>/reels')
def product_reels_api(pid):
    ps=load_db('products.json',[])
    p=next((x for x in ps if str(x.get('id'))==str(pid)),None)
    if not p or p.get('archived'): return jsonify({'reels':[]})
    rs=[r for r in load_db('reels.json',[]) if str(r.get('product_id') or '')==str(pid) and r.get('status')=='approved']
    return jsonify({'reels':rs})

@orders_bp.route('/api/admin/reel/<rid>/moderate',methods=['POST'])
def reel_moderate(rid):
    import os
    d=request.get_json() or {}
    if not os.environ.get('ADMIN_KEY') or d.get('admin_key')!=os.environ.get('ADMIN_KEY'):
        return jsonify({'success':False,'message':'Admin only'}),403
    rs=load_db('reels.json',[])
    r=next((x for x in rs if str(x.get('id'))==str(rid)),None)
    if not r: return jsonify({'success':False}),404
    r['status']='approved' if d.get('decision')=='approve' else 'rejected'
    r['moderation_note']=d.get('note','')
    save_db('reels.json',rs)
    return jsonify({'success':True,'reel':r})

@orders_bp.route('/api/shop/<slug>/reel/upload',methods=['POST'])
def reel_upload(slug):
    import os,time
    from werkzeug.utils import secure_filename
    email,shop=_shop_email(slug)
    f=request.files.get('video')
    if not f or not f.filename: return jsonify({'success':False,'message':'Choose a video'}),400
    ext=f.filename.rsplit('.',1)[-1].lower()
    if ext not in ['mp4','mov','webm']: return jsonify({'success':False,'message':'MP4, MOV or WebM only'}),400
    folder=os.path.join(os.getcwd(),'static','uploads','reels');os.makedirs(folder,exist_ok=True)
    name=f"{int(time.time())}_{secure_filename(f.filename)}";f.save(os.path.join(folder,name))
    rs=load_db('reels.json',[])
    r={'id':str(int(time.time()*1000)),'seller_email':email,'shop_slug':slug,
       'video_url':'/static/uploads/reels/'+name,'caption':request.form.get('caption',''),
       'product_id':request.form.get('product_id',''),'status':'pending',
       'views':0,'likes':0,'comments':0,'shares':0,'clicks':0,'buy_clicks':0}
    rs.append(r);save_db('reels.json',rs)
    return jsonify({'success':True,'reel':r,'message':'⏳ Uploaded, waiting moderation'})

# ---------- ORDERS PANEL 57-70 ----------
ORDER_FLOW={'PENDING':['CONFIRMED','CANCELLED'],'NEW':['CONFIRMED','CANCELLED'],
 'CONFIRMED':['PACKED','CANCELLED'],'PACKED':['SHIPPED','CANCELLED'],
 'SHIPPED':['DELIVERED'],'DELIVERED':[],'CANCELLED':[]}

def _my_order(o,email,slug):
    if email and email in [(o.get('seller_email') or '').lower(),(o.get('shop_email') or '').lower(),(o.get('shop_owner_email') or '').lower()]:
        return True
    return any(clean_slug(i.get('shop_slug') or i.get('shop_name'))==clean_slug(slug) for i in o.get('items',[]))

@orders_bp.route('/api/shop/<slug>/orders')
def shop_orders_api(slug):
    email,shop=_shop_email(slug)
    mine=[o for o in get_orders() if _my_order(o,email,slug)]
    for o in mine:
        if not o.get('status_history'):
            o['status_history']=[{'status':str(o.get('status') or 'PENDING').upper(),'at':o.get('created_at'),'note':'Order received'}]
    mine.sort(key=lambda x:x.get('timestamp',0),reverse=True)
    counts={}
    for o in mine:
        s=str(o.get('status') or 'PENDING').upper();counts[s]=counts.get(s,0)+1
    new=[o for o in mine if str(o.get('status','')).upper() in ['PENDING','NEW'] and not o.get('seller_seen')]
    return jsonify({'orders':mine,'counts':counts,'new_count':len(new),'total':len(mine)})

@orders_bp.route('/api/shop/<slug>/orders/seen',methods=['POST'])
def shop_orders_seen(slug):
    email,shop=_shop_email(slug);orders=get_orders();changed=False
    for o in orders:
        if _my_order(o,email,slug) and not o.get('seller_seen'):
            o['seller_seen']=True;changed=True
    if changed:save_orders(orders)
    return jsonify({'success':True})

@orders_bp.route('/api/shop/<slug>/order/<tid>/status',methods=['POST'])
def shop_order_status(slug,tid):
    email,shop=_shop_email(slug);d=request.get_json() or {}
    new=str(d.get('status') or '').upper();orders=get_orders()
    o=next((x for x in orders if str(x.get('tracking_id'))==str(tid) and _my_order(x,email,slug)),None)
    if not o:return jsonify({'success':False,'message':'Order not found / not yours'}),404
    old=str(o.get('status') or 'PENDING').upper()
    if new not in ORDER_FLOW.get(old,[]):
        return jsonify({'success':False,'message':f'Cannot go {old} → {new}. Next: {", ".join(ORDER_FLOW.get(old,[])) or "none"}'}),400
    o['status']=new;o['updated_at']=datetime.now().isoformat();o['seller_seen']=True
    o.setdefault('status_history',[{'status':old,'at':o.get('created_at'),'note':'Order received'}])
    o['status_history'].append({'status':new,'at':o['updated_at'],'note':d.get('note','')})
    if new=='DELIVERED':_apply_sold(o)
    save_orders(orders)
    try:
        notifs=load_db('notifications.json',[])
        notifs.append({'id':f"NTF-{random.randint(100000,999999)}",'recipient_email':o.get('buyer_email'),'type':'ORDER_STATUS','title':f'📦 Order {new} - {tid}','message':f'Your order is now {new}','order_id':tid,'is_read':False,'created_at':o['updated_at'],'timestamp':int(time.time())})
        save_db('notifications.json',notifs[-500:])
    except:pass
    try:
        from push import send_to_email
        send_to_email(o.get('buyer_email',''),f'📦 Order {new} - {tid}',f'Your order is now {new}',url='/my-orders')
    except:pass
    return jsonify({'success':True,'order':o})

# ---------- ELIGIBLE REVIEWS 55 ----------
@orders_bp.route('/api/product/<pid>/reviews')
def product_reviews_api(pid):
    rs=[r for r in load_db('reviews.json',[]) if str(r.get('product_id'))==str(pid)]
    rs.sort(key=lambda x:x.get('timestamp',0),reverse=True)
    avg=round(sum(int(r.get('rating') or 0) for r in rs)/len(rs),1) if rs else 0
    return jsonify({'reviews':rs,'count':len(rs),'average':avg})

@orders_bp.route('/api/product/<pid>/review',methods=['POST'])
def product_review_create(pid):
    d=request.get_json() or {}
    email=(d.get('email') or '').lower().strip();phone=str(d.get('phone') or '').strip()
    rating=int(d.get('rating') or 0);comment=(d.get('comment') or '').strip()
    if rating<1 or rating>5:return jsonify({'success':False,'message':'Choose 1-5 stars'}),400
    if not email and not phone:return jsonify({'success':False,'message':'Enter email or phone used to order'}),400
    order=None
    for o in get_orders():
        if str(o.get('status','')).upper()!='DELIVERED':continue
        if not ((email and (o.get('buyer_email') or '').lower()==email) or (phone and str(o.get('buyer_phone') or '')==phone)):continue
        if any(str(i.get('product_id') or i.get('id'))==str(pid) for i in o.get('items',[])):
            order=o;break
    if not order:
        return jsonify({'success':False,'message':'❌ Only customers with a Delivered order for this product can review'}),403
    rs=load_db('reviews.json',[])
    if any(str(r.get('product_id'))==str(pid) and r.get('order_id')==order.get('tracking_id') for r in rs):
        return jsonify({'success':False,'message':'You already reviewed this order'}),400
    r={'id':f"REV-{random.randint(100000,999999)}",'product_id':str(pid),'order_id':order.get('tracking_id'),
       'buyer_name':d.get('name') or order.get('buyer_name'),'buyer_email':email,'buyer_phone':phone,
       'rating':rating,'comment':comment,'verified':True,'created_at':datetime.now().isoformat(),'timestamp':int(time.time())}
    rs.append(r);save_db('reviews.json',rs)
    try:
        conn=get_conn();cur=conn.cursor()
        cur.execute("UPDATE products SET data=jsonb_set(data,'{reviews_count}',to_jsonb(COALESCE(NULLIF(data->>'reviews_count','')::int,0)+1)) WHERE (data->>'id')=%s",(str(pid),))
        conn.commit();cur.close();conn.close()
    except Exception as e:print('review count fail',e)
    return jsonify({'success':True,'review':r,'message':'⭐ Review published. Thank you!'})

# ---------- STATISTICS 71-80 ----------
@orders_bp.route('/api/shop/<slug>/statistics')
def shop_statistics(slug):
    email,shop=_shop_email(slug)
    now=int(time.time())
    def parse(v,default):
        if not v:return default
        try:return int(datetime.fromisoformat(v).timestamp())
        except:return default
    end=parse(request.args.get('to'),now)+86399 if request.args.get('to') else now
    start=parse(request.args.get('from'),now-30*86400)
    all_orders=[o for o in get_orders() if _my_order(o,email,slug)]
    orders=[o for o in all_orders if start<=int(o.get('timestamp') or 0)<=end]
    prods=[p for p in load_db('products.json',[]) if (email and (p.get('seller_email') or p.get('owner_email') or '').lower()==email) or clean_slug(p.get('shop_slug') or '')==clean_slug(slug)]
    units={};daily={}
    for o in orders:
        day=datetime.fromtimestamp(int(o.get('timestamp') or now)).strftime('%Y-%m-%d')
        daily.setdefault(day,{'date':day,'orders':0,'revenue':0})
        daily[day]['orders']+=1
        if str(o.get('status','')).upper()=='DELIVERED':daily[day]['revenue']+=float(o.get('total') or 0)
        if str(o.get('status','')).upper()=='CANCELLED':continue
        for i in o.get('items',[]):
            k=str(i.get('product_id') or i.get('id') or i.get('name'))
            units[k]=units.get(k,0)+int(i.get('qty') or i.get('quantity') or 1)
    mo=None
    if units:
        pid=max(units,key=units.get)
        mo=next((dict(p,units_ordered=units[pid]) for p in prods if str(p.get('id'))==pid),{'name':pid,'units_ordered':units[pid]})
    mv=max(prods,key=lambda p:int(p.get('views') or 0),default=None)
    notifs=[n for n in load_db('notifications.json',[]) if email and (n.get('recipient_email') or '').lower()==email]
    enq=[n for n in notifs if any(w in str(n.get('type','')).upper() for w in ['ENQUIR','CHAT','MESSAGE']) and start<=int(n.get('timestamp') or 0)<=end]
    acts=[]
    for o in orders:
        for h in o.get('status_history') or [{'status':o.get('status'),'at':o.get('created_at')}]:
            acts.append({'text':f"🛒 Order {o.get('tracking_id')} → {h.get('status')}",'at':h.get('at')})
    for n in notifs:
        if start<=int(n.get('timestamp') or 0)<=end:
            acts.append({'text':n.get('title') or n.get('message') or 'Notification','at':n.get('created_at')})
    acts.sort(key=lambda x:x.get('at') or '',reverse=True)
    def period(days):
        oo=[o for o in all_orders if now-int(o.get('timestamp') or 0)<=days*86400]
        return {'orders':len(oo),'revenue':sum(float(o.get('total') or 0) for o in oo if str(o.get('status','')).upper()=='DELIVERED'),'delivered':len([o for o in oo if str(o.get('status','')).upper()=='DELIVERED']),'cancelled':len([o for o in oo if str(o.get('status','')).upper()=='CANCELLED'])}
    return jsonify({
      'shop_views':shop.get('views') or shop.get('total_views') or 0,
      'product_views':sum(int(p.get('views') or 0) for p in prods),
      'total_orders':len(orders),'all_time_orders':len(all_orders),
      'enquiries':len(enq),'unread_enquiries':len([n for n in enq if not n.get('is_read')]),
      'revenue':sum(float(o.get('total') or 0) for o in orders if str(o.get('status','')).upper()=='DELIVERED'),
      'most_viewed':mv,'most_ordered':mo,
      'seven_day':period(7),'thirty_day':period(30),
      'daily':sorted(daily.values(),key=lambda x:x['date']),
      'activities':acts[:20]})

# ---------- STATISTICS FULL + SHOP VIEW LOG ----------
@orders_bp.route('/api/shop/<slug>/view',methods=['POST'])
def shop_view_log(slug):
    d=request.get_json() or {};visitor=str(d.get('visitor_id') or request.remote_addr or '')
    log=load_db('shop_views.json',[]);today=datetime.now().strftime('%Y-%m-%d')
    if any(x.get('slug')==clean_slug(slug) and x.get('visitor')==visitor and x.get('date')==today for x in log):
        return jsonify({'success':True,'counted':False})
    log.append({'slug':clean_slug(slug),'visitor':visitor,'date':today,'timestamp':int(time.time())})
    save_db('shop_views.json',log[-10000:])
    shops=load_db('shops.json',[])
    for s in shops:
        if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):
            s['views']=int(s.get('views') or s.get('total_views') or 0)+1;s['total_views']=s['views']
    save_db('shops.json',shops)
    return jsonify({'success':True,'counted':True})

@orders_bp.route('/api/shop/<slug>/statistics/full')
def shop_statistics_full(slug):
    email,shop=_shop_email(slug);now=int(time.time())
    def parse(v,default):
        try:return int(datetime.fromisoformat(v).timestamp()) if v else default
        except:return default
    start=parse(request.args.get('from'),now-30*86400)
    end=parse(request.args.get('to'),now)+86399 if request.args.get('to') else now
    log=[x for x in load_db('shop_views.json',[]) if x.get('slug')==clean_slug(slug)]
    def vcnt(days):return len([x for x in log if now-int(x.get('timestamp') or 0)<=days*86400])
    daily={}
    for x in log:
        if start<=int(x.get('timestamp') or 0)<=end:daily[x['date']]=daily.get(x['date'],0)+1
    orders=[o for o in get_orders() if _my_order(o,email,slug) and start<=int(o.get('timestamp') or 0)<=end]
    status={}
    for o in orders:
        s=str(o.get('status') or 'PENDING').upper();status[s]=status.get(s,0)+1
    prods=[p for p in load_db('products.json',[]) if (email and (p.get('seller_email') or p.get('owner_email') or '').lower()==email) or clean_slug(p.get('shop_slug') or '')==clean_slug(slug)]
    units={};rev={}
    for o in orders:
        if str(o.get('status','')).upper()=='CANCELLED':continue
        for i in o.get('items',[]):
            k=str(i.get('product_id') or i.get('id') or i.get('name'));q=int(i.get('qty') or i.get('quantity') or 1)
            units[k]=units.get(k,0)+q
            if str(o.get('status','')).upper()=='DELIVERED':rev[k]=rev.get(k,0)+float(i.get('price') or 0)*q
    table=[]
    for p in prods:
        pid=str(p.get('id'));views=int(p.get('views') or 0);u=units.get(pid,0)
        table.append({'id':pid,'name':p.get('name') or p.get('title'),'image':p.get('image'),'views':views,'units':u,'sold':int(p.get('sold') or 0),'revenue':rev.get(pid,0),'conversion':round(u/views*100,1) if views else 0})
    table.sort(key=lambda x:(x['units'],x['views']),reverse=True)
    cust={}
    for o in orders:
        k=str(o.get('buyer_phone') or o.get('buyer_email') or o.get('buyer_name'))
        cust.setdefault(k,{'name':o.get('buyer_name'),'phone':o.get('buyer_phone'),'orders':0,'spent':0,'last':o.get('created_at')})
        cust[k]['orders']+=1
        if str(o.get('status','')).upper()=='DELIVERED':cust[k]['spent']+=float(o.get('total') or 0)
    customers=sorted(cust.values(),key=lambda x:(x['orders'],x['spent']),reverse=True)
    reels={'count':0,'views':0,'likes':0,'comments':0,'shares':0,'clicks':0,'buy_clicks':0}
    try:
        conn=get_conn();cur=conn.cursor()
        cur.execute("SELECT COUNT(*),COALESCE(SUM(views),0),COALESCE(SUM(likes),0),COALESCE(SUM(comments_count),0),COALESCE(SUM(shares),0),COALESCE(SUM(COALESCE(clicks,0)),0),COALESCE(SUM(COALESCE(buy_clicks,0)),0) FROM sannlas_reels WHERE shop_slug=%s",(clean_slug(slug),))
        r=cur.fetchone();cur.close();conn.close()
        reels=dict(zip(['count','views','likes','comments','shares','clicks','buy_clicks'],[int(x or 0) for x in r]))
    except Exception as e:print('reels stats fail',e)
    return jsonify({'views_daily':vcnt(1),'views_weekly':vcnt(7),'views_monthly':vcnt(30),
      'views_by_day':[{'date':k,'views':v} for k,v in sorted(daily.items())],
      'status_counts':status,'product_table':table[:10],
      'customers_total':len(customers),'repeat_customers':len([c for c in customers if c['orders']>1]),
      'top_customers':customers[:5],'followers':shop.get('followers') or 0,'reels':reels,
      'enquiries':sum(len([x for x in m.get('messages',[]) if x.get('sender')=='customer']) for m in load_db('shop_messages.json',[]) if m.get('slug')==clean_slug(slug)),
      'unread_enquiries':sum(1 for m in load_db('shop_messages.json',[]) if m.get('slug')==clean_slug(slug) for x in m.get('messages',[]) if x.get('sender')=='customer' and not x.get('read'))})

# ---------- SHOP DESIGN ----------
DESIGN_FIELDS=['business_name','logo','banner','description','about','category','subcategory','phone','contact_method','location','opening_days','opening_hours','template','theme_color','show_featured','show_categories','show_contact','layout','published']
@orders_bp.route('/api/shop/<slug>/design',methods=['GET','POST'])
def shop_design(slug):
    shops=load_db('shops.json',[]);shop=None
    for s in shops:
        if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):shop=s;break
    if not shop:return jsonify({'success':False,'error':'Shop not found'}),404
    if request.method=='POST':
        d=request.get_json() or {}
        for k in DESIGN_FIELDS:
            if k in d:shop[k]=d[k]
        shop['name']=shop.get('business_name');shop['shop_slug']=clean_slug(slug)
        save_db('shops.json',shops)
        return jsonify({'success':True,'message':'Shop design saved'})
    out={k:shop.get(k) for k in DESIGN_FIELDS}
    out.update({'slug':clean_slug(slug),'url':'/shop/'+clean_slug(slug)})
    return jsonify(out)

# ---------- SHOP SETTINGS ----------
@orders_bp.route('/api/shop/<slug>/settings',methods=['GET','POST'])
def shop_settings(slug):
    shops=load_db('shops.json',[]);shop=None
    for s in shops:
        if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):shop=s;break
    if not shop:return jsonify({'success':False,'error':'Shop not found'}),404
    if request.method=='POST':
        d=request.get_json() or {};shop['settings']={**(shop.get('settings') or {}),**d}
        for k in ['business_name','description','category','phone','location','opening_days','opening_hours','published']:
            if k in d:shop[k]=d[k]
        save_db('shops.json',shops)
        return jsonify({'success':True,'message':'Settings saved'})
    s=dict(shop.get('settings') or {})
    for k in ['business_name','description','category','phone','location','opening_days','opening_hours','published']:
        s.setdefault(k,shop.get(k))
    s.update({'owner_name':shop.get('owner_name') or shop.get('name'),'owner_email':shop.get('owner_email') or shop.get('email'),
      'verified':shop.get('verified') or shop.get('is_verified'),'verification_status':shop.get('verification_status') or ('Verified' if shop.get('verified') else 'Not Verified'),
      'slug':clean_slug(slug)})
    return jsonify(s)

# ---------- SUBSCRIPTION ----------
@orders_bp.route('/api/shop/<slug>/subscription',methods=['GET','POST'])
def shop_subscription(slug):
    email,shop=_shop_email(slug)
    if request.method=='POST':
        d=request.get_json() or {}
        reqs=load_db('subscription_requests.json',[])
        reqs.append({'slug':clean_slug(slug),'email':email,'transaction_id':d.get('transaction_id'),
          'amount':d.get('amount'),'method':d.get('method'),'action':d.get('action') or 'renew',
          'status':'PENDING_CONFIRMATION','timestamp':int(time.time()),'created_at':datetime.now().isoformat()})
        save_db('subscription_requests.json',reqs)
        shops=load_db('shops.json',[])
        for s in shops:
            if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):
                if not _basic_access(s)['approved']:
                    s['basic_status']='pending_approval'
        save_db('shops.json',shops)
        return jsonify({'success':True,'message':'Payment submitted for confirmation'})
    payments=[]
    for fn in ['payments.json','subscription_payments.json','transactions.json','subscription_requests.json']:
        try:
            for p in load_db(fn,[]):
                if clean_slug(p.get('slug') or p.get('shop_slug') or '')==clean_slug(slug) or (email and (p.get('email') or p.get('seller_email') or '').lower()==email):
                    payments.append(p)
        except:pass
    payments.sort(key=lambda x:int(x.get('timestamp') or 0),reverse=True)
    prods=[p for p in load_db('products.json',[]) if clean_slug(p.get('shop_slug') or '')==clean_slug(slug)]
    active=[p for p in prods if not p.get('is_hidden') and not p.get('hidden') and not p.get('archived')]
    return jsonify({'shop':{k:shop.get(k) for k in ['package','plan','subscription_status','status','subscription_start','start_date','created_at','subscription_expiry','expiry_date','expires_at','package_history','subscription_history','settings']},
      'payments':payments[:20],'active_products':len(active),'total_products':len(prods)})

# ---------- CUSTOMERS ----------
@orders_bp.route('/api/shop/<slug>/customers',methods=['GET','POST'])
def shop_customers(slug):
    email,shop=_shop_email(slug)
    shops=load_db('shops.json',[])
    target=None
    for s in shops:
        if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):target=s;break
    if request.method=='POST':
        d=request.get_json() or {}
        if target is not None:
            meta=target.get('customer_meta') or {}
            meta[str(d.get('key'))]={**(meta.get(str(d.get('key'))) or {}),'note':d.get('note'),'tag':d.get('tag'),'blocked':bool(d.get('blocked'))}
            target['customer_meta']=meta;save_db('shops.json',shops)
        return jsonify({'success':True,'message':'Customer saved'})
    orders=[o for o in get_orders() if _my_order(o,email,slug)]
    meta=(target or {}).get('customer_meta') or {}
    cust={}
    for o in orders:
        key=str(o.get('buyer_phone') or o.get('buyer_email') or o.get('buyer_name') or 'unknown')
        c=cust.setdefault(key,{'key':key,'name':o.get('buyer_name'),'phone':o.get('buyer_phone'),'email':o.get('buyer_email'),
          'district':o.get('district'),'address':o.get('address'),'orders':0,'delivered':0,'cancelled':0,'spent':0,'last_order':None,'history':[]})
        c['orders']+=1;st=str(o.get('status') or '').upper()
        if st=='DELIVERED':c['delivered']+=1;c['spent']+=float(o.get('total') or 0)
        if st=='CANCELLED':c['cancelled']+=1
        c['last_order']=o.get('created_at') or c['last_order']
        c['history'].append({'ref':o.get('tracking_id'),'total':o.get('total'),'status':st,'date':o.get('created_at'),
          'items':[{'name':i.get('name'),'qty':i.get('qty') or i.get('quantity') or 1,'image':i.get('image')} for i in o.get('items',[])]})
    out=[]
    for k,c in cust.items():
        c.update(meta.get(k) or {});out.append(c)
    out.sort(key=lambda x:(x['spent'],x['orders']),reverse=True)
    return jsonify({'customers':out,'total':len(out),'repeat':len([c for c in out if c['orders']>1]),
      'new':len([c for c in out if c['orders']==1]),'revenue':sum(c['spent'] for c in out)})

# ---------- MESSAGES / ENQUIRIES ----------
@orders_bp.route('/api/shop/<slug>/message',methods=['POST'])
def shop_message_send(slug):
    d=request.get_json() or {}
    if not d.get('message'):return jsonify({'success':False,'message':'Write a message'}),400
    msgs=load_db('shop_messages.json',[])
    key=str(d.get('phone') or d.get('email') or d.get('name') or 'guest')+'|'+str(d.get('product_id') or 'shop')
    conv=next((m for m in msgs if m.get('slug')==clean_slug(slug) and m.get('key')==key),None)
    if not conv:
        conv={'id':str(int(time.time()*1000)),'slug':clean_slug(slug),'key':key,'name':d.get('name'),'phone':d.get('phone'),
          'email':d.get('email'),'product_id':d.get('product_id'),'product_name':d.get('product_name'),
          'product_image':d.get('product_image'),'type':'product' if d.get('product_id') else 'shop','messages':[]}
        msgs.append(conv)
    conv['messages'].append({'sender':'customer','text':d['message'],'at':datetime.now().isoformat(),'read':False})
    conv['updated_at']=datetime.now().isoformat();save_db('shop_messages.json',msgs)
    return jsonify({'success':True,'message':'Message sent to shop'})

@orders_bp.route('/api/shop/<slug>/messages',methods=['GET','POST'])
def shop_messages(slug):
    msgs=load_db('shop_messages.json',[])
    mine=[m for m in msgs if m.get('slug')==clean_slug(slug)]
    if request.method=='POST':
        d=request.get_json() or {}
        conv=next((m for m in mine if str(m.get('id'))==str(d.get('id'))),None)
        if not conv:return jsonify({'success':False,'message':'Conversation not found'}),404
        for x in conv['messages']:
            if x.get('sender')=='customer':x['read']=True
        if d.get('action')=='reply' and d.get('text'):
            conv['messages'].append({'sender':'shop','text':d['text'],'at':datetime.now().isoformat(),'read':True})
            conv['updated_at']=datetime.now().isoformat()
        save_db('shop_messages.json',msgs)
        return jsonify({'success':True})
    mine.sort(key=lambda x:x.get('updated_at') or '',reverse=True)
    unread=sum(1 for m in mine for x in m.get('messages',[]) if x.get('sender')=='customer' and not x.get('read'))
    return jsonify({'conversations':mine,'unread':unread,'total':len(mine)})

# ---------- SANNLAS CALLS (WebRTC signaling) ----------
@orders_bp.route('/api/shop/<slug>/call/start',methods=['POST'])
def call_start(slug):
    d=request.get_json() or {}
    calls=load_db('sannlas_calls.json',[])
    call={'id':str(int(time.time()*1000)),'slug':clean_slug(slug),'caller_name':d.get('name'),
      'caller_email':d.get('email'),'caller_phone':d.get('phone'),'offer':d.get('offer'),
      'answer':None,'caller_ice':[],'callee_ice':[],'status':'ringing','timestamp':int(time.time())}
    calls.append(call);save_db('sannlas_calls.json',calls[-200:])
    return jsonify({'success':True,'id':call['id']})

@orders_bp.route('/api/shop/<slug>/calls/incoming')
def call_incoming(slug):
    calls=load_db('sannlas_calls.json',[])
    now=int(time.time())
    ring=[c for c in calls if c.get('slug')==clean_slug(slug) and c.get('status')=='ringing' and now-int(c.get('timestamp') or 0)<60]
    return jsonify({'calls':ring[-1:]})

@orders_bp.route('/api/call/<cid>',methods=['GET','POST'])
def call_signal(cid):
    calls=load_db('sannlas_calls.json',[])
    call=next((c for c in calls if str(c.get('id'))==str(cid)),None)
    if not call:return jsonify({'success':False}),404
    if request.method=='POST':
        d=request.get_json() or {}
        if d.get('answer'):call['answer']=d['answer'];call['status']='connected'
        if d.get('ice'):call[d.get('side','caller')+'_ice'].append(d['ice'])
        if d.get('status'):call['status']=d['status']
        save_db('sannlas_calls.json',calls)
    return jsonify({'success':True,'call':call})

# ---------- BASIC SHOP LOCK ----------
def _basic_access(shop):
    exp=int(float(shop.get('subscription_expiry') or 0))
    approved=(str(shop.get('package') or '').lower()=='basic'
      and str(shop.get('subscription_status') or '').lower()=='active'
      and exp>int(time.time()))
    status='approved' if approved else (shop.get('basic_status') or 'locked')
    return {'approved':approved,'status':status,'expiry':exp*1000,'package':shop.get('package')}
@orders_bp.route('/api/shop/<slug>/basic-access')
def basic_access(slug):
    email,shop=_shop_email(slug)
    return jsonify(_basic_access(shop))

@orders_bp.route('/api/admin/shop/<slug>/basic-approve',methods=['POST'])
def basic_approve(slug):
    import os
    if os.environ.get('ADMIN_KEY') and request.headers.get('X-Admin-Key')!=os.environ.get('ADMIN_KEY'):
        return jsonify({'success':False,'message':'Admin only'}),403
    d=request.get_json() or {}
    shops=load_db('shops.json',[])
    for s in shops:
        if clean_slug(s.get('shop_slug') or s.get('business_name') or s.get('name'))==clean_slug(slug):
            if d.get('action')=='reject':
                s['basic_approved']=False;s['basic_status']='rejected'
            else:
                days=int(d.get('days') or 30)
                s['basic_approved']=True;s['basic_status']='approved'
                s['basic_expiry']=int(time.time()*1000)+days*86400000
                s['basic_approved_at']=datetime.now().isoformat()
                s.setdefault('package_history',[]).append({'package':'BASIC','status':'APPROVED','date':datetime.now().isoformat()})
            save_db('shops.json',shops)
            return jsonify({'success':True,'access':_basic_access(s)})
    return jsonify({'success':False,'message':'Shop not found'}),404
