"""금액 검산. 화면 단추를 무작위로 누르고, 저장된 원본 줄에서 파이썬으로 따로 계산한 값과 화면 금액을 매번 맞춰 본다. python src/test_money.py [시작 끝]"""
import json,random,re,sys
from playwright.sync_api import sync_playwright
from util_test import *
F=html();R=[0,0];CNT={}
N=lambda s:int(re.sub(r'[^\d-]','',s) or 0)
def chk(n,a,b,log):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 화면',a,'| 검산',b,'|',log[-6:])
def truth(S,m):
    """앱의 계산을 쓰지 않는다. 받은 돈 = 매출로 정한 통장 줄 + 통장에 없는 손 기록"""
    T=[t for t in S['txs'] if t['date'][:7]==m];g=lambda c:sum(t['out']-t['in'] for t in T if t['cat']==c)
    ids={t['id'] for t in S['txs']};inn=-g('sale')+sum(p['amt'] for j in S['jobs'] for p in j['pays'] if p['date'][:7]==m and p['tx'] not in ids)
    co=g('pur')+g('buy')+g('cost');return dict(inn=inn,sub=[v for v in(g('buy'),g('cost')+g('ins'),g('pur')) if v] if g('buy') or g('cost')+g('ins') else [],out=co+g('ins'),net=inn-co-g('ins'),tithe=max(0,(inn-co)//10),un=sum(not t['cat'] for t in T))
def owe(S): return sum(max(0,j['amount']-sum(p['amt'] for p in j['pays'])) for j in S['jobs'] if j['amount'] is not None)
def links(S):
    bad=[];P={}
    for j in S['jobs']:
        for p in j['pays']:
            if p['tx']: P.setdefault(p['tx'],[]).append((j['id'],p['amt'],p['date']))
    X={t['id']:t for t in S['txs']}
    for k,v in P.items():
        t=X.get(k)
        if not t or len(v)>1 or v[0]!=(t['job'],t['in'],t['date']) or t['cat']!='sale': bad.append((k,v,t and (t['job'],t['in'],t['cat'])))
    for t in S['txs']:
        if t['job'] and t['id'] not in P: bad.append(('연결만 있고 입금 없음',t['id']))
    return bad
def make(r):
    am=[110000,220000,330000,550000,1100000];d=lambda:f'2026-{r.choice([10,11,12]):02}-{r.randint(1,22):02}';NM=['가가게','나식당','다카페','라약국','마학원']
    J=[dict(id=f'j{i}',client=r.choice(NM),work='',amount=r.choice(am+[None]),memo='',stage=r.randint(0,2),site=d(),due='',created='2026-10-01',pays=[dict(id=f'j{i}p{k}',date=d(),amt=r.choice(am),tx='') for k in range(r.choice([0,0,1]))]) for i in range(6)]
    X=[]
    for i in range(26):
        inc=r.random()<.45;X.append(dict(id=f't{i}',acc=r.choice(['a','c']) if not inc else 'a',date=d(),time='',desc=r.choice(NM+['김손님','이손님']) if inc else r.choice(['자재상','임대료','마트','국민연금','교회 헌금']),memo='',out=0 if inc else r.randint(1,90)*1000+r.randint(0,999),key='',apv='',cat='',job='',nox=0,**{'in':r.choice(am) if inc else 0}))
    return dict(v=1,jobs=J,accs=[dict(id='a',name='통장',bank='국민은행',last4='1111',type='bank'),dict(id='c',name='카드',bank='롯데카드',last4='2222',type='card')],txs=X,rules={},fmts={},set=dict(biz='',bank='',tmpl='',size=1,color=0,dark=0,tithe=1))
with sync_playwright() as p:
  b=fix(p.chromium.launch(),old=True);er=[]
  for seed in range(*map(int,sys.argv[1:3])) if len(sys.argv)>2 else range(6):
    r=random.Random(seed);c=b.new_context(viewport=dict(width=1440,height=900),offline=True);x=c.new_page();x.set_default_timeout(3000);x.on('pageerror',lambda e:er.append(str(e)));x.goto(F)
    x.evaluate("d=>localStorage.setItem('job-ledger-data',d)",json.dumps(make(r)));x.reload();log=[f'씨앗{seed}'];G=lambda:json.loads(x.evaluate("localStorage.getItem('job-ledger-data')"))
    def dialogs():
        for _ in range(6):
            d=x.locator('dialog[open]')
            if not d.count(): return
            B=d.last.locator('.ft button:visible, [data-j]:visible, [data-i]:visible');n=B.count();k=r.randrange(n);t=B.nth(k).inner_text().replace('\n',' ');log.append('['+t+']');CNT[t if len(t)<14 else '작업']=CNT.get(t if len(t)<14 else '작업',0)+1;B.nth(k).click();x.wait_for_timeout(15)
        while x.locator('dialog[open]').count(): x.keyboard.press('Escape');x.wait_for_timeout(20)
    def check():
        S=G();chk('연결 짝',links(S),[],log);chk('미수금',N(x.inner_text('#total')),owe(S),log)
        for m in('2026-10','2026-11','2026-12'):
            T=truth(S,m);x.evaluate("m=>{tab='an';mon=m;render()}",m);q=([N(x.inner_text(f'.br [data-m={k}]')) for k in('inn','out','net')] if x.locator('.br [data-m=net]').count() else [0,0,0])+x.evaluate("m=>(a=>a.buy||a.exp?[a.buy,a.exp,a.pur].filter(Boolean):[])(month(m))",m);chk('정산 '+m,q,[T['inn'],T['out'],T['net']]+T['sub'],log)
            x.evaluate("m=>{tab='home';mon=m;render()}",m);t=x.inner_text('main');chk('확정 안내 '+m,f"모르는 {T['un']}건은" in t,T['un']>0,log);x.locator('main .net').count() and chk('첫 화면 '+m,[N(x.inner_text(f'.net [data-m={k}]')) for k in('inn','out','net')],[T['inn'],T['out'],T['net']],log)
            x.evaluate("m=>{tab='ti';tm=m;render()}",m);chk('십일조 '+m,N(x.inner_text('#rt .t2 b')),T['tithe'],log)
    check()
    for step in range(28):
        a=r.choice(['cat']*5+['bulk','dup','undo','pay','why','link','unlk','detail','delpay'])
        if a in('cat','link','bulk','why','dup'): x.evaluate("()=>{tab='tx';tf=S.txs.some(t=>!t.cat)?'todo':'all';render()}")
        elif a in('unlk','detail'): x.evaluate("k=>{tab='tx';tf='all';const L=S.txs.filter(t=>k?t.job:1),t=L[0]||S.txs[0];mon=t.date.slice(0,7);render()}",a=='unlk')
        else: x.evaluate("()=>{tab='tab';render()}")
        L={'cat':'.rows tbody .pk input','bulk':'.rows tbody .pk input','undo':'main [data-a=undo]:not([disabled])','pay':'main [data-a=pay]','why':'.rows tbody [data-s=rc]','dup':'main [data-a=dup]','link':'.rows tbody .who','unlk':'.rows tbody tr:has-text("작업에서 받은 돈") .who','detail':'.rows tbody .who','delpay':'main .who'}[a];B=x.locator(L);n=B.count()
        if not n: continue
        if a!='undo': x.evaluate("$('#toast').hidden=true")
        k=r.randrange(n);log.append(a+':'+(B.nth(k).inner_text()[:12] if a!='why' else '줄에서'));CNT[a]=CNT.get(a,0)+1;B.nth(k).click() if a!='why' else B.nth(k).select_option(index=r.randrange(B.nth(k).locator('option').count()));x.wait_for_timeout(15)
        if a in('cat','bulk'):
            if a=='bulk':
                for _ in range(3): B.nth(r.randrange(n)).click()
                if x.locator('[data-a=pkN]').count() and r.random()<.5: x.click('[data-a=pkN]')
            if not x.locator('[data-s=pkC]').count() and x.evaluate('pk.size'): side(x,r.choice('io'))
            Z=x.locator('[data-s=pkC] option:not([value=""])')
            if Z.count(): m=r.randrange(Z.count());w=Z.nth(m).get_attribute('value');log.append(w);x.select_option('[data-s=pkC]',w);x.wait_for_timeout(15)
        if a in('link','unlk') and x.locator('dialog [data-do]').count(): Z=x.locator('dialog [data-do]');m=r.randrange(Z.count());log.append(Z.nth(m).inner_text());Z.nth(m).click();x.wait_for_timeout(15)
        if a=='delpay':
            x.locator('#rt [data-a=job]').last.click();D=x.locator('dialog [data-pd]')
            if D.count(): log.append('입금 삭제');CNT['입금 삭제']=CNT.get('입금 삭제',0)+1;D.first.click();x.wait_for_timeout(15)
            x.keyboard.press('Escape');x.wait_for_timeout(20)
        if a=='detail' and x.locator('dialog #c').count(): x.select_option('#c',r.choice(x.eval_on_selector_all('#c option','L=>L.map(o=>o.value)')))
        dialogs();check()
        if R[1]>3: break
    s=G();x.reload();chk('다시 열어도 같음',x.evaluate('S')==s,True,log);c.close()
    if R[1]>3: break
  if er: R[1]+=1;print('화면 오류',er[:3])
  print('누른 것',dict(sorted(CNT.items(),key=lambda k:-k[1])));print('통과',R[0],'실패',R[1]);b.close()
