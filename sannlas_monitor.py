import os, json, hashlib, datetime, requests
import xml.etree.ElementTree as ET
DATABASE_URL = os.environ.get('DATABASE_URL','').replace('postgres://','postgresql://',1)
def get_conn():
    try:
        import psycopg; return psycopg.connect(DATABASE_URL, sslmode='require', connect_timeout=8)
    except:
        import psycopg2; return psycopg2.connect(DATABASE_URL, sslmode='require', connect_timeout=8)
def kv_get(key, default):
    try:
        conn=get_conn(); cur=conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key=%s LIMIT 1",(key,))
        row=cur.fetchone(); cur.close(); conn.close()
        if not row: return default
        d=row[0]; return json.loads(d) if isinstance(d,str) else d
    except Exception as e:
        print('kv_get',key,e); return default
def kv_set(key, value):
    conn=get_conn(); cur=conn.cursor()
    cur.execute("INSERT INTO kv_store(key,data) VALUES(%s,%s) ON CONFLICT(key) DO UPDATE SET data=EXCLUDED.data",(key,json.dumps(value)))
    conn.commit(); cur.close(); conn.close()
DEFAULT_SOURCES=[
 {"id":"google_news_ug","name":"Google News Uganda","department":"current_affairs","type":"rss","url":"https://news.google.com/rss/search?q=Uganda&hl=en-UG&gl=UG&ceid=UG:en","enabled":True},
 {"id":"bou","name":"Bank of Uganda","department":"economics","type":"page","url":"https://www.bou.or.ug","enabled":True},
 {"id":"ubos","name":"UBOS","department":"economics","type":"page","url":"https://www.ubos.org","enabled":True},
 {"id":"ura","name":"URA","department":"law_governance","type":"page","url":"https://ura.go.ug","enabled":True},
 {"id":"maif","name":"Ministry of Agriculture","department":"agriculture","type":"page","url":"https://www.agriculture.go.ug","enabled":True},
 {"id":"gn_business","name":"Google News Business Uganda","department":"business","type":"rss","url":"https://news.google.com/rss/search?q=Uganda+business+OR+trade+OR+market&hl=en-UG&gl=UG&ceid=UG:en","enabled":True},
 {"id":"gn_agriculture","name":"Google News Agriculture Uganda","department":"agriculture","type":"rss","url":"https://news.google.com/rss/search?q=Uganda+agriculture+OR+coffee+OR+maize&hl=en-UG&gl=UG&ceid=UG:en","enabled":True},
 {"id":"gn_health","name":"Google News Health Uganda","department":"health","type":"rss","url":"https://news.google.com/rss/search?q=Uganda+health+OR+hospital+OR+vaccine&hl=en-UG&gl=UG&ceid=UG:en","enabled":True},
 {"id":"gn_education","name":"Google News Education Uganda","department":"education","type":"rss","url":"https://news.google.com/rss/search?q=Uganda+education+OR+university+OR+school&hl=en-UG&gl=UG&ceid=UG:en","enabled":True},
 {"id":"gn_sports","name":"Google News Sports Uganda","department":"sports","type":"rss","url":"https://news.google.com/rss/search?q=Uganda+sports+OR+football&hl=en-UG&gl=UG&ceid=UG:en","enabled":True},
]
def fetch(source):
    r=requests.get(source['url'],timeout=(3,8),headers={'User-Agent':'Mozilla/5.0 SannlasMonitor'})
    r.raise_for_status()
    if source['type']=='rss':
        items=ET.fromstring(r.text).findall('.//item')[:10]
        return [{'title':i.findtext('title') or '','url':i.findtext('link') or source['url']} for i in items]
    import re
    title=re.search(r'<title[^>]*>(.*?)</title>',r.text,re.I|re.S)
    body=re.sub(r'<(script|style|noscript)[^>]*>.*?</\1>',' ',r.text,flags=re.I|re.S)
    text=re.sub(r'<[^>]+>',' ',body); text=' '.join(text.split())
    text=' '.join(w for w in text.split() if not any(c in w for c in '{}();=<>'))[:500]
    if len(text)<80: return []
    return [{'title':(title.group(1).strip() if title else source['name']),'url':source['url'],'snippet':text}]
def main():
    today=datetime.date.today().isoformat()
    if kv_get('ai_monitor_enabled.json',True) is False:
        print('Monitor disabled by kill switch'); return
    saved={s['id']:s for s in kv_get('ai_sources.json',[]) if isinstance(s,dict)}
    sources=[{**d,**saved.get(d['id'],{})} for d in DEFAULT_SOURCES]
    sources+=[s for i,s in saved.items() if i not in {d['id'] for d in DEFAULT_SOURCES}]
    candidates=kv_get('ai_candidates.json',[])
    known={c.get('hash') for c in candidates}
    new=0; errors={}
    for s in sources:
        if not s.get('enabled',True): continue
        try:
            for item in fetch(s):
                h=hashlib.sha256((item['url']+item['title']).encode()).hexdigest()[:16]
                if h in known: continue
                known.add(h); new+=1
                candidates.append({'id':'c_'+h,'hash':h,'source_id':s['id'],'source_name':s['name'],'department':s['department'],'title':item['title'][:200],'summary_draft':item.get('snippet',item['title'])[:500],'source_url':item['url'],'collected_at':today,'status':'pending'})
            s['last_checked']=today
        except Exception as e:
            errors[s['id']]=str(e)[:200]
    kv_set('ai_sources.json',sources); kv_set('ai_candidates.json',candidates[-500:])
    kv_set('ai_fetch_log.json',{'run_at':today,'checked':len(sources),'new_candidates':new,'errors':errors})
    print(f"Checked {len(sources)}, new {new}, errors {errors}")
if __name__=='__main__': main()
