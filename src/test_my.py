"""내 돈: 화면으로 적어 보고 손계산과 맞추기, 무작위 자료를 파이썬으로 따로 계산해 맞추기. python src/test_my.py [시작 끝]"""
import json,random,re,sys,calendar
from datetime import date,timedelta
from playwright.sync_api import sync_playwright
from util_test import *
F=html();SH=str(SHOTS)+'/';R=[0,0];T=date(2026,12,22)
def eq(n,a,b):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 결과',a,'| 기대',b)
N=lambda s:int(re.sub(r'[^\d-]','',s) or 0)
D=date.fromisoformat
def md(y,m,d): return date(y,m,min(d,calendar.monthrange(y,m)[1]))
def add(y,m,k): i=y*12+m-1+k;return i//12,i%12+1
ym=lambda s:tuple(map(int,s.split('-')))
def paydates(f,t,day):
    a=ym(f);o=[]
    while a<=ym(t): o.append(md(*a,day));a=add(*a,1)
    return o
def bills(t,p):
    d=D(t['date']);y,m=d.year,d.month
    while md(*add(y,m,-p['o']),p['c'])<d: y,m=add(y,m,1)
    v=t['out']-t['in'];n=t.get('mo',1) if v>0 else 1;b=v//n if n>1 else v
    return [(md(*add(y,m,i),p['d']),v-b*(n-1) if i==0 else b) for i in range(n)]
def truth(S):
    P={a['id']:a.get('pay') for a in S['accs']};dec=rest=mon=0
    for x in S['mine']:
        if x['k']=='loan':
            L=[(D(q['d']),q['v']) for q in x['log']];prev=[q for q in L if q[0]<=date(2026,1,1)][-1:];C=prev+[q for q in L if q[0]>date(2026,1,1)]
            dec+=sum(max(0,a[1]-b[1]) for a,b in zip(C,C[1:]));rest+=L[-1][1];mon+=x['amt'] if L[-1][1] else 0
        if x['k']=='inst':
            q=paydates(x['from'],x['to'],x['day']);l=[z for z in q if z>=T];rest+=len(l)*x['amt'];dec+=sum(z<T and z.year==2026 for z in q)*x['amt'];mon+=x['amt'] if l else 0
        if x['k']=='fix' and (not x['to'] or x['to']>='2026-12'): mon+=int(x['amt']/12+.5) if x['per']==12 else x['amt']
    card={}
    for t in S['txs']:
        p=P.get(t['acc'])
        if not p: continue
        B=bills(t,p);k={'priv':'priv','':'etc','skip':'etc'}.get(t['cat'],'biz')
        due=md(2026,12,p['d']);due=due if due>=T else md(2027,1,p['d'])
        for d,v in B:
            if (d.year,d.month)==(due.year,due.month): card.setdefault(k,0);card[k]+=v
        if t.get('mo',1)>1 and t['cat']=='priv' and t['out']>t['in']:
            l=[b for b in B if b[0]>=T];rest+=sum(b[1] for b in l);dec+=sum(b[1] for b in B if b[0]<T and b[0].year==2026);mon+=l[0][1] if l else 0
    ty={a['id']:a['type'] for a in S['accs']};pv=[t for t in S['txs'] if t['cat']=='priv'];sp=lambda t:t['out']-t['in'] if ty[t['acc']]=='card' else t['out']
    return dict(dec=dec,rest=rest,mon=mon,card=[card.get(k,0) for k in('priv','biz','etc')],now=sum(sp(t) for t in pv if t['date'][:7]=='2026-12'),prev=sum(sp(t) for t in pv if '2026-11-01'<=t['date']<='2026-11-22'),year=sum(sp(t) for t in pv if t['date'][:4]=='2026'))
def make(r):
    dt=lambda a=430:(T-timedelta(r.randint(0,a))).isoformat();M=lambda k:'%d-%02d'%add(2026,12,k);mine=[]
    for i in range(3):
        d=sorted({dt() for _ in range(r.randint(1,6))}|({'2026-01-01'} if r.random()<.5 else set()));v=r.randint(5,60)*1000000;L=[]
        for q in d: L.append(dict(d=q,v=v));v=max(0,v-r.choice([0,350000,1234567,-500000]))
        mine.append(dict(id=f'l{i}',k='loan',name=f'대출{i}',amt=r.choice([0,400000,512345]),day=r.randint(1,31),to='',log=L))
    for i in range(3): a=r.randint(-20,2);mine.append(dict(id=f'i{i}',k='inst',name=f'할부{i}',amt=r.randint(3,40)*10000+r.randint(0,999),day=r.choice([5,21,22,23,31]),**{'from':M(a)},to=M(a+r.randint(0,30)),log=[]))
    for i in range(3): mine.append(dict(id=f'f{i}',k='fix',name=f'보험{i}',amt=r.randint(10000,900000),day=r.randint(1,31),per=r.choice([1,12]),mon=3,to=r.choice(['',M(-1),M(0),M(5)]),log=[]))
    C=[dict(id=f'c{i}',name=f'카드{i}',bank='',last4='',type='card',pay=dict(d=r.choice([1,14,21,22,25,31]),c=r.choice([1,12,28,30,31]),o=r.choice([0,1,1,2]))) for i in range(2)];C=[c if c['pay']['o'] or c['pay']['c']<c['pay']['d'] else {**c,'pay':{**c['pay'],'o':1}} for c in C]
    X=[]
    for i in range(60):
        a=r.choice(['c0','c1','b']);v=r.randint(1000,900000);t=dict(id=f't{i}',acc=a,date=dt(),time='',desc=f'가게{r.randint(1,9)}',memo='',out=v,key='',apv='',cat=r.choice(['priv','priv','buy','cost','skip','']),job='',nox=0,**{'in':0})
        if a!='b':
            if r.random()<.3: t['mo']=r.randint(2,24)
            elif r.random()<.1: t['out']=-v
        elif r.random()<.2: t['in'],t['out']=v,0
        X.append(t)
    return dict(v=1,jobs=[],accs=[dict(id='b',name='통장',bank='',last4='',type='bank')]+C,txs=X,rules={},fmts={},mine=mine,set=dict(size=1,color=0,dark=0,tithe=1))
with sync_playwright() as p:
  b=fix(p.chromium.launch(),old=True);er=[]
  def page(w=1440,h=900): x=b.new_context(viewport=dict(width=w,height=h),offline=True,accept_downloads=True).new_page();x.set_default_timeout(5000);x.on('pageerror',lambda e:er.append(str(e)));x.goto(F);return x
  tmpW=[]
  def tmp(*a): # 잠깐 쓰는 창. 앞의 것을 닫아 메모리가 쌓이지 않게 한다
    while tmpW: tmpW.pop().context.close()
    tmpW.append(page(*a));return tmpW[0]
  hero=lambda x:[N(x.locator('.my3 b').nth(i).inner_text()) for i in(2,1,0)];S=lambda x:json.loads(x.evaluate("localStorage.getItem('job-ledger-data')"));go=lambda x:x.click('nav [data-v=my]')
  def load(x,d): x.evaluate("d=>localStorage.setItem('job-ledger-data',d)",json.dumps(d));x.reload();go(x)
  # 1. 무작위 자료
  x=page();lo,hi=map(int,sys.argv[1:3]) if len(sys.argv)>2 else (0,60)
  for s in range(lo,hi):
    d=make(random.Random(s));load(x,d);t=truth(d);eq(f'위 세 금액 {s}',hero(x),[t['dec'],t['rest'],t['mon']]);x.click('[data-a=mT][data-v=use]')
    eq(f'카드값 {s}',[x.evaluate("k=>sum(cards().map(a=>cardBill(a)),b=>b[k])",k) for k in('priv','biz','etc')],t['card']);B=[N(e) for e in x.locator('main h3 .b2').all_inner_texts()];eq(f'쓴 돈·카드값 화면 {s}',B,[t['now'],sum(t['card'])]);txt=x.inner_text('main');eq(f'지난달 비교 {s}',[f"{abs(t['prev']-t['now']):,}원" in txt,f"{t['year']:,}원" in txt],[True,True])
    if R[1]>4: break
  c0=S(x);x.reload();eq('다시 열어도 같음',x.evaluate('JSON.stringify(clean(S))===JSON.stringify(S)'),True)
  # 2. 화면으로 적기, 손계산
  x=page();go(x);x.screenshot(path=SH+'10_빈.png');ok=lambda:(x.click('dialog button.p'),x.wait_for_timeout(120))
  x.click('.drop [data-v=loan]');x.click('[data-w=""]');x.fill('[name=name]','전세 대출');x.fill('[name=now]','30000000');x.fill('[name=jan]','36000000');x.fill('[name=amt]','600000');x.fill('[name=day]','20');ok();eq('대출 3600만→3000만',hero(x),[6000000,30000000,600000]);eq('이자 60만×12-600만',x.evaluate("loanY(S.mine[0],2026).int"),1200000)
  x.click('[data-a=mNew]');x.click('[data-k=inst]');x.fill('[name=name]','냉장고');x.fill('[name=pr]','1200000');x.fill('[name=n]','12');x.fill('[name=day]','5');x.fill('[name=from]','2026-07');ok();eq('할부 12번 중 6번',hero(x),[6600000,30600000,700000])
  x.click('[data-a=mNew]');x.click('[data-k=fix]');x.click('[data-p="12"]');x.fill('[name=name]','자동차 보험');x.fill('[name=amt]','840000');x.fill('[name=mon]','3');x.fill('[name=day]','10');ok();eq('1년 84만은 달 7만',hero(x),[6600000,30600000,770000])
  x.locator('.rows td [data-a=mB]').first.click();x.fill('[name=b0]','29500000');ok();eq('남은 금액 고치기',[hero(x),x.inner_text('.um')],[[7100000,30100000,770000],'빚이 500,000원 줄었습니다']);x.click('main [data-a=undo]');eq('되돌리기',hero(x)[0],6600000)
  x.locator('.rows td [data-a=mB]').first.click();x.fill('[name=b0]','300000000');x.click('dialog button.p');x.wait_for_timeout(80);eq('0 하나 더 적으면 물음','늘었습니다' in x.locator('dialog').last.inner_text(),True);x.locator('dialog').last.locator('[data-x]').click();x.wait_for_timeout(60);x.locator('dialog [data-x]').click();eq('취소하면 그대로',hero(x)[1],30600000)
  x.locator('.rows td [data-a=mB]').first.click();x.fill('[name=b0]','0');ok();eq('다 갚음',[hero(x),'다 갚음' in x.inner_text('main')],[[36600000,600000,170000],True]);x.click('main [data-a=undo]')
  x.click('[data-a=mT][data-v=goal]');x.locator('main [data-a=mNew]').first.click();x.fill('[name=name]','1년 기부');x.click('[data-g=give]');x.fill('[name=amt]','1200000');x.fill('[name=to]','2027-11');ok();has=lambda q:q in x.inner_text('main');eq('기부 목표 12달',has('매달 100,000씩이면 됨'),True)
  x.click('[data-a=mG]');eq('넣을 금액 미리 채움',x.input_value('[name=amt]'),'100,000');x.fill('[name=amt]','200000');ok();eq('기부 넣기',[has('200,000'),x.evaluate("goalI(S.mine.find(x=>x.k==='goal'))")],[True,dict(got=200000,rest=1000000,n=12,per=83334)])
  x.locator('main [data-a=mNew]').first.click();x.fill('[name=name]','빚 1000만 줄이기');x.click('[data-g=debt]');x.fill('[name=amt]','10000000');ok();eq('빚 목표는 저절로',x.evaluate("goalI(S.mine.find(x=>x.g==='debt'&&x.k==='goal')).got"),6600000);eq('목표가 위 금액을 안 바꿈',hero(x),[6600000,30600000,770000])
  x.locator('main [data-a=mNew]').first.click();x.click('[data-k=asset]');x.fill('[name=name]','예금');x.fill('[name=now]','5000000');ok();eq('재산-빚',has('-25,600,000'),True)
  eq('회사 정산에 안 섞임',x.evaluate("[month('2026-12').net,month('2026-12').exp,month('2026-12').tithe]"),[0,0,0])
  x.click('[data-a=mHide]');eq('가리기',[bool(re.search(r'\d{3},\d{3}',x.inner_text('main'))),x.locator('.my3 b').first.inner_text()],[False,'●●●원']);x.click('[data-a=mHide]')
  # 백업과 엑셀
  (x.click('nav [data-v=set]'),x.click('[data-a=st][data-v=save]'));x.evaluate("()=>{M.mode='down'}")
  with x.expect_download() as f: x.locator('#rt [data-a=backup],main [data-a=backup]').first.click()
  bk=TMP/'my.json';f.value.save_as(bk);s1=S(x)['mine']
  with x.expect_download() as f: x.evaluate('toXlsx()')
  import openpyxl;f.value.save_as(TMP/'my.xlsx');w=openpyxl.load_workbook(TMP/'my.xlsx');eq('엑셀 내 돈',[w.sheetnames[-1],w['내 돈'].max_row,w['내 돈']['C2'].value],['내 돈',7,30000000])
  y=page();(y.click('nav [data-v=set]'),y.click('[data-a=st][data-v=save]'))
  with y.expect_file_chooser() as f: y.locator('[data-a=restore]').first.click()
  f.value.set_files(bk);y.wait_for_timeout(300);y.click('dialog [data-y]');y.wait_for_timeout(200);eq('백업 불러오기',S(y)['mine'],s1);go(y);eq('불러온 금액',hero(y),[6600000,30600000,770000])
  # 잘못 적기
  x=page();go(x);x.click('.drop [data-v=inst]')
  for v,w in((dict(name='가'),'금액'),(dict(pr='1000'),'할부 개월'),(dict(n='200'),'120까지'),(dict(n='3'),'1부터 31'),(dict(day='40'),'1부터 31'),(dict(day='5'),'처음 내는 달'),(dict(rate='가'),'4.5처럼')):
    for k,q in v.items(): x.fill(f'[name={k}]',q)
    x.click('dialog button.p');eq('안내 '+w,w in x.inner_text('.er'),True)
  eq('저장 안 됨',x.evaluate('S.mine.length'),0)
  # 3. 카드 엑셀에서 할부 읽기, 결제일
  import openpyxl
  def bk2(f,rows): w=openpyxl.Workbook();v=w.active;v.append(['롯데카드','카드번호 5310-****-****-3333']);v.append(['이용일','승인번호','가맹점명','이용금액','할부개월']);[v.append(q) for q in rows];w.save(TMP/f);return str(TMP/f)
  rows=[['2026-12-05','1','가전마트',1000000,3],['2026-12-06','2','OO마트',30000,'일시불'],['2026-11-30','3','OO자재',500000,'']]
  def imp(x,f):
    x.click('nav [data-v=tx]')
    with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
    fc.value.set_files(f);x.wait_for_timeout(500)
    if x.locator('#ck').count(): x.fill('[name=nm]','내 카드');x.click('dialog [data-y]');x.wait_for_timeout(200)
    elif x.locator('dialog').count():
      eq('있던 파일 안내','이미 모두 들어' in x.inner_text('dialog'),True);x.click('dialog [data-y]');x.wait_for_timeout(200)
  x=page();imp(x,bk2('m1.xlsx',rows));x.evaluate("()=>commit(()=>S.txs.forEach(t=>t.cat=t.desc==='OO자재'?'buy':'priv'))");go(x);x.click('[data-a=mT][data-v=use]');x.locator('.mr2 [data-a=accE]').click();x.fill('[name=pd]','14');x.fill('[name=pc]','31');x.wait_for_timeout(50);eq('기간 안내','12월 1일부터 12월 31일까지' in x.inner_text('#pv2'),True);x.click('dialog [data-y]');x.wait_for_timeout(120)
  eq('100만 3개월+3만',x.evaluate("(({priv,biz,etc,due})=>[priv,biz,etc,due])(cardBill(S.accs[0]))"),[363334,0,0,'2027-01-14']);eq('할부가 남은 빚으로',hero(x),[0,1000000,333334]);eq('쓴 돈은 전체 금액',x.evaluate("sum(spend('2026-12'),spv)"),1030000);n=x.evaluate('S.txs.length')
  x.evaluate("()=>commit(()=>S.txs.forEach(t=>delete t.mo))");imp(x,bk2('m1.xlsx',rows));eq('옛 거래에도 할부 채움',x.evaluate("[S.txs.length,S.txs.find(t=>t.desc==='가전마트').mo]"),[n,3])
  # 직원 검토에서 나온 경우: 환불, 기한, 새로 빌림, 두 번 적음, 거꾸로 적은 결제일
  ev=x.evaluate
  ev("()=>commit(()=>S.txs.push({id:'rf',acc:S.accs[0].id,date:'2026-12-10',time:'',desc:'가전마트',memo:'',in:0,out:-1000000,key:'',apv:'',cat:'priv',job:'',nox:0}))");eq('할부 전액 환불',[ev("(b=>[b.priv,b.sum])(cardBill(S.accs[0]))"),ev('myAll().rest')],[[30000,30000],0]);ev("()=>commit(()=>S.txs=S.txs.filter(t=>t.id!=='rf'))")
  go(x);ev("()=>commit(()=>S.mine.push({id:'dup',k:'inst',name:'텔레비전',memo:'',amt:333333,day:14,from:'2027-01',to:'2027-03',per:1,mon:1,g:'save',log:[]}))");ev("()=>{mt='debt';render()}");eq('두 번 적힌 할부 알림','같아 보입니다' in x.inner_text('main'),True);ev("()=>commit(()=>S.mine=[])")
  L=lambda *q:json.dumps([dict(id='q',k='loan',name='대출',memo='',amt=0,day=1,to='',per=1,mon=1,g='save',log=[dict(d=d,v=v) for d,v in q],**{'from':''}),dict(id='g',k='goal',name='목표',memo='',amt=5000000,day=1,to='2026-06',per=1,mon=1,g='debt',log=[],**{'from':'2026-01'})])
  ev("m=>commit(()=>S.mine=JSON.parse(m))",L(('2026-01-01',10000000),('2026-03-01',5000000),('2026-05-01',15000000)));eq('새로 빌리면 목표 미달',ev("goalI(S.mine[1]).got"),0);eq('새로 빌린 돈 표시','새로 빌린 돈 10,000,000' in x.inner_text('.my3'),True)
  ev("m=>commit(()=>S.mine=JSON.parse(m))",L(('2026-01-01',10000000),('2026-06-30',9000000),('2026-11-01',5000000)));eq('기한 뒤에 갚은 것은 빼기',[ev("goalI(S.mine[1]).got"),hero(x)[0]],[1000000,5000000]);ev("()=>commit(()=>S.mine=[])")
  ev("()=>{mt='use';render()}");x.locator('.mr2 [data-a=accE]').click();x.select_option('#po','0');x.click('dialog [data-y]');eq('거꾸로 적은 결제일','늦게 끝납니다' in x.inner_text('.er'),True);x.click('dialog [data-x]')
  # 부분취소, 나눈 거래의 취소: 회사 정산에도 들어가는 금액
  def bk3(f,rows): w=openpyxl.Workbook();v=w.active;v.append(['롯데카드','카드번호 5310-****-****-4444']);v.append(['이용일','승인번호','가맹점명','이용금액','취소금액','상태']);[v.append(q) for q in rows];w.save(TMP/f);return str(TMP/f)
  a=['2026-12-05','11','가구점',1000000,0,'정상'];o=['2026-12-06','12','OO마트',30000,0,'정상'];z=tmp();tot=lambda:z.evaluate("[sum(S.txs,t=>t.out-t.in),S.txs.length]")
  imp(z,bk3('p1.xlsx',[a,o]));z.evaluate("()=>commit(()=>S.txs.forEach(t=>t.cat='priv'))");imp(z,bk3('p2.xlsx',[a[:4]+[300000,'부분취소'],o]));eq('부분취소 다시 넣기',[tot(),z.evaluate("S.txs.find(t=>t.apv==='11').cat")],[[730000,2],'priv']);imp(z,bk3('p1.xlsx',[a,o]));eq('옛 파일을 또 넣어도 그대로',tot(),[730000,2]);imp(z,bk3('p2.xlsx',[a[:4]+[300000,'부분취소'],o]));eq('새 파일을 또 넣어도 그대로',tot(),[730000,2])
  z=tmp();imp(z,bk3('p1.xlsx',[a,o]));z.evaluate("()=>commit(()=>{const t=S.txs.find(t=>t.apv==='11');t.cat='buy';t.out=600000;S.txs.push({...t,id:'part',key:'',cat:'priv',out:400000})})");imp(z,bk3('p1.xlsx',[a,o]));eq('나눈 뒤 다시 넣기',tot(),[1030000,3]);imp(z,bk3('p2.xlsx',[a[:4]+[300000,'부분취소'],o]));eq('나눈 뒤 부분취소',tot(),[730000,3]);imp(z,bk3('p3.xlsx',[a[:5]+['취소'],o]));eq('나눈 거래의 전액 취소',tot(),[30000,1])
  # 직원 두 번째 검토: 승인번호가 같은 다른 거래를 건드리지 않기
  A=['2026-12-01','77','A점',100000,0,'정상'];B=['2026-12-02','77','B점',30000,0,'정상'];rows=lambda:sorted(map(tuple,z.evaluate("S.txs.map(t=>[t.desc,t.out])")))
  z=tmp();imp(z,bk3('q1.xlsx',[A,B]));eq('승인번호 같아도 둘 다',rows(),[('A점',100000),('B점',30000)]);imp(z,bk3('q2.xlsx',[o,B[:5]+['취소']]));eq('B점만 취소',rows(),[('A점',100000),('OO마트',30000)])
  B2=['2026-12-01','77','B점',30000,0,'정상'];z=tmp();imp(z,bk3('q3.xlsx',[A,o]));imp(z,bk3('q4.xlsx',[B2,o]));eq('같은 날 새 결제',rows(),[('A점',100000),('B점',30000),('OO마트',30000)]);imp(z,bk3('q5.xlsx',[A[:4]+[20000,'부분취소'],B2]));eq('A점만 8만원',rows(),[('A점',80000),('B점',30000),('OO마트',30000)])
  z=tmp();imp(z,bk3('q6.xlsx',[A,B,A[:3]+[100000,0,'취소']]));eq('한 파일 안의 취소',rows(),[('B점',30000)])
  t=lambda i,out,apv,**k:dict(id=i,acc='c',date='2026-12-0'+i,time='',desc='가게',memo='',out=out,key='',apv=apv,cat='priv',job='',nox=0,**{'in':0},**k);base=dict(v=1,jobs=[],accs=[dict(id='c',name='카드',bank='',last4='',type='card',pay=dict(d=14,c=31,o=1))],rules={},fmts={},mine=[],set={})
  load(z,{**base,'txs':[t('1',100000,'7',mo=10),t('2',100000,'8'),t('3',-100000,'8')]});eq('일시불 환불은 할부를 안 지움',[hero(z)[1],z.evaluate("cardBill(S.accs[0]).sum")],[100000,10000])
  # 백업 불러오기 전 자료로 되돌리기, 저장 공간 부족
  z=tmp();go(z);z.click('.drop [data-v=fix]');z.fill('[name=name]','옛 자료');z.fill('[name=amt]','1000');z.fill('[name=day]','5');z.click('dialog button.p');z.wait_for_timeout(100);old=S(z);(z.click('nav [data-v=set]'),z.click('[data-a=st][data-v=save]'))
  with z.expect_file_chooser() as f: z.locator('[data-a=restore]').first.click()
  f.value.set_files(bk);z.wait_for_selector('dialog [data-y]');z.click('dialog [data-y]');z.wait_for_timeout(400);new=S(z);z.reload();(z.click('nav [data-v=set]'),z.click('[data-a=st][data-v=save]'));z.click('[data-a=unrest]');z.wait_for_selector('dialog [data-y]');z.click('dialog [data-y]');z.wait_for_timeout(400);eq('불러오기 전으로',[S(z)==old,new==old],[True,False]);z.click('[data-a=unrest]');z.wait_for_selector('dialog [data-y]');z.click('dialog [data-y]');z.wait_for_timeout(400);eq('다시 바꾸기',[q for q in zip(S(z)['mine'],new['mine']) if q[0]!=q[1]]+[S(z)==new],[True])
  z.evaluate("()=>{commit(()=>S.mine=[],'지움');Storage.prototype.setItem0=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw Error('full')}}");z.click('main [data-a=undo]');z.wait_for_timeout(100);eq('저장 못 하면 되돌렸다고 안 함',['되돌리지 못했습니다' in z.inner_text('dialog'),z.evaluate('S.mine.length')],[True,0]);z.evaluate("()=>{Storage.prototype.setItem=Storage.prototype.setItem0}");z.click('dialog [data-y]');z.wait_for_timeout(100);z.click('main [data-a=undo]');z.wait_for_timeout(100);eq('다시 누르면 됨',S(z)==new,True)
  # 백업 비밀번호
  y=page();go(y);y.click('.drop [data-v=fix]');y.fill('[name=name]','통신비');y.fill('[name=amt]','55000');y.fill('[name=day]','25');y.click('dialog button.p');y.wait_for_timeout(100);eq('곧 나갈 돈','31일 안에 나갈 돈 날짜 이름 금액 12월 25일 통신비 55,000' in ' '.join(y.inner_text('main').split()),True);(y.click('nav [data-v=set]'),y.click('[data-a=st][data-v=save]'));y.click('[data-a=lock]')
  y.fill('[name=p1]','짧음');y.click('dialog button.p');eq('짧은 비밀번호','8글자' in y.inner_text('.er'),True);y.fill('[name=p1]','시험용-열쇠-하나');y.fill('[name=p2]','시험용-열쇠-둘');y.click('dialog button.p');eq('다른 비밀번호','다릅니다' in y.inner_text('.er'),True);y.fill('[name=p2]','시험용-열쇠-하나');y.click('dialog button.p');y.wait_for_selector('.code',timeout=15000);code=y.inner_text('.code');y.click('dialog [data-y]');eq('적었다고 해야 넘어감',y.locator('.code').count(),1);y.click('#wr');y.click('dialog [data-y]');y.evaluate("()=>{M.mode='down'}")
  with y.expect_download() as f: y.click('main [data-a=backup]')
  lk=TMP/'lock.json';f.value.save_as(lk);t=lk.read_text(encoding='utf-8');eq('잠긴 파일에 내용 없음',['통신비' in t,'55000' in t,'"dk"' in t,json.loads(t)['app']],[False,False,False,'job-ledger']);want=S(y)
  def opn(q):
    (q.click('nav [data-v=set]'),q.click('[data-a=st][data-v=save]'))
    with q.expect_file_chooser() as f: q.locator('[data-a=restore]').first.click()
    f.value.set_files(lk);q.wait_for_selector('[name=pw]')
  def tryp(q,v): q.fill('[name=pw]',v);q.click('dialog button.p');q.wait_for_function("()=>!document.querySelector('.er')?.textContent.includes('여는 중')",timeout=20000);q.wait_for_timeout(150)
  for v in('시험용-열쇠-하나',code.lower().replace('-',' ')):
    q=page();opn(q);tryp(q,'틀린 것입니다');eq('틀리면 안 열림',['맞지 않습니다' in q.inner_text('.er'),q.evaluate('S.mine.length')],[True,0]);tryp(q,v);q.click('dialog [data-y]');q.wait_for_timeout(200);eq('열림',[S(q)==want,q.evaluate('!!M.lock')],[True,True])
  # 화면별 엑셀, 인쇄
  x.evaluate("()=>commit(()=>{for(let i=0;i<260;i++)S.txs.push({id:'n'+i,acc:S.accs[0].id,date:'2026-12-0'+(i%9+1),time:'',desc:'가게'+i,memo:'',in:0,out:1000+i,key:'',apv:'',cat:'priv',job:'',nox:0})})")
  def ex(t):
    x.click(f'nav [data-v={t}]')
    with x.expect_download() as f: (more(x,'xview') if t=='tx' else x.click('main [data-a=xview]'))
    f.value.save_as(TMP/'v.xlsx');w=openpyxl.load_workbook(TMP/'v.xlsx');return f.value.suggested_filename,w
  n,w=ex('tx');s=w['거래내역'];eq('거래내역 엑셀',[n,s.cell(s.max_row,1).value,s.cell(s.max_row,6).value,s.max_row-2],['심플장부-거래내역-2026년-12월-모든-통장·카드-2026-12-22.xlsx','합계',x.evaluate("sum(txRows(),t=>t.out)"),x.evaluate("txRows().length")])
  x.fill('#q','가게25');eq('찾은 것만',x.evaluate('txRows().length'),11);x.fill('#q','')
  x.evaluate("()=>{mt='use'}");n,w=ex('my');eq('쓴 돈 엑셀',[w['쓴 돈'].cell(w['쓴 돈'].max_row,4).value,w['카드값 예상']['G2'].value],[x.evaluate("sum(spend(mon),spv)"),x.evaluate("cardBill(S.accs[0]).sum")])
  x.click('nav [data-v=tx]');x.evaluate("()=>{window.print=()=>{dispatchEvent(new Event('beforeprint'));window.pr=document.querySelectorAll('main tbody tr').length;dispatchEvent(new Event('afterprint'))}}");more(x,'print');eq('인쇄는 전부, 끝나면 원래대로',[x.evaluate('pr')==x.evaluate('txRows().length'),x.evaluate('limit')],[True,300])
  x.click('nav [data-v=an]');g=lambda:x.evaluate("()=>[...document.querySelectorAll('.yg>*')].filter(e=>e.offsetWidth).length");n=g();x.emulate_media(media='print');eq('분석 인쇄에서 칸이 안 밀림',g(),n);x.emulate_media(media='screen')
  # 분석 선 도표: 점의 높이를 거꾸로 금액으로 바꿔 파이썬 정답과 맞춘다
  G="()=>{const Y=[...document.querySelectorAll('.yx span')].map(e=>[parseFloat(e.style.bottom),+e.textContent.replace(/,/g,'')*1e4]),a=Y[0],b=Y[Y.length-1];return[...document.querySelectorAll('.pd')].map(e=>[e.dataset.k,+e.dataset.m,Math.round(a[1]+(parseFloat(e.style.bottom)-a[0])/(b[0]-a[0])*(b[1]-a[1]))])}"
  z=tmp();tx=lambda i,m,cat,i_,o:dict(id=i,acc='c',date=f'2026-{m:02d}-10',time='',desc='가',memo='',out=o,key='',apv='',cat=cat,job='',nox=0,**{'in':i_})
  load(z,dict(v=1,jobs=[],accs=[dict(id='c',name='통장',bank='',last4='',type='bank')],rules={},fmts={},mine=[],set={},txs=[tx('1',3,'sale',5000000,0),tx('2',3,'buy',0,1230000),tx('3',4,'cost',0,900000),tx('4',4,'ins',0,100000),tx('5',4,'priv',0,7777777),tx('6',6,'sale',2000000,0),tx('7',6,'buy',0,300000)]));z.click('nav [data-v=an]')
  want={('inn',3):5000000,('out',3):1230000,('net',3):3770000,('inn',4):0,('out',4):1000000,('net',4):-1000000,('inn',6):2000000,('out',6):300000,('net',6):1700000}
  near=lambda g,w:sorted((k,m) for k,m,v in g)==sorted(w) and all(abs(v-w[k,m])<=2 for k,m,v in g)
  eq('선 도표 점',near(z.evaluate(G),want),True);eq('자료 없는 달에서 선이 끊김',z.locator('.pl polyline').count(),3)
  for k in('inn','net'): z.click(f'[data-a=ln][data-v={k}]')
  eq('끈 항목은 빠지고 눈금이 맞음',near(z.evaluate(G),{q:v for q,v in want.items() if q[0]=='out'}),True);z.emulate_media(media='print');eq('인쇄에 켠 항목 이름만',z.evaluate("()=>[...document.querySelectorAll('.svs button')].filter(e=>e.offsetWidth).map(e=>e.textContent)"),['사업 지출']);z.emulate_media(media='screen')
  z.click('[data-a=lnAll]');eq('전체 선택',z.locator('.pd').count(),9);z.click('[data-a=lnAll]');eq('전체 해제',[z.locator('.pd').count(),'누르세요' in z.inner_text('.pl')],[0,True]);z.click('[data-a=lnAll]')
  z.click('.cols .yb[data-v="2026-04"]');eq('도표의 달을 누르면 그 달',z.evaluate('mon'),'2026-04');z.hover('.cols .yb[data-v="2026-03"]');eq('설명에 원 단위',['5,000,000' in z.inner_text('.pt >> visible=true'),'1,230,000' in z.inner_text('.pt >> visible=true')],[True,True])
  # 12판: 입금은 두 가지만, 쓴 일로 고르기, 매출/매입·경비/개인으로 보기
  z=tmp();T=lambda i,n,i_,o,cat='',acc='c':dict(id=i,acc=acc,date='2026-12-10',time='',desc=n,memo='',out=o,key='',apv='',cat=cat,job='',nox=0,**{'in':i_})
  J=[dict(id='j',client='행복치킨',work='간판',amount=2300000,stage=2,site='2026-12-02',due='',created='2026-12-01',memo='',pays=[])]
  load(z,dict(v=1,jobs=J,accs=[dict(id='c',name='통장',bank='',last4='',type='bank'),dict(id='k',name='카드',bank='',last4='',type='card')],rules={},fmts={},mine=[],set={},txs=[T('1','행복치킨',2300000,0),T('2','모르는손님',500000,0),T('3','친구',70000,0),T('4','가게',0,10000),T('5','가게',0,20000),T('6','전기',0,30000),T('7','마트',0,40000),T('8','건강공단',0,50000),T('9','옮김',0,60000),T('a','카드환불',9000,0,acc='k')]))
  z.click('nav [data-v=tx]');only(z,'todo');w=lambda:z.wait_for_timeout(120);C=lambda:{t['id']:t['cat'] for t in S(z)['txs']}
  for n in('행복치킨','모르는손님','친구'): pick(z,n);eq('입금 단추 '+n,cats(z),['사업 수입','개인 수입','내 통장에서 옮김','빌린 돈','환불받은 돈']);pick(z,n)
  put(z,'모르는손님','sale');w();eq('작업표에 없으면 바로 매출',[C()['2'],z.locator('dialog[open]').count(),z.inner_text('#total'),'미수금은 그대로' in z.inner_text('.pkn')],['sale',0,'2,300,000원',True]);only(z,'all');row(z,'모르는손님').locator('.who').click();eq('작업 찾기 단추',[z.locator('dialog [data-do=pick]').count(),z.locator('dialog [data-do=mk]').count()],[1,1]);z.click('dialog [data-x]');only(z,'todo')
  z.evaluate('pk.clear();render()');put(z,'행복치킨','sale');w();z.click('dialog [data-n]');w();eq('아닙니다: 매출만',[C()['1'],z.inner_text('#total')],['sale','2,300,000원']);z.click('main [data-a=undo]');w();z.evaluate('pk.clear();render()');put(z,'행복치킨','sale');w();z.click('dialog [data-y]');w();eq('맞습니다: 매출과 미수금',[C()['1'],z.inner_text('#total'),z.evaluate("month('2026-12').inn")],['sale','0원',2800000])
  put(z,'친구','priv');put(z,'카드환불','priv');w();eq('개인 입금',[C()['3'],C()['a'],z.evaluate("month('2026-12').inn")],['priv','priv',2800000])
  for n,i,*k in(('가게','pur'),('가게','pur'),('전기','pur'),('마트','priv'),('건강공단','pur'),('옮김','skip')): put(z,n,i,*k)
  eq('쓴 일로 고르기',[C()[k] for k in '456789'],['pur','pur','pur','priv','pur','skip']);eq('같은 이름은 다음부터',z.evaluate("Object.values(S.rules).sort()"),sorted(['pur','pur','priv','pur']))
  eq('사업 지출 합계 = 정산',z.evaluate("month('2026-12').out"),110000)
  # 13. 대출·할부 갚는 표: 앱 계산과 따로 만든 계산(정확한 소수)을 맞춘다
  from decimal import Decimal as Q,ROUND_HALF_UP,getcontext
  getcontext().prec=50
  def tbl(x,d0,v0):
      R=[];b=v0;f=None;n=x['n'];way='pr' if x['k']=='inst' else x['way'];g=x.get('gr',0);y0,m0=ym(x['from'])
      for i in range(n):
          d=md(*add(y0,m0,i),x['day'])
          if b<=0: break
          if d0 and d<=D(d0): continue
          k=n-i;it=int(Q(b)*Q(str(x['rate']))/1200)
          if k==1: q=b
          elif way=='end' or i<g: q=0
          elif way=='pr': q=b-(b//k)*(k-1) if f is None else f;f=b//k if f is None else f
          else:
              if f is None: r=Q(str(x['rate']))/1200;f=int((Q(b)*r/(1-(1+r)**-k)).quantize(Q(1),ROUND_HALF_UP)) if r else -(-b//k)
              q=min(b,max(0,f-it))
          b-=q;R.append([i+1,d.isoformat(),q+it,q,it,b])
      return R
  TD=D('2026-12-22');xp=x;z=tmp();r=random.Random(lo+7);PL="x=>planAll(x).map(r=>[r.i,r.d,r.pay,r.p,r.int,r.b])"
  # 앱스토어에 공개된 대출 계산기 화면의 숫자: 300만원, 5.5%, 17개월, 원리금균등
  ref=z.evaluate(PL,dict(k='loan',pr=3000000,st='2026-01-10',n=17,rate=5.5,way='eq',gr=0,day=10,**{'from':'2026-02'},log=[dict(d='2026-01-10',v=3000000)]))
  eq('공개된 상환표와 같음',[ref[0][2:],ref[1][2:],ref[2][2:],len(ref)],[[183839,170089,13750,2829911],[183839,170869,12970,2659042],[183839,171652,12187,2487390],17])
  for i in range(150):
      if i%30==29: z.context.close();z=tmp()  # 한 탭에 계속 갈아 끼우면 메모리가 2GB를 넘어 브라우저가 꺼진다
      k=r.choice(['loan','loan','inst']);n=r.randint(1,60 if k=='inst' else 360);st=(TD-timedelta(r.randint(0,1500))).isoformat();fr='%d-%02d'%add(*ym(st[:7]),1);x=dict(id='q',k=k,name='가',memo='',amt=0,day=r.randint(1,31),per=1,mon=1,g='save',pr=r.randint(100000,500000000),st=st,n=n,rate=r.choice([0,3.6,4.2,5.5,7.25,19.9,round(r.uniform(.1,20),2)]),log=[],**{'from':fr})
      if k=='loan': x.update(way=r.choice(['eq','eq','pr','end']),gr=r.choice([0,0,r.randint(0,n-1)]),log=[dict(d=st,v=x['pr'])])
      w=tbl(x,st if k=='loan' else '',x['pr'])
      got=z.evaluate(PL,z.evaluate("x=>cleanMine([x])[0]",x))
      eq(f'갚는 표 {i}',got==w,True)
      if got!=w: print(x,got[:3],w[:3]);break
      load(z,dict(v=1,jobs=[],accs=[],txs=[],rules={},fmts={},mine=[x],set={}));pd=[q for q in w if D(q[1])<TD];left=[q for q in w if D(q[1])>=TD];now=pd[-1][5] if pd else x['pr'];nx=left[0] if left else None
      y6=[q for q in pd if q[1][:4]=='2026'];eq(f'올해 셈 {i}',z.evaluate("(q=>q.k==='loan'?[loanY(q,2026).dec,loanY(q,2026).int,loanY(q,2026).inc]:[instY(q,2026),0,0])(S.mine[0])"),[sum(q[3] for q in y6),sum(q[4] for q in y6) if k=='loan' else 0,x['pr'] if k=='loan' and st[:4]=='2026' else 0])
      if i<25: eq(f'위 세 금액 {i}',hero(z),[sum(q[3] for q in pd if q[1][:4]=='2026'),now,0 if not nx else nx[4] if k=='loan' and x['way']=='end' else nx[2]])
      if i<25 and k=='loan': eq(f'올해 이자 {i}',z.evaluate("loanY(S.mine[0],2026).int"),sum(q[4] for q in pd if q[1][:4]=='2026'))
  # 은행 금액으로 맞춘 뒤에는 그날부터 다시 계산. 조금 많게 맞춘 것은 새로 빌린 돈이 아니다
  x=dict(id='q',k='loan',name='집',memo='',amt=0,day=20,per=1,mon=1,g='save',pr=36000000,st='2024-06-15',n=60,rate=4.2,way='eq',gr=0,log=[dict(d='2024-06-15',v=36000000)],**{'from':'2024-07'});w=tbl(x,'2024-06-15',36000000);bv=[q for q in w if q[1]<'2026-12-22'][-1][5];j=[q for q in w if q[1]<'2026-01-01'][-1][5]
  load(z,dict(v=1,jobs=[],accs=[],txs=[],rules={},fmts={},mine=[x],set={}));eq('대출 한 건',hero(z),[j-bv,bv,w[30][2]]);z.locator('.rows td [data-a=mB]').first.click();z.fill('[name=b0]',str(bv+5000));z.click('dialog button.p');z.wait_for_timeout(120);eq('5천원 많게 맞추기',[z.locator('dialog').count(),hero(z)[:2],'새로 빌린' in z.inner_text('.my3')],[0,[j-bv-5000,bv+5000],False])
  eq('맞춘 날부터 다시',[q[2:] for q in z.evaluate(PL,S(z)['mine'][0])[30:]],[q[2:] for q in tbl(x,'2026-12-22',bv+5000)])
  # 이율이 바뀜: 갚은 기록은 그대로 / 잘못 적음: 빌린 날부터 다시
  def rate(btn): z.locator('.rows td .who').first.click();z.fill('[name=rate]','6');z.click('dialog button.p');z.wait_for_timeout(80);z.locator(f'dialog button:text-is("{btn}")').click();z.wait_for_timeout(150)
  h0=hero(z);rate('오늘부터 바뀜');eq('이율 바뀜',[hero(z)[:2],S(z)['mine'][0]['rate']],[h0[:2],6]);eq('바뀐 이율로 다음 달',hero(z)[2],tbl({**x,'rate':6},'2026-12-22',bv+5000)[0][2]);z.click('main [data-a=undo]');z.wait_for_timeout(80)
  load(z,dict(v=1,jobs=[],accs=[],txs=[],rules={},fmts={},mine=[x],set={}));rate('잘못 적어서 고침');w6=tbl({**x,'rate':6},'2024-06-15',36000000);eq('잘못 적은 이율',hero(z)[1],[q for q in w6 if q[1]<'2026-12-22'][-1][5])
  # 코덱스 검토에서 나온 경우(손계산)
  mk=lambda way,pr,st,n,rate,day,log=():dict(v=1,jobs=[],accs=[],txs=[],rules={},fmts={},set={},mine=[dict(id='q',k='loan',name='집',memo='',amt=0,day=day,per=1,mon=1,g='save',pr=pr,st=st,n=n,rate=rate,way=way,gr=0,log=[dict(d=st,v=pr)]+[dict(d=d,v=v) for d,v in log],**{'from':'2026-01'})]);Y=lambda:z.evaluate("(q=>[q.dec,q.int,q.inc])(loanY(S.mine[0],2026))");cnt=lambda:z.evaluate("planAll(S.mine[0]).filter(isP).length")
  load(z,mk('end',12000000,'2026-01-10',24,12,10));rate('오늘부터 바뀜');eq('이율이 바뀌어도 낸 이자는 그대로',[Y()[1],z.evaluate("nextP(S.mine[0]).int"),z.evaluate('JSON.stringify(clean(S))===JSON.stringify(clean(clean(S)))')],[1320000,60000,True]);z.reload();go(z);eq('다시 열어도 낸 이자 그대로',Y()[1],1320000)
  load(z,mk('pr',12000000,'2026-06-10',12,0,10));eq('올해 새로 빌림',Y(),[6000000,0,12000000])
  load(z,mk('pr',12000000,'2025-12-01',12,0,1));eq('1월 1일에 낸 것도 올해',Y(),[12000000,0,0])
  load(z,mk('pr',12000000,'2026-10-10',12,12,10,[('2026-11-10',11000000)]));eq('내는 날에 맞춘 금액, 낸 뒤',[Y()[:2],cnt()],[[2000000,230000],2])
  load(z,mk('pr',12000000,'2026-10-10',12,12,10,[('2026-11-10',12000000)]));eq('내는 날에 맞춘 금액, 내기 전',[Y()[:2],cnt()],[[2000000,230000],2])
  load(z,mk('pr',12000000,'2026-10-22',12,12,22));z.locator('.rows td [data-a=mB]').first.click();z.fill('[name=b0]','10000000');z.click('dialog button.p');z.wait_for_timeout(120);eq('오늘 내고 오늘 맞춤',[cnt(),z.evaluate("nextP(S.mine[0]).d"),Y()[:2]],[2,'2027-01-22',[2000000,230000]])
  load(z,mk('pr',12000000,'2026-01-10',24,0,10,[('2026-03-10',9500000)]));z.locator('.rows td .who').first.click();z.fill('[name=st]','2026-03-10');z.click('dialog button.p');z.wait_for_timeout(100);eq('기록이 지워지면 먼저 물음','지워집니다' in z.locator('dialog').last.inner_text(),True);z.locator('dialog').last.locator('[data-x]').click();eq('취소하면 기록 그대로',len(S(z)['mine'][0]['log']),2)
  load(z,dict(v=1,jobs=[],accs=[],txs=[],rules={},fmts={},set={},mine=[dict(id='q',k='inst',name='옛 할부',memo='',amt=100000,day=25,per=1,mon=1,g='save',log=[],**{'from':'2026-11','to':'2027-01'})]));z.locator('.rows td .who').first.click();z.fill('[name=name]','새 이름');z.click('dialog button.p');z.wait_for_timeout(120);q=S(z)['mine'][0];eq('옛 할부는 이름만 바뀜',[q['name'],q['amt'],q['from'],q['to'],'pr' in q],['새 이름',100000,'2026-11','2027-01',False])
  # 화면으로 적기
  z=tmp();go(z);z.click('.drop [data-v=loan]');z.fill('[name=name]','차 대출');z.click('dialog button.p');eq('빌린 금액부터','빌린 금액' in z.inner_text('.er'),True)
  for q,v,e in(('pr','3000000','시작일'),('st','2026-01-10','기간'),('n','17','이율'),('rate','오','4.5처럼'),('rate','5.5','내는 날')): z.fill(f'[name={q}]',v);z.click('dialog button.p');eq('안내 '+e,e in z.inner_text('.er'),True)
  z.select_option('[name=un]','1');z.fill('[name=day]','10');eq('적는 동안 계산','183,839원' in z.inner_text('#lp'),True);z.click('dialog button.p');z.wait_for_timeout(150);z.click('[data-a=mP]');txt=z.inner_text('dialog')+z.inner_text('main');z.click('dialog [data-x]');eq('구체적으로 보임',[q for q in('3,000,000','2026년 1월 10일','1년 5개월','연 5.5%','원리금균등','매달 10일','183,839','이자') if q not in txt],[])
  z.click('[data-a=mP]');eq('갚는 표 줄 수',z.locator('.ptb tbody tr').count(),17);z.click('dialog [data-x]');s0=S(z)['mine'];z.reload();go(z);eq('다시 열어도 같음',[S(z)['mine']==s0,z.evaluate('JSON.stringify(clean(S))===JSON.stringify(S)')],[True,True])
  z.locator('.rows td .who').first.click();z.click('[data-w=""]');eq('모름으로 바꾸면 남은 금액을 물음',z.locator('[name=jan]').count(),1);z.click('dialog [data-x]')
  with z.expect_download() as f: z.click('[data-a=xview]')
  f.value.save_as(TMP/'ln.xlsx');w=openpyxl.load_workbook(TMP/'ln.xlsx');eq('엑셀 갚는 표',[len(w.sheetnames),w.worksheets[1].max_row,w.worksheets[1]['C3'].value],[2,19,183839])
  z.click('[data-a=mNew]');z.click('[data-k=inst]');z.fill('[name=name]','에어컨');z.fill('[name=pr]','1000000');z.fill('[name=st]','2026-10-03');eq('처음 내는 달 저절로',z.input_value('[name=from]'),'2026-11');z.fill('[name=n]','3');z.fill('[name=day]','5');z.fill('[name=rate]','12');z.click('dialog button.p');z.wait_for_timeout(150);eq('할부 100만 3달 12%',z.evaluate("planAll(S.mine.find(x=>x.k==='inst')).map(r=>r.pay)"),[343334,339999,336666])
  x=xp
  # 4. 큰 글씨·폰·연습
  x.evaluate('pracOn()')
  for w,h in((1920,950),(1440,850),(1100,800)):
    x.set_viewport_size(dict(width=w,height=h))
    for k in((1,1.3,1.6) if w<700 else (1,1.3)):
      for t in('debt','use','goal'):
        x.evaluate("t=>{tab='my';mt=t;render()}",t);x.evaluate("k=>document.documentElement.style.setProperty('--k',k)",k);x.wait_for_timeout(40)
        eq(f'안 잘림 {w} {k} {t}',x.evaluate("()=>[...document.querySelectorAll('main .pn,main .mr>*,main .mr2>*,main button,.kk>*,.rt .k,nav button')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className+e.innerText.slice(0,20)).slice(0,4).concat(document.documentElement.scrollWidth>innerWidth?['화면 넘침']:[])"),[])
        if k==1 and w in(1440,360): x.screenshot(path=SH+f'10_{w}_{t}.png',full_page=w==360)
  eq('연습은 저장 안 됨',len(S(x)['mine']),0);eq('오류 없음',er,[]);print('통과',R[0],'실패',R[1]);b.close()
