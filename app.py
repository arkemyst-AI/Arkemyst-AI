import os, json, hmac, hashlib, logging, re, time, threading
from pathlib import Path
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024
logging.basicConfig(level=logging.INFO)
BASE = Path(__file__).resolve().parent
KB = json.loads((BASE / 'knowledge.json').read_text(encoding='utf-8'))
LANGS = {'th':'🇹🇭 ไทย','lo':'🇱🇦 ລາວ','zh':'🇨🇳 中文','my':'🇲🇲 မြန်မာ','en':'🇬🇧 English','ko':'🇰🇷 한국어','vi':'🇻🇳 Tiếng Việt'}
SERVICES = {'nipt':'🧬 NIPT Genome Wide','allergy':'🌿 Allergy 107','hpv':'🎗️ HPV & LBC','dna':'🔬 DNA Testing'}
TOKEN = os.getenv('PAGE_ACCESS_TOKEN','')
VERIFY = os.getenv('VERIFY_TOKEN','')
SECRET = os.getenv('APP_SECRET','')
VERSION = os.getenv('GRAPH_API_VERSION','').strip()
PAGE = os.getenv('PAGE_ID','me').strip()
WA = re.sub(r'\D','',os.getenv('WHATSAPP_NUMBER','66959535549'))
LOGO = os.getenv('LOGO_URL','')
IMAGES = {s:os.getenv(s.upper()+'_IMAGE_URL','') for s in SERVICES}
POOL = ThreadPoolExecutor(max_workers=4)
SLOTS = threading.BoundedSemaphore(64)
LOCK = threading.Lock()
SEEN = OrderedDict()
# Bounded, temporary delivery deduplication; no chat history is written to disk.

def ready():
    return bool(TOKEN and VERIFY and SECRET and re.fullmatch(r'v\d+\.\d+',VERSION))

def send(psid, message):
    if not ready():
        raise RuntimeError('Missing configuration')
    r = requests.post(f'https://graph.facebook.com/{VERSION}/{PAGE}/messages',
        headers={'Authorization':'Bearer '+TOKEN},
        json={'recipient':{'id':psid},'messaging_type':'RESPONSE','message':message},timeout=(4,12))
    if not r.ok:
        try: code = r.json().get('error',{}).get('code','unknown')
        except ValueError: code = 'unknown'
        app.logger.warning('Send failed HTTP=%s Graph code=%s',r.status_code,code)
        return False
    return True

def qr(label,payload):
    # Messenger quick replies permit up to 20 characters in a title.
    return {'content_type':'text','title':label[:20],'payload':payload}

def text(psid, message, buttons=()):
    body={'text':message}
    if buttons: body['quick_replies']=[qr(*b) for b in buttons][:13]
    return send(psid,body)

def image(psid,url):
    if urlparse(url).scheme=='https' and urlparse(url).netloc:
        try: send(psid,{'attachment':{'type':'image','payload':{'url':url,'is_reusable':True}}})
        except requests.RequestException: app.logger.warning('Optional image unavailable')

def language(psid, logo=False):
    if logo: image(psid,LOGO)
    return text(psid,'🌐 Arkemyst AI | Select language / เลือกภาษา',[(v,'LANG:'+k) for k,v in LANGS.items()])

def nav(lang,service=None):
    u=KB[lang]['ui']
    out=[]
    if service: out.append(('↩ '+u['back'],f'SVC:{lang}:{service}'))
    out.extend([('🏠 '+u['home'],f'HOME:{lang}'),('💬 '+u['contact'],f'CONTACT:{lang}'),('🌐 '+u['language'],'LANGS')])
    return out

def home(psid,lang):
    u=KB[lang]['ui']
    return text(psid,u['welcome']+'\n'+u['choose'],[(v,f'SVC:{lang}:{k}') for k,v in SERVICES.items()]+[(u['contact'],f'CONTACT:{lang}'),(u['language'],'LANGS')])

def service_menu(psid,lang,s,show_image=False):
    u=KB[lang]['ui']; item=KB[lang]['services'][s]
    if show_image: image(psid,IMAGES[s])
    return text(psid,SERVICES[s]+'\n\n'+item['intro'],[(u['faq'],f'FAQ:{lang}:{s}'),(u['more'],f'MORE:{lang}:{s}')]+nav(lang))

def faq(psid,lang,s):
    u=KB[lang]['ui']; items=KB[lang]['services'][s]['faq']
    # Full questions remain visible even when the quick reply title is shortened.
    msg=SERVICES[s]+'\n'+u['faq']+'\n\n'+'\n'.join(f'{i+1}. {x["q"]}' for i,x in enumerate(items))
    return text(psid,msg,[(str(i+1)+' '+x['q'],f'ANS:{lang}:{s}:{i}') for i,x in enumerate(items)]+nav(lang,s))

def route(psid,payload):
    p=payload.split(':'); action=p[0]
    if action in ('LANGS','GET_STARTED','GET_STARTED_PAYLOAD') and len(p)==1: return language(psid,True)
    if len(p)<2 or p[1] not in KB: return language(psid)
    lang=p[1]; u=KB[lang]['ui']
    if action in ('LANG','HOME') and len(p)==2: return home(psid,lang)
    if action=='CONTACT' and len(p)==2:
        return text(psid,u['contact_text']+'\nhttps://wa.me/'+WA,nav(lang))
    if len(p)<3 or p[2] not in SERVICES: return home(psid,lang)
    s=p[2]; item=KB[lang]['services'][s]
    if action=='SVC' and len(p)==3: return service_menu(psid,lang,s,True)
    if action=='FAQ' and len(p)==3: return faq(psid,lang,s)
    if action=='MORE' and len(p)==3: return text(psid,item['more'],[(u['faq'],f'FAQ:{lang}:{s}')]+nav(lang,s))
    if action=='ANS' and len(p)==4 and p[3] in ('0','1','2','3','4'):
        answer=item['faq'][int(p[3])]
        return text(psid,'💡 '+answer['q']+'\n\n'+answer['a'],[(u['faq'],f'FAQ:{lang}:{s}')]+nav(lang,s))
    return home(psid,lang)

# A typed question is never sent to an AI or external translation service.
# Exact question/label matching is safe; otherwise offer the language menu.
def typed(psid,value):
    v=value.strip().casefold()
    if v in ('hi','hello','start','menu','สวัสดี','เริ่มต้น','เมนู','你好','ສະບາຍດີ','မင်္ဂလာပါ','안녕하세요','xin chào'): return language(psid,True)
    for lang,label in LANGS.items():
        if v in (lang,label.casefold(),label.split(' ',1)[1].casefold()): return home(psid,lang)
    matches=[]
    for lang, data in KB.items():
        for s,item in data['services'].items():
            for i,a in enumerate(item['faq']):
                if v==a['q'].casefold(): matches.append(f'ANS:{lang}:{s}:{i}')
    if len(matches)==1: return route(psid,matches[0])
    return language(psid)

def claim(mid):
    if not mid: return True
    with LOCK:
        now=time.monotonic()
        while SEEN and (next(iter(SEEN.values()))<now-3600 or len(SEEN)>=10000): SEEN.popitem(last=False)
        if mid in SEEN: return False
        SEEN[mid]=now
        return True

def handle(e,mid):
    try:
        psid=e.get('sender',{}).get('id'); msg=e.get('message',{}); post=e.get('postback',{})
        payload=post.get('payload') or msg.get('quick_reply',{}).get('payload')
        if payload: result=route(psid,payload)
        elif isinstance(msg.get('text'),str): result=typed(psid,msg['text'])
        else: result=language(psid)
        if result is False: app.logger.warning('Reply not delivered')
    except Exception as exc:
        # Avoid logging user messages, IDs, URLs with tokens or exception bodies.
        app.logger.error('Reply error: %s',type(exc).__name__)
    finally: SLOTS.release()

@app.route('/webhook',methods=['GET','POST'])
def webhook():
    if request.method=='GET':
        token=request.args.get('hub.verify_token','')
        if VERIFY and request.args.get('hub.mode')=='subscribe' and hmac.compare_digest(token.encode(),VERIFY.encode()):
            return request.args.get('hub.challenge',''),200
        return 'Forbidden',403
    raw=request.get_data()
    sig=request.headers.get('X-Hub-Signature-256','')
    expected='sha256='+hmac.new(SECRET.encode(),raw,hashlib.sha256).hexdigest()
    if not SECRET or not hmac.compare_digest(sig.encode(),expected.encode()): return 'Forbidden',403
    if not ready(): return 'Unavailable',503
    data=request.get_json(silent=True)
    if not isinstance(data,dict): return 'Bad request',400
    if data.get('object')!='page': return 'EVENT_RECEIVED',200
    for entry in data.get('entry',[]):
        for e in entry.get('messaging',[]):
            msg=e.get('message',{}); post=e.get('postback',{})
            if not e.get('sender',{}).get('id') or msg.get('is_echo') or not (msg or post): continue
            mid=msg.get('mid') or post.get('mid')
            if not SLOTS.acquire(blocking=False): return 'Busy',503
            if not claim(mid): SLOTS.release(); continue
            try: POOL.submit(handle,e,mid)
            except RuntimeError: SLOTS.release(); return 'Busy',503
    return 'EVENT_RECEIVED',200

@app.get('/')
def index(): return 'Arkemyst AI V5.0',200
@app.get('/health')
def health(): return jsonify(version='5.0',configured=ready()),200 if ready() else 503

# These routes deliberately do not invent your published legal notices.
# Copy the actual approved HTML from your existing deployment into legal/ before release.
@app.get('/privacy')
@app.get('/terms')
@app.get('/data-deletion')
def legal():
    file=BASE/'legal'/(request.path.strip('/')+'.html')
    if file.is_file(): return file.read_text(encoding='utf-8'),200,{'Content-Type':'text/html; charset=utf-8'}
    url=os.getenv(request.path.strip('/').replace('-','_').upper()+'_URL','')
    if urlparse(url).scheme=='https' and urlparse(url).netloc:
        from flask import redirect
        return redirect(url,302)
    return 'Approved policy not configured. Contact https://wa.me/'+WA,503

if __name__=='__main__':
    app.run(host='0.0.0.0',port=int(os.getenv('PORT','10000')),debug=False)
