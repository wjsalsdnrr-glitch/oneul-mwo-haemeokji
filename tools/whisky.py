# 뮤즈가 채운 시트 '위스키' 탭(JSON) → 앱이 읽는 whisky.json. 쓰는 법: python3 -I tools/whisky.py 시트.json whisky.json
import json,re,sys,hashlib,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pairing import D
from whisky_ko import ko
COLS=['이름','영문 이름','종류','나라','지역','숙성','오크통','도수','용량','판매가','가격 확인일','가격 주소','향','맛','여운','별점','리뷰 수','사진','출처','확인일','주의','보틀벙커']
J=json.load(open(sys.argv[1],encoding='utf-8'))
if isinstance(J,list) and J and isinstance(J[0],dict) and 'text' in J[0]:J=json.loads(J[0]['text'])
R=J['values'] if isinstance(J,dict) else J
h=[str(x).strip() for x in R[0]];miss=[c for c in COLS if c not in h]
if miss:sys.exit(f'멈춤: 시트 첫 줄에 {miss} 칸이 없어요')
V=[{c:str(r[h.index(c)]).strip() if h.index(c)<len(r) else '' for c in COLS} for r in R[1:]];V=[v for v in V if v['이름']]
# 같은 술이 다른 표기로 두 번 든 것: 뒤엣것을 앞엣것에 합치고 앞엣것의 빈칸만 채운다
BADP=set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'whisky_bad.json'))).values())
SAME={'듀어스 더블 더블 21년':'듀어스 21년','베이즐 헤이든':'바질헤이든','토고우치 프리미엄':'토고우치 블렌디드 프리미엄 위스키','에반 윌리엄스 보틀드 인 본드':'에반 윌리엄스 바틀 인 본드','카드후 12년':'카듀 12년','올드 포레스터 1910':'올드 포레스터 1910 올드 파인 위스키','1792 바틀 인 본드':'1792 보틀드 인 본드','믹터스 US*1 토스티드 배럴 피니시 버번':'믹터스 토스티드 배럴 피니시 버번','앤젤스 엔비 트리플 오크':'엔젤스 엔비 트리플 오크','엔젤스 엔비 포트 캐스크 피니시':'앤젤스 엔비 포트 캐스크 피니시','우드포드 리저브 켄터키 스트레이트 휘트 위스키':'우드포드 리저브 휘트','안녹 12년':'아녹 12년','1792 스윗 위트':'1792 스위트 위트','옐로 스팟 12년':'옐로우 스팟 12년','라프로익 오크 셀렉트':'라프로익 셀렉트','글렌스코샤 빅토리아나 CS':'글렌스코시아 빅토리아나','글렌스코샤 더블 캐스크':'글렌스코시아 더블 캐스크','틸링 싱글몰트 아이리시 위스키':'틸링 싱글몰트','티모러스 비스티':'티머러스 비스티','산토리 로얄':'산토리 로얄 위스키','켄터키 아울 콘피스케이티드':'켄터키 아울 컨피스케이티드','글렌피딕 23년 그랑 크루':'글렌피딕 그랑 크루 23년','에즈라 브룩스 99':'에즈라 99','시바스리갈 XV':'시바스리갈 15년','헨리 맥케나 10년 싱글배럴':'헨리 맥케나 10년','믹터스 토스티드 배럴 피니시':'믹터스 토스티드 배럴 피니시 버번','잭 다니엘스 본디드':'잭 다니엘스 100 프루프 보틀 인 본드'}
BY={v['이름']:v for v in V};PAIR=(('판매가','가격 확인일','가격 주소','용량'),('별점','리뷰 수'));merged=[]
for a,b in SAME.items():
    if a in BY and b in BY:
        x,y=BY[a],BY[b];merged.append(a)
        if y['가격 주소']=='' and x['가격 주소']:y['출처']=x['출처']+(' | '+y['출처'] if y['출처'] else '')
        for g in PAIR:
            if not y[g[0]]:
                for c in g:y[c]=x[c] or y[c]
        for c in ('지역','숙성','오크통','도수','향','맛','여운','사진','보틀벙커'):y[c]=y[c] or x[c]
V=[v for v in V if v['이름'] not in merged]
# 스코틀랜드의 '아일랜드'는 나라 아일랜드와 헷갈려서 '섬 지역'으로, 대만의 '이란'은 '이란현'으로
ZN={'아일라섬':'아일라','난터우':'난토우','방갈로르':'벵갈루루','효고 아카시':'효고','효고현 아카시시':'효고','사이타마현 치치부':'사이타마','미야기현':'미야기','시즈오카현 고텐바':'시즈오카','시가 나가하마':'시가','오크니':'오크니섬','오크니 제도':'오크니섬','웨스트 하일랜드':'하이랜드'}
def zone(f,z):return '섬 지역' if f=='스코틀랜드' and z=='아일랜드' else '이란현' if f=='대만' and z=='이란' else ZN.get(z,z)
SITE={'dailyshot':'데일리샷','kihya':'키햐','bottlebunker':'보틀벙커'};miss_ko=[]
# 맛은 점수로 짐작하지 않는다. 판매처 노트의 향·맛·여운 세 칸 중 몇 칸에 그 맛 낱말이 나오는지만 센다(0~3)
AX=[r'달콤|달달|꿀|캐러멜|카라멜|토피|버터스카치|바닐라|시럽|설탕|초콜릿|초코|브륄레|퍼지|마시멜로|메이플|당밀|커스터드|누가|스위트',
 r'과일|과실|과육|(?:^|[\s,])배(?:$|[\s,])|사과|오렌지|레몬|시트러스|감귤|귤|자몽|라임|베리|체리|자두|복숭아|살구|건포도|무화과|파인애플|바나나|망고|열대|핵과|포도|멜론|대추|프룬|멀베리|커런트|마멀레이드',
 r'스모|피트|훈연|훈제|연기|모닥불|장작|요오드|소독|타르|바비큐|(?:^|[\s,])재(?:$|[\s,])|숯|약품',
 r'스파이|후추|계피|시나몬|생강|진저|육두구|넛맥|넛멕|정향|클로브|향신료|호밀|아니스|매콤|알싸']
# 요리 짝: 맛 낱말과 술 종류로 고른다. [맞는 조건(달콤,과일,스모키,스파이시,종류) → 요리들, 까닭]
G=[(lambda s,f,k,p,y:k>=1 and 2+k,'beefbbq lamb steak ribs sausage ham samgyup oyster eel fish salmon duck cheese','연기 향이 나는 위스키는 불에 굽거나 훈제한 음식, 짭짤한 음식과 잘 이어져요.'),
 (lambda s,f,k,p,y:(y=='버번' or s>=2) and (2 if y=='버번' else 1)+s*.6,'galbi bulgogi yangnyeom burger fried jokbal jjimdak pizza ribs porksteak','달콤한 바닐라, 캐러멜 맛이 달고 짭짤한 양념과 잘 맞아요.'),
 (lambda s,f,k,p,y:k==0 and (f>=1 or y=='블렌디드') and 1+f*.6-(y=='버번'),'sashimi sushi shrimp crab clam squid tuna gejang salad bossam shabu chicksalad samgye tofu egg namul noodle japchae pajeon vongole oil pesto','과일 향이 나는 가벼운 위스키는 담백한 음식의 맛을 덮지 않아요.'),
 (lambda s,f,k,p,y:p>=1 and 1.2+p*.6,'galbijjim stew jeyuk curry mala bolognese lasagna tomato arrabbiata kimchi tteok taco thai maeun bibim mushroom roast fishjorim','향신료 맛이 나는 위스키는 양념이 진한 요리에도 밀리지 않아요.'),
 (lambda s,f,k,p,y:s>=1 and 1+s*.4,'carbonara cream risotto potato donkatsu tangsu ricebowl sandwich','부드럽고 달콤한 위스키가 고소하고 기름진 음식과 잘 어울려요.'),
 (lambda s,f,k,p,y:s>=1 and k<2 and .9+s*.5,'choco cheesecake pudding cookie icecream ricecake','달콤한 향이 디저트의 맛을 이어 줘요.'),
 (lambda s,f,k,p,y:f>=1 and k<2 and .8+f*.5,'fruitcake fruit','과일 향이 과일의 새콤달콤한 맛과 이어져요.')]
KEY={d[0]:d for d in D};WHY={}
for g in G:
    for c in g[1].split():
        assert c in KEY,c
        WHY.setdefault(c,g[2])
# 시트에 사진이 없거나 틀린 것: id → 주소(빈 값이면 시트 사진을 쓰지 않는다)
PHOTO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'whisky_photo.json');PHOTO=json.load(open(PHOTO,encoding='utf-8')) if os.path.exists(PHOTO) else {}
# 상자와 함께 찍힌 병을 오리는 법: [병이 있는 쪽, 직접 재어 준 값]
CUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'whisky_cut.json');CUT=json.load(open(CUT,encoding='utf-8')) if os.path.exists(CUT) else {}
def clean(u):
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+/[^\s"<>]*',u):return ''
    b,_,q=u.partition('?');q='&'.join(x for x in q.split('&') if x and not x.startswith('utm_'));return b+('?'+q if q else '')
key=lambda n:re.sub(r'[\W_]','',n).lower();day=lambda x:x if re.fullmatch(r'20\d\d-\d\d-\d\d',x) else ''
TY={'싱글몰트':'싱글몰트','블렌디드':'블렌디드','버번':'버번','그밖':'그 밖'};out=[];seen=set();bad=[]
for v in V:
    n=re.sub(r'\s+',' ',v['이름']);k=key(n);y=TY.get(re.sub(r'\s|위스키','',v['종류']))
    if k in seen:bad.append(('같은 이름',n));continue
    if not y:bad.append(('종류',n));continue
    src=[]
    for x in v['출처'].split('|'):
        a,_,u=x.strip().partition('=');u=clean(u.strip())
        if a:src.append([a.strip(),u] if u else [a.strip()])
    d=day(v['가격 확인일']) or day(v['확인일'])
    if not src or not d:bad.append(('출처나 확인일 없음',n));continue
    w={'id':'k'+hashlib.md5(k.encode()).hexdigest()[:8],'n':n,'y':y,'f':v['나라'],'g':v['오크통'],'d':d}
    if v['영문 이름']:w['en']=v['영문 이름']
    if v['지역']:w['z']=zone(v['나라'],v['지역'])
    o=[]
    m=re.search(r'\d{1,2}',v['숙성']);
    if m and 2<=int(m[0])<=80:
        w['ag']=int(m[0]);t=re.match(r'\d+(?:\.\d+)?~\d+(?:\.\d+)?년|\d+년 이상|\d+년·\d+년',v['숙성']);o.append((t[0] if t else m[0]+'년')+' 숙성')
    m=re.search(r'\d{2}(?:\.\d+)?',v['도수'])
    if m and 35<=float(m[0])<=75:
        w['ab']=float(m[0]);t=re.match(r'\d+(?:\.\d+)?~\d+(?:\.\d+)?%',v['도수']);o.append(t[0] if t else f'{float(m[0]):g}%')
    if re.search(r'\d',v['용량']):o.append(v['용량'].replace(' ',''))
    if o:w['o']=o
    ps=[int(x.replace(',','')) for x in re.findall(r'\d{1,3}(?:,\d{3})+|\d{4,}',v['판매가']) if 5000<=int(x.replace(',',''))<=90000000]
    if ps:w['w']=ps[0] if min(ps)==max(ps) else [min(ps),max(ps)]
    pu=clean(v['가격 주소']);pu=re.sub(r'^https://(?:dev|web|www)\.dailyshot\.co/(m/item/|blog/)',r'https://dailyshot.co/\1',pu)
    if re.match(r'https://(?:api|docs|dev)\.dailyshot',pu):pu=''
    # 가격이 없는 줄의 주소는 노트를 옮겨 온 곳이라 파는 곳으로 보이면 안 된다
    if not ps and 'dailyshot' not in pu:pu=''
    if pu:w['s']=[next((n for h_,n in SITE.items() if h_ in pu.split('/')[2]),'판매 정보'),pu]
    N=[ko(v[c],miss_ko) if v[c]!='미확인' else '' for c in ('향','맛','여운')]
    for a,t in zip(('a','t','e'),N):
        if t and t!='미확인':w[a]=t
    if any(N):
        w['p']=[sum(bool(re.search(r,t)) for t in N) for r in AX]
        if any(re.search(r'(강한|강렬한|짙은|진한) *(피트|스모키|훈연)',t) for t in N):w['p'][2]=3
    p=w.get('p')
    if p:
        S={}
        for f,cs,_ in G:
            q=f(*p,y)
            if q:
                for i,c in enumerate(cs.split()):S[c]=max(S.get(c,0),q-i*.02)
        if S:w['c']=sorted(S,key=lambda c:-S[c])[:26]
    u=v['사진'].replace(' ','%20');m=re.match(r'https://drive\.google\.com/(?:thumbnail\?(?:[^#]*&)?id=|file/d/|uc\?(?:[^#]*&)?id=|open\?id=)([\w-]{20,60})',u)
    if m:w['i']=m[1]
    elif re.fullmatch(r'https://[A-Za-z0-9.-]+/[^\s"<>\\]{4,1200}',u) and not re.search(r'/m/item/|goods_view|\.html?($|\?)',u):w['i']=u
    elif u:bad.append(('사진 주소',n))
    if w.get('i') in BADP or re.match(r'https://(?:media\.danmurphys\.com\.au|www\.elpalaciodehierro\.com|www\.icheers\.tw|contenthandler-raleys\.fieldera\.com)/',w.get('i','')):bad.append(n);w.pop('i')
    b=re.sub(r'^https?://(?:www\.)?bottlebunker\.co\.kr/(?:products/|product\?(?:[^#]*&)?item_cd=)(\d+).*',r'https://www.bottlebunker.co.kr/product?item_cd=\1',v['보틀벙커'])
    if re.fullmatch(r'https://www\.bottlebunker\.co\.kr/product\?item_cd=\d{6,14}',b):w['b']=b
    a,c=v['별점'],re.sub(r'[,\s명개]','',v['리뷰 수'])
    if re.fullmatch(r'[1-5](\.\d+)?',a) and any('데일리샷' in x[0] or 'dailyshot' in x[-1] for x in src+[['',v['가격 주소']]]):w['v']=[float(a),int(c) if c.isdigit() else 0]
    # '그 밖'은 어떤 술인지, 나머지는 마시는 사람이 알아 둘 말만 남긴다(확인 과정 메모는 뺀다)
    if y=='그 밖':
        t=v['주의']+' '+n
        k_=next((b for a_,b in (('싱글 팟 스틸','아이리시 싱글 팟 스틸'),('아메리칸 싱글몰트','아메리칸 싱글몰트'),('그레인','그레인 위스키'),('아메리칸 위스키','아메리칸 위스키'),('휘트','밀 위스키'),('라이','라이 위스키'),('테네시','테네시 위스키'),('아이리시','아이리시 위스키'),('잭 다니엘스','테네시 위스키')) if a_ in t),'아이리시 위스키' if v['나라']=='아일랜드' else '')
        if k_:w['o']=[k_]+w.get('o',[])
    ms=[b for a_,b in (('블렌디드 몰트','블렌디드 몰트'),('블렌디드 그레인','블렌디드 그레인'),('단종','단종된 제품'),('리큐르,|리큐르$','위스키에 단맛을 더한 리큐르'),('싱글 캐스크로 병마다','병마다 도수가 달라요'),('(배치|배럴)(마다|별).*도수','배치마다 도수가 달라요'),('면세','면세점 전용')) if re.search(a_,v['주의'])]
    if ms:w['m']=', '.join(ms)
    if w['id'] in PHOTO:
        w.setdefault('i',PHOTO[w['id']])
    if 'i' in w and CUT.get(w['id'],[0,0,0])[2]==w['i']:w['h']=[x for x in CUT[w['id']][:2] if x]
    w['r']=src;seen.add(k);out.append(w)
# 기본 순서: 사진이 있는 것, 별점·가격이 있는 것, 맛이 적힌 것이 먼저. 나머지는 시트 순서 그대로
out.sort(key=lambda w:('i' not in w,'v' not in w and 'w' not in w,'p' not in w))
old=0
try:old=len(json.load(open(sys.argv[2],encoding='utf-8'))['w'])
except Exception:pass
if len(out)<old*.9:sys.exit(f'멈춤: 위스키가 {old}종에서 {len(out)}종으로 줄었어요. 시트를 확인해 주세요')
json.dump({'d':max([w['d'] for w in out] or ['']),'D':[[d[0],d[1],d[2],WHY[d[0]]] for d in D if d[0] in WHY],'w':out},open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(out),'종, 합친 것',len(merged),'뺀 것',bad,'옮기지 못한 말',miss_ko,'노트 없음',sum('p' not in w for w in out),'사진 없음',sum('i' not in w for w in out),'짝 없음',sum('c' not in w for w in out),'오린 사진',sum('h' in w for w in out))
for w in out[:6]:print(w['n'],w.get('p'),w.get('o'),w.get('c',[])[:6])
