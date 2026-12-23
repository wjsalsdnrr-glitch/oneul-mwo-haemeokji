# 뮤즈가 채운 시트 '와인' 탭(JSON) → 앱이 읽는 wines.json. 쓰는 법: python3 wines.py 시트.json ../pub/wines.json
import json,re,sys,hashlib,collections
COLS=['이름','종류','나라','품종','판매가','정가','가격 확인일','가격 주소','단맛','산미','타닌','바디','향','맛','여운','어울리는 요리','출처','확인일','주의']
import os,statistics
# 클로드가 데일리샷 맛 막대를 재서 얻은 점수. 시트가 비어 있는 칸에만 쓴다
BAR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'taste.json')
BAR=json.load(open(BAR,encoding='utf-8')) if os.path.exists(BAR) else {}
PHOTO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'photo.json')
PHOTO=json.load(open(PHOTO,encoding='utf-8')) if os.path.exists(PHOTO) else {}
VIV=os.path.join(os.path.dirname(os.path.abspath(__file__)),'vivino.json')
VIV=json.load(open(VIV,encoding='utf-8')) if os.path.exists(VIV) else {}
def load(f):
    J=json.load(open(f,encoding='utf-8'))
    if isinstance(J,list) and J and isinstance(J[0],dict):return J
    R=J['values'] if isinstance(J,dict) else J
    h=[str(x).strip() for x in R[0]];miss=[c for c in COLS if c not in h]
    if miss:sys.exit(f'멈춤: 시트 첫 줄에 {miss} 칸이 없어요')
    return [v for v in ({c:str(r[h.index(c)]) if c in h and h.index(c)<len(r) else '' for c in COLS+['사진','보틀벙커','비비노 점수','비비노 평가 수']} for r in R[1:]) if v['이름'].strip()]
V=load(sys.argv[1])
# 보틀벙커 주소는 두 가지 모양(/products/번호, /product?item_cd=번호)이 섞여 온다. 앱이 읽는 뒤쪽 모양으로 맞춘다
for v in V:
    for c in('보틀벙커','출처','가격 주소'):v[c]=re.sub(r'(https?://(?:www\.)?bottlebunker\.co\.kr)/products/(\d+)',r'\1/product?item_cd=\2',v[c])
SITE=[('kihya.com','키햐'),('dailyshot.co','데일리샷'),('rudawine.com','루다와인'),('bottlebunker','보틀벙커'),('wine21.com','와인21'),('wadossi.com','와도씨')]
KIND={'소고기':'beef','고기 파스타':'ragu','돼지고기':'pork','해산물':'sea','매운 음식':'spicy','디저트':'sweet'}
# 클로드가 데일리샷 막대를 직접 재서 확인한 값(2026-12-23). 시트가 미확인이거나 한 곳 값만 있을 때 쓴다
FIX={'킬리카눈더래키쉬라즈':[1,[2,3],[3,4],[3,4]],'1865셀렉티드빈야드메를로':[1,3,3,4],'엠샤푸티에마리우스루즈':[1,3,3,3],
 # 사용자가 보낸 보틀벙커 앱 화면(2026-12-23)
 '로버트오틀리시그니처까베르네소비뇽':[1,2,4,5]}
NOTE={'몬테스알파메를로':'타닌 점수는 높지만 질감은 부드럽다고 소개돼 있어요.','킬리카눈더래키쉬라즈':'산미, 타닌, 바디는 두 곳의 점수가 달라 범위로 적었어요. 데일리샷은 산미가 낮다고 소개해요.','롱반캘리포니아까베르네소비뇽':'2019년산을 달다고 적은 시음평이 있어요. 달지 않은 와인을 찾는다면 확인해 보세요.'}
# 사이트마다 값이 다른 것을 클로드가 직접 확인한 경우(가격대 계산용)
PRICE={'몬테스알파메를로':[31900,40900],'킬리카눈더래키쉬라즈':[19900,29900]}
key=lambda n:re.sub(r'[\W_]','',n).lower()
site=lambda u:next((n for h,n in SITE if h in u),'')
def clean(u):
    u=u.strip()
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+/[^\s"<>]*',u):return ''
    b,_,q=u.partition('?');q='&'.join(x for x in q.split('&') if x and not x.startswith('utm_'));return b+('?'+q if q else '')
def num(x):
    x=x.strip().replace('∼','~').replace('-','~')
    m=re.fullmatch(r'(\d(?:\.5)?)(?:~(\d(?:\.5)?))?',x)
    if not m:return None
    a=float(m[1]);b=float(m[2]) if m[2] else a
    if not(0<=a<=b<=5):return None
    i=lambda v:int(v) if v==int(v) else v
    return i(a) if a==b else [i(a),i(b)]
out=[];seen={};bad=[]
for v in V:
    n=v['이름'].strip();k=key(n)
    if k in seen:bad.append(('같은 이름',n));continue
    if v['종류'] not in('레드','화이트','로제','스파클링'):bad.append(('종류',n));continue
    ps0=[int(x.replace(',','')) for x in re.findall(r'\d{1,3}(?:,\d{3})+|\d{4,}',v['판매가']) if 3000<=int(x.replace(',',''))<=9900000]+PRICE.get(k,[]);src=[]
    for x in v['출처'].split('|'):
        a,_,u=x.strip().partition('=');u=clean(u)
        if a:src.append([a.strip(),u] if u else [a.strip()])
    if not src:bad.append(('출처 없음',n));continue
    w={'id':hashlib.md5(k.encode()).hexdigest()[:8],'n':n,'y':v['종류'],'f':v['나라'].strip(),'g':v['품종'].strip()}
    if ps0:w['w']=ps0[0] if min(ps0)==max(ps0) else [min(ps0),max(ps0)]
    pu=clean(v['가격 주소']);ps=site(pu) or (re.search(r'가격 확인처: *([^;.,]+)',v['주의']) or [0,''])[1].strip() or ('보틀벙커' if '보틀벙커' in v['주의'] else '')
    if ps:w['s']=[ps,pu] if pu else [ps]
    w['d']=next((x.strip() for x in(v['가격 확인일'],v['확인일']) if re.fullmatch(r'20\d\d-\d\d-\d\d',x.strip())),'')
    if not w['d']:bad.append(('확인일',n));continue
    p=FIX.get(k) or [num(v[x]) for x in('단맛','산미','타닌','바디')]
    # 산미·바디 0은 '없다'가 아니라 출처에서 안 적은 것이다. 그런 와인은 다른 0도 믿지 않는다
    if 0 in(p[1],p[3]):p=[None if x==0 else x for x in p]
    if k not in FIX and k in BAR:p=[b if a is None else a for a,b in zip(p,BAR[k])]
    if any(x is not None for x in p):w['p']=p
    for a,b in(('a','향'),('t','맛'),('e','여운')):
        if v[b].strip() and v[b].strip()!='미확인':w[a]=v[b].strip()
    K=[KIND[x.strip()] for x in v['어울리는 요리'].split(',') if x.strip() in KIND]
    if K:w['k']=K
    # 사진: 뮤즈가 만든 그림의 드라이브 주소. 드라이브 주소가 아니면 쓰지 않는다
    ph=v.get('사진','').strip().replace(' ','%20').replace('.cloudfront.net/media/core/thumbnail/','.cloudfront.net/media/core/product/thumbnail/');m=re.match(r'https://drive\.google\.com/(?:thumbnail\?(?:[^#]*&)?id=|file/d/|uc\?(?:[^#]*&)?id=|open\?id=)([\w-]{20,60})',ph)
    if m:w['i']=m[1]
    elif re.fullmatch(r'https://[A-Za-z0-9.-]+/[^\s"<>\\]{4,1200}',ph) and not re.search(r'goods_view|/m/item/|\.html?($|\?)',ph):w['i']=ph
    elif ph:bad.append(('사진 주소',n))
    # 보틀벙커 상품 주소(있으면 앱에서 그 상품으로 바로 간다)
    bb=v.get('보틀벙커','').strip() or next((u for u in[pu]+[x[1] for x in src if len(x)>1] if 'bottlebunker.co.kr/product?item_cd=' in u),'')
    bb=re.sub(r'^https?://(?:www\.)?bottlebunker\.co\.kr/product\?(?:[^#]*&)?item_cd=(\d+).*',r'https://www.bottlebunker.co.kr/product?item_cd=\1',bb)
    if re.fullmatch(r'https://www\.bottlebunker\.co\.kr/product\?item_cd=\d{6,14}',bb):w['b']=bb
    elif bb:bad.append(('보틀벙커 주소',n))
    # 사용자가 직접 보내 준 사진(tools/photo.json)이 있으면 그것을 먼저 쓴다
    # 빈 값이면 다른 와인 사진이 들어 있던 것이라 시트의 사진을 쓰지 않는다
    if w['id'] in PHOTO:
        w.pop('i',None)
        if PHOTO[w['id']]:w['i']=PHOTO[w['id']]
    # 비비노 평점(1~5)과 평가한 사람 수. 둘 다 있어야 쓴다
    a,b=v.get('비비노 점수','').strip(),re.sub(r'[,\s명개]','',v.get('비비노 평가 수',''))
    # 뮤즈는 '주의' 칸에 'Vivino 4.1점 (평가 7,978개)'처럼 적는다. 점수로 읽고 주의 문구에서는 뺀다
    q=re.search(r'(?:Vivino|비비노)\s*([1-5](?:\.\d)?)\s*점[^\d]*([\d,]+)\s*개',v['주의'],re.I)
    if q and not a and not b:a,b=q[1],q[2].replace(',','')
    # 점수만 있고 평가 수를 모르면 0으로 둔다(앱은 점수만 보여 준다)
    q0=re.search(r'(?:Vivino|비비노)\s*([1-5](?:\.\d)?)\s*점',v['주의'],re.I)
    if q0 and not q and not a and not b:a,b=q0[1],'0'
    # 점수 칸은 있고 평가 수 칸만 비어 있을 때도 점수는 살린다
    if a and not b:b='0'
    if re.search('vivino|비비노',v['주의'],re.I) and not a:bad.append(('비비노 문구를 못 읽음',n))
    if re.fullmatch(r'[1-5](\.\d)?',a) and float(a)<=5 and re.fullmatch(r'\d{1,8}',b):w['v']=[float(a),int(b)]
    elif a or b:bad.append(('비비노',n))
    elif w['id'] in VIV:w['v']=VIV[w['id']]
    w['r']=[x for i,x in enumerate(src) if x not in src[:i]];out.append(w);seen[k]=1
    # 알아 둘 말만 남긴다(확인 과정 메모는 뺀다)
    m=[x.strip() for x in re.split(r'(?<=[^\d])[.;]\s*',v['주의']) if x.strip() and not re.search(r'(?i)vivino|비비노|확인|숫자|품절|표기|제시|그림|판매처|재고|가격대|대체|부족분|과 다름|와 다름',x)]
    if k in NOTE:w['m']=NOTE[k]
    elif m:w['m']='. '.join(m)
# 점수가 없는 칸은 앱에 '미확인'으로 둔다(2026-12-23 사용자 결정: 짐작한 점수는 보여 주지 않는다).
# 아래 짐작값(x)은 어울리는 요리를 고를 때만 쓰고 마지막에 지운다
mid=lambda x:sum(x)/2 if isinstance(x,list) else x
NM=['모스카토','소비뇽 블랑','까베르네','메를로','쉬라즈','말벡','샤르도네','리슬링','피노 누아','템프라니요','산지오베제','진판델','브라케토']
def grape(w):
    n=lambda t:t.replace('카베르네','까베르네').replace('피노누아','피노 누아').replace('샤도네이','샤르도네').replace('시라','쉬라즈').replace('쇼비뇽','소비뇽').replace('쇼비농','소비뇽').replace('소비뇽블랑','소비뇽 블랑').replace('템프라뇨','템프라니요').replace('까베르네소비뇽','까베르네').replace('까베르네 소비뇽','까베르네')
    return re.split(r'[,(/]',n(w['g']))[0].strip() or next((x for x in NM if x in n(w['n'])),'')
# 단 와인과 달지 않은 와인은 서로의 점수로 짐작하지 않는다
sweet=lambda w:bool(re.search('모스카토|브라케토|스위트|드미|아마빌레|달콤|달달',' '.join([w['n'],w['g'],w.get('t',''),w.get('e','')])))
# 포트·소테른·아이스와인 같은 디저트 와인은 보통 와인 점수로 짐작하면 크게 틀린다. 아예 짐작하지 않는다
dessert=lambda w:bool(re.search(r'포트(?!리스)|LBV|소테른|아이스 ?와인|에센치아|아쑤|귀부|스위트|레이트 ?하베스트|셰리|마데이라|빈 ?산토',w['n']+' '+w['g'])) or w['g'].startswith('캠벨')
def guess(w,i):
    if dessert(w):return None
    A=[o for o in out if o['y']==w['y'] and sweet(o)==sweet(w) and not dessert(o) and o.get('p') and o['p'][i] is not None]
    G=[mid(o['p'][i]) for o in A if grape(w) and grape(o)==grape(w)]
    if len(G)<3:G=[mid(o['p'][i]) for o in A]
    if len(G)<3:return None
    v=int(statistics.median(G)*2+.5)/2;return int(v) if v==int(v) else v
for w in out:
    p=w.get('p') or [None]*4
    x=[guess(w,i) if p[i] is None and not(i==2 and w['y']!='레드') else None for i in range(4)]
    if any(a is not None for a in x):w['x']=x
# 어울리는 요리: 맛 점수(없으면 예상)·종류·품종을 tools/pairing.py의 기준과 견준다. 시트에 적힌 요리는 같은 묶음에 점수를 더한다
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pairing import D,HINT
def norm(t):
    for a,b in [('카베르네','까베르네'),('피노누아','피노 누아'),('샤도네이','샤르도네'),('시라','쉬라즈'),('쇼비뇽','소비뇽'),('쇼비농','소비뇽'),('소비뇽블랑','소비뇽 블랑'),('템프라뇨','템프라니요'),('피노그리','피노 그리'),('그리지오','그리'),('멀롯','메를로'),('멜롯','메를로'),('멜로','메를로'),('슈넹','슈냉'),('포르토','포트'),('블랑드블랑','블랑 드 블랑')]:t=t.replace(a,b)
    return t
T={'레드':'R','화이트':'W','로제':'O','스파클링':'S'}
def pair(w,ease=1):
    p=w.get('p') or [None]*4;x=w.get('x') or [None]*4;v=[mid(a) if a is not None else mid(b) if b is not None else None for a,b in zip(p,x)]
    if v[2] is None and w['y']!='레드':v[2]=1
    name=norm(w['n']+' '+w['g']);hint={HINT[k] for k in w.get('k',[])};L=[]
    for i,(c,g,_,ty,sw,ac,ta,bo,gr,_) in enumerate(D):
        if T[w['y']] not in ty:continue
        d=[0 if q is None or a is None else max(0,q[0]-a,a-q[1]) for q,a in zip((sw,ac,ta,bo),v)]
        gm=bool(re.search(gr,name));lim=(1 if gm else .5)*ease
        if max(d)>lim or d[0]>.5*ease or sum(d)>1.5*ease:continue
        L.append((-(3-sum(d)*1.4+(1.6 if gm else 0)+(.9 if g in hint else 0)-.25*ty.index(T[w['y']])),i,c,g))
    L.sort();o=[];n=collections.Counter()
    for _,_,c,g in L:
        if n[g]<4 and len(o)<12:o.append(c);n[g]+=1
    return o
for w in out:
    c=pair(w)
    for e in (1.6,2.4,4):
        if len(c)<3:c=pair(w,e)   # 점수가 유난한 와인은 기준을 조금씩 풀어 가장 가까운 요리를 찾는다
    if c:w['c']=c
for w in out:w.pop('x',None)
old=0
try:old=len(json.load(open(sys.argv[2],encoding='utf-8'))['w'])
except Exception:pass
if len(out)<max(1,old*.9):sys.exit(f'멈춤: 와인이 {old}종에서 {len(out)}종으로 줄었어요. 시트를 확인해 주세요')
json.dump({'d':max(w['d'] for w in out),'D':[[d[0],d[1],d[2],d[9]] for d in D],'w':out},open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(out),'종, 뺀 것',bad,'점수',sum('p' in w for w in out),'요리 없음',[w['n'] for w in out if 'c' not in w][:30],'사진',sum('i' in w for w in out),'비비노',sum('v' in w for w in out),'가격 출처 없음',sum('s' not in w for w in out),'메모',[(w['n'],w['m']) for w in out if 'm' in w][:12])
