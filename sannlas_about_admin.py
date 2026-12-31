import os, json, base64, time, re
from flask import Blueprint, request, jsonify, redirect, Response

about_admin_bp = Blueprint('about_admin', __name__)

# Same order as about-us.html
SECTIONS = [
 ('top','🔝 TOP HEADER'),('nav','🧭 NAV MENU'),('hero','🎬 HERO'),('overview','📌 OVERVIEW'),('about','🏢 ABOUT'),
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
    m=re.search(r'<header class="top">(.*?)</header>',html,re.S)
    if m: out['top']=m.group(1).strip()
    m=re.search(r'<nav class="nav">(.*?)</nav>',html,re.S)
    if m: out['nav']=m.group(1).strip()
    m=re.search(r'<section class="hero">(.*?)</section>',html,re.S)
    if m: out['hero']=m.group(1).strip()
    for key,_ in SECTIONS:
        if key in ('top','nav','hero','footer'): continue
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
    msg='<p style="background:#e8ffe8;color:#087008;padding:12px;border-radius:12px;font-weight:900;text-align:center">✅ Saved & Published</p>' if request.args.get('saved') else ''
    body=msg
    for key,title in SECTIONS:
        val=saved.get(key) or defaults.get(key,'')
        cls={'hero':'hero','footer':'footer','top':'top','nav':'nav'}.get(key,'section')
        body+=f'''
        <div style="position:relative">
          <button type="button" onclick="toggleEdit('{key}',this)" style="position:absolute;top:10px;right:10px;z-index:5;background:#FFCC02;border:2px solid #000;border-radius:50%;width:42px;height:42px;font-size:18px;cursor:pointer" title="Edit {title}">✏️</button>
          <div id="view-{key}" class="{cls}">{val}</div>
          <textarea name="sec_{key}" id="sec-{key}" style="display:none"></textarea>
        </div>'''
        if key=='documents':
            docs_html=''.join([f'<p>📎 <a href="/about-docs/{d["id"]}">{d["name"]}</a> <label style="color:red"><input type="checkbox" name="delete_docs" value="{d["id"]}"> Delete</label></p>' for d in load_docs()])
            body+=f'''<div class="section"><label style="font-weight:900">📎 Upload PDF / Word (max 5MB each)</label>
            <input type="file" name="documents_files" accept=".pdf,.doc,.docx" multiple style="width:100%;padding:12px;border:1.5px dashed #999;border-radius:12px;box-sizing:border-box;margin-top:8px">{docs_html}</div>'''
    css=''
    for path in ['templates/about-us.html','about-us.html']:
        if os.path.exists(path):
            m=re.search(r'<style>(.*?)</style>',open(path,encoding='utf-8').read(),re.S)
            if m: css=m.group(1)
            break
    return f'''<html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>About Us Admin</title>
    <style>{css}
    .editing{{outline:3px dashed #FFCC02;outline-offset:-3px}}
    .editing h1,.editing h2,.editing h3,.editing p,.editing li,.editing .card{{outline:1px dashed #bbb;cursor:text}}
    </style></head><body>
    <div style="background:#000;color:#FFCC02;padding:14px;text-align:center;position:sticky;top:0;z-index:50">
      <b>ℹ️ ABOUT US ADMIN — tap ✏️ then tap text to edit</b>
    </div>
    <form method="POST" enctype="multipart/form-data" onsubmit="syncSections()">
    <main class="wrap">{body}
    <div class="section">
      <label style="font-weight:900">Admin Password</label>
      <input type="password" name="password" required style="width:100%;padding:13px;border:1.5px solid #ddd;border-radius:12px;box-sizing:border-box;margin-top:8px">
      <button style="width:100%;background:#000;color:#FFCC02;padding:15px;border:none;border-radius:12px;font-weight:900;margin-top:14px">💾 SAVE & PUBLISH</button>
    </div></main></form>
    <script>
    function toggleEdit(key,btn){{
      var el=document.getElementById('view-'+key);
      var on=el.contentEditable!='true';
      el.contentEditable=on;
      el.classList.toggle('editing',on);
      btn.innerText=on?'✅':'✏️';
      if(on) el.focus();
    }}
    function syncSections(){{
      document.querySelectorAll('[id^="view-"]').forEach(function(el){{
        var clone=el.cloneNode(true);
        clone.querySelectorAll('.feature-pencil').forEach(function(p){{p.remove();}});
        clone.querySelectorAll('[contenteditable]').forEach(function(x){{x.removeAttribute('contenteditable');x.classList.remove('editing');}});
        document.getElementById('sec-'+el.id.replace('view-','')).value=clone.innerHTML;
      }});
    }}
    document.querySelectorAll('.card,.quote').forEach(function(el){{
      el.style.position='relative';
      var b=document.createElement('button');
      b.type='button';b.className='feature-pencil';b.innerText='✏️';
      b.style.cssText='position:absolute;top:6px;right:6px;background:#FFCC02;border:1px solid #000;border-radius:50%;width:30px;height:30px;cursor:pointer;z-index:5';
      b.onclick=function(e){{e.preventDefault();e.stopPropagation();
        var on=el.contentEditable!='true';el.contentEditable=on;
        el.classList.toggle('editing',on);b.innerText=on?'✅':'✏️';if(on)el.focus();}};
      el.appendChild(b);
    }});
    </script></body></html>'''
