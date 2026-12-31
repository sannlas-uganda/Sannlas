import os, json, base64, time, re
from flask import Blueprint, request, jsonify, redirect, Response

about_admin_bp = Blueprint('about_admin', __name__)

# Same order as about-us.html
SECTIONS = [
 ('hero','🎬 HERO'),('overview','📌 OVERVIEW'),('about','🏢 ABOUT'),
 ('leadership','👥 LEADERSHIP'),('ecosystem','🌐 ECOSYSTEM'),
 ('services','🛍️ SERVICES'),('advertising','📣 ADVERTISING'),
 ('documents','📄 DOCUMENTS'),('news','📰 NEWS'),('contact','📞 CONTACT'),
 ('partnerships','🤝 PARTNERSHIPS'),('media','🎙️ MEDIA'),
 ('help','❓ HELP & FAQs'),('ai','🤖 SANNLAS AI'),('footer','🦶 FOOTER'),
]

def _conn():
    import psycopg2
    url=os.environ.get('DATABASE_URL','').replace('postgres://','postgresql://',1)
    return psycopg2.connect(url,sslmode='require',connect_timeout=10)

def _load(key):
    try:
        conn=_conn();cur=conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB NOT NULL)")
        cur.execute("SELECT data FROM kv_store WHERE key=%s",(key,))
        row=cur.fetchone();cur.close();conn.close()
        if not row: return None
        return json.loads(row[0]) if isinstance(row[0],str) else row[0]
    except Exception as e:
        print('about load:',e);return None

def _save(key,data):
    conn=_conn();cur=conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB NOT NULL)")
    cur.execute("INSERT INTO kv_store (key,data) VALUES (%s,%s) ON CONFLICT (key) DO UPDATE SET data=EXCLUDED.data",(key,json.dumps(data)))
    conn.commit();cur.close();conn.close()

def load_sections(): return _load('about_sections.json') or {}
def load_docs(): return _load('about_docs.json') or []

def default_sections():
    # Read exact current about-us.html
    html=''
    for path in ['templates/about-us.html','about-us.html']:
        if os.path.exists(path):
            html=open(path,encoding='utf-8').read();break
    out={}
    m=re.search(r'<section class="hero">(.*?)</section>',html,re.S)
    if m: out['hero']=m.group(1).strip()
    for key,_ in SECTIONS:
        if key in ('hero','footer'): continue
        m=re.search(r'<section[^>]*id="'+key+r'"[^>]*>(.*?)</section>',html,re.S)
        if m: out[key]=m.group(1).strip()
    m=re.search(r'<footer class="footer">(.*?)</footer>',html,re.S)
    if m: out['footer']=m.group(1).strip()
    return out

@about_admin_bp.route('/api/about-us')
def api_about_us():
    return jsonify({'_sections':load_sections(),
        '_docs':[{'id':d['id'],'name':d['name']} for d in load_docs()]})

@about_admin_bp.route('/about-docs/<int:doc_id>')
def serve_doc(doc_id):
    for d in load_docs():
        if d['id']==doc_id:
            return Response(base64.b64decode(d['data']),mimetype=d['mime'],
                headers={'Content-Disposition':f"attachment; filename={d['name']}"})
    return 'Not found',404

@about_admin_bp.route('/admin-about-us-editor',methods=['GET','POST'])
def admin_about_us():
    if request.method=='POST':
        pwd=os.environ.get('ADMIN_PASSWORD','')
        if not pwd or request.form.get('password','')!=pwd:
            return '<h3 style="font-family:Arial;text-align:center;margin-top:60px">Wrong admin password. <a href="/admin-about-us-editor">Retry</a></h3>',401
        _save('about_sections.json',{k:request.form.get('sec_'+k,'') for k,_ in SECTIONS})
        docs=[d for d in load_docs() if str(d['id']) not in request.form.getlist('delete_docs')]
        for f in request.files.getlist('documents_files'):
            if f and f.filename and f.filename.lower().endswith(('.pdf','.doc','.docx')):
                raw=f.read()
                if len(raw)<=5*1024*1024:
                    docs.append({'id':int(time.time()*1000)+len(docs),'name':f.filename,
                        'mime':f.mimetype or 'application/octet-stream',
                        'data':base64.b64encode(raw).decode()})
        _save('about_docs.json',docs)
        return redirect('/admin-about-us-editor?saved=1')
    saved=load_sections(); defaults=default_sections()
    body='<p style="background:#e8ffe8;color:#087008;padding:12px;border-radius:12px;font-weight:900;text-align:center">✅ Saved & Published</p>' if request.args.get('saved') else ''
    nav=''.join([f'<a href="#edit-{k}" style="background:#111;color:#FFCC02;padding:8px 12px;border-radius:18px;font-size:12px;font-weight:800;text-decoration:none">{t}</a>' for k,t in SECTIONS])
    for key,title in SECTIONS:
        val=saved.get(key) or defaults.get(key,'')
        val=val.replace('&','&amp;').replace('<','&lt;')
        body+=f'''<div id="edit-{key}" style="background:#fff;border-radius:18px;padding:20px;margin:18px 0;box-shadow:0 3px 14px rgba(0,0,0,.07);border-top:4px solid #FFCC02">
        <h2 style="margin:0 0 6px">{title}</h2>
        <p style="color:#666;font-size:12px;margin:0 0 10px">Edit the words. Do not delete &lt;tags&gt; like &lt;h2&gt; &lt;p&gt; &lt;div&gt;.</p>
        <textarea name="sec_{key}" rows="14" style="width:100%;padding:12px;border:1.5px solid #ddd;border-radius:12px;font-family:monospace;font-size:12px;box-sizing:border-box">{val}</textarea>'''
        if key=='documents':
            docs_html=''.join([f'<p>📎 <a href="/about-docs/{d["id"]}">{d["name"]}</a> <label style="color:red"><input type="checkbox" name="delete_docs" value="{d["id"]}"> Delete</label></p>' for d in load_docs()])
            body+=f'''<label style="font-weight:900;display:block;margin:16px 0 6px">📎 Upload PDF / Word (max 5MB each)</label>
            <input type="file" name="documents_files" accept=".pdf,.doc,.docx" multiple style="width:100%;padding:12px;border:1.5px dashed #999;border-radius:12px;box-sizing:border-box">{docs_html}'''
        body+='</div>'
    return f'''<html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>About Us Admin</title></head>
    <body style="font-family:Arial;background:#f4f4f4;margin:0">
    <div style="background:#000;color:#FFCC02;padding:16px;text-align:center"><h1 style="margin:0">ℹ️ ABOUT US ADMIN</h1><p style="color:#fff;font-size:12px">Same structure as visitor page, here editable</p></div>
    <div style="display:flex;gap:8px;overflow-x:auto;padding:12px;background:#fff;position:sticky;top:0">{nav}</div>
    <form method="POST" enctype="multipart/form-data" style="max-width:1050px;margin:auto;padding:14px">
    {body}
    <div style="background:#fff;border-radius:18px;padding:20px">
    <label style="font-weight:900">Admin Password</label>
    <input type="password" name="password" required style="width:100%;padding:13px;border:1.5px solid #ddd;border-radius:12px;box-sizing:border-box;margin-top:8px">
    <button style="width:100%;background:#000;color:#FFCC02;padding:15px;border:none;border-radius:12px;font-weight:900;margin-top:14px">💾 SAVE & PUBLISH</button>
    </div></form></body></html>'''
