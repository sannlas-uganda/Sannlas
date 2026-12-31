import os, json, base64, time
from flask import Blueprint, request, jsonify, redirect, Response

about_admin_bp = Blueprint('about_admin', __name__)

ABOUT_FIELDS = [
 ('overview_title','Overview Title'),('overview_intro','Overview Introduction'),
 ('card_about','Card: About - Title | Description'),('card_services','Card: Services - Title | Description'),
 ('card_documents','Card: Documents - Title | Description'),('card_contact','Card: Contact - Title | Description'),
 ('company_name','Official Company / Brand Name'),('legal_name','Legal Entity Name'),
 ('registration','Registration / Licensing Details'),('origin','Origin & Background'),
 ('purpose','Purpose'),('vision','Vision'),('mission','Mission'),('values','Core Values'),
 ('brand_promise','Brand Promise / Slogan'),('business_model','Business Model'),
 ('target_audience','Target Audiences'),('geographic_focus','Geographic Focus & Expansion'),
 ('company_structure','Company Structure & Departments'),('short_description','Short Description'),
 ('long_description','Long Company Description'),('founders','Founders'),
 ('leadership','Leadership Team'),('governance','Governance, Ethics & Accountability'),
 ('ecosystem','Our Ecosystem'),('service_marketplace','Service: Marketplace'),
 ('service_shops','Service: Shops & Packages'),('service_reels','Service: Reels'),
 ('service_wants','Service: Wants'),('service_ai','Service: Sannlas AI'),
 ('service_tv_live','Service: TV & Live'),('service_delivery','Service: Delivery & Transport'),
 ('service_agency','Service: Agency & Invite'),('service_advertising','Service: Promotions & Advertising'),
 ('advertising','Advertising Campaigns'),('brand_assets','Brand Assets'),('testimonials','Testimonials'),
 ('documents','Company Documents & Policies'),('customer_policies','Customer Policies'),
 ('seller_policies','Seller Policies'),('news','News & Announcements'),('timeline','Company Timeline'),
 ('office_address','Verified Office Address'),('service_areas','Service Coverage Areas'),
 ('phone_whatsapp','Public Phone & WhatsApp'),('email','Official Email'),
 ('operating_hours','Operating Hours'),('social_links','Official Social Media Links'),
 ('map_link','Map Link'),('partnerships','Partnership Opportunities'),('media','Media & Press'),
 ('faqs_buyers','FAQs: Buyers'),('faqs_sellers','FAQs: Sellers & Shops'),
 ('faqs_general','FAQs: General'),('ai_knowledge','Sannlas AI Knowledge'),
 ('content_status','Content Status'),('content_owner','Content Owner & Approver'),
 ('version','Version Number'),('last_updated','Last Updated Date'),('review_date','Next Review Date'),
]

def _conn():
    import psycopg2
    url = os.environ.get('DATABASE_URL','').replace('postgres://','postgresql://',1)
    return psycopg2.connect(url, sslmode='require', connect_timeout=10)

def _load(key):
    try:
        conn=_conn(); cur=conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB NOT NULL)")
        cur.execute("SELECT data FROM kv_store WHERE key=%s",(key,))
        row=cur.fetchone(); cur.close(); conn.close()
        if not row: return None
        return json.loads(row[0]) if isinstance(row[0],str) else row[0]
    except Exception as e:
        print('about load:',e); return None

def _save(key,data):
    conn=_conn(); cur=conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB NOT NULL)")
    cur.execute("INSERT INTO kv_store (key,data) VALUES (%s,%s) ON CONFLICT (key) DO UPDATE SET data=EXCLUDED.data",(key,json.dumps(data)))
    conn.commit(); cur.close(); conn.close()

def load_about(): return _load('about_us.json') or {}
def load_docs(): return _load('about_docs.json') or []

@about_admin_bp.route('/api/about-us')
def api_about_us():
    data=load_about()
    data['_docs']=[{'id':d['id'],'name':d['name']} for d in load_docs()]
    return jsonify(data)

@about_admin_bp.route('/about-docs/<int:doc_id>')
def serve_doc(doc_id):
    for d in load_docs():
        if d['id']==doc_id:
            return Response(base64.b64decode(d['data']), mimetype=d['mime'],
                headers={'Content-Disposition':f"attachment; filename={d['name']}"})
    return 'Not found',404

@about_admin_bp.route('/admin-about-us-editor', methods=['GET','POST'])
def admin_about_us():
    if request.method=='POST':
        pwd=os.environ.get('ADMIN_PASSWORD','')
        if not pwd or request.form.get('password','')!=pwd:
            return '<h3 style="font-family:Arial;text-align:center;margin-top:60px">Wrong admin password. <a href="/admin-about-us-editor">Retry</a></h3>',401
        docs=[d for d in load_docs() if str(d['id']) not in request.form.getlist('delete_docs')]
        for f in request.files.getlist('documents_files'):
            if f and f.filename and f.filename.lower().endswith(('.pdf','.doc','.docx')):
                raw=f.read()
                if len(raw)<=5*1024*1024:
                    docs.append({'id':int(time.time()*1000)+len(docs),'name':f.filename,
                        'mime':f.mimetype or 'application/octet-stream',
                        'data':base64.b64encode(raw).decode()})
        _save('about_docs.json',docs)
        _save('about_us.json',{k:request.form.get(k,'').strip() for k,l in ABOUT_FIELDS})
        return redirect('/about-us')
    data=load_about(); fields=''
    for key,label in ABOUT_FIELDS:
        val=data.get(key,'').replace('&','&amp;').replace('<','&lt;')
        fields+=f'<label style="font-weight:900;display:block;margin:18px 0 6px">{label}</label><textarea name="{key}" rows="4" style="width:100%;padding:12px;border:1.5px solid #ddd;border-radius:12px;font-family:Arial;box-sizing:border-box">{val}</textarea>'
    docs_html=''.join([f'<p>📎 <a href="/about-docs/{d["id"]}">{d["name"]}</a> <label style="color:red"><input type="checkbox" name="delete_docs" value="{d["id"]}"> Delete</label></p>' for d in load_docs()])
    return f'''<html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>About Us Admin</title></head>
    <body style="font-family:Arial;background:#f4f4f4;padding:16px">
    <form method="POST" enctype="multipart/form-data" style="max-width:850px;margin:auto;background:#fff;padding:22px;border-radius:18px">
    <h1 style="margin:0">ℹ️ ABOUT US ADMIN</h1>
    <p style="color:#666">Empty box = default text stays on visitor page.</p>{fields}
    <label style="font-weight:900;display:block;margin:20px 0 6px">📎 Upload PDF / Word Documents (max 5MB each)</label>
    <input type="file" name="documents_files" accept=".pdf,.doc,.docx" multiple style="width:100%;padding:12px;border:1.5px dashed #999;border-radius:12px;box-sizing:border-box">
    {docs_html}
    <label style="font-weight:900;display:block;margin:20px 0 6px">Admin Password</label>
    <input type="password" name="password" required style="width:100%;padding:13px;border:1.5px solid #ddd;border-radius:12px;box-sizing:border-box">
    <button style="width:100%;background:#000;color:#FFCC02;padding:15px;border:none;border-radius:12px;font-weight:900;margin-top:16px">💾 SAVE & PUBLISH</button>
    </form></body></html>'''
