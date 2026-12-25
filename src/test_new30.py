"""30판: 시각과 금액이 같은 옮긴 돈은 저절로 빼고, [보기]에서 되돌린다. 자료는 모두 지어낸 것. 금액은 손으로 계산해 적었다"""
import json,openpyxl
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    ok=a==b;R[0 if ok else 1]+=1
    if not ok: print('실패',n,'| 결과',a,'| 기대',b)
A=[dict(id='ba',name='사업자',bank='국민은행',last4='1111',type='bank'),dict(id='bb',name='생활비',bank='새마을금고',last4='2222',type='bank'),dict(id='bc',name='비상금',bank='우리은행',last4='3333',type='bank'),dict(id='ca',name='카드',bank='롯데카드',last4='4444',type='card')]
def T(i,name,d,tm,inn=0,out=0,cat='',acc='ba',**k): return dict({'id':i,'acc':acc,'date':f'2026-12-{d:02d}','time':tm,'desc':name,'memo':'','in':inn,'out':out,'key':'','apv':'','cat':cat,'job':'','nox':0},**k)
def D(txs,**k): return dict(dict(v=1,jobs=[],accs=A,txs=txs,rules={},fmts={},mine=[],set={}),**k)
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    def page(d=None,w=1400,h=850,**k):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=h),offline=True,accept_downloads=True,**k).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(4000);x.goto(html())
        if d: x.evaluate("d=>{localStorage.setItem('job-ledger-data',JSON.stringify(d))}",d);x.reload()
        x.click('nav [data-v=tx]');d and x.evaluate("()=>{ta='ba';TS='i';render()}");return x
    S=lambda x:json.loads(x.evaluate("localStorage.getItem('job-ledger-data')"))
    cat=lambda x:{t['id']:t['cat'] for t in S(x)['txs']}
    tabs=lambda x:x.locator('.tl .tbs button').all_inner_texts()
    X=[T('m1','홍길동',3,'10:00',0,300000,'priv'),T('m2','홍길동',3,'10:00:41',300000,0,'priv','bb'),   # 저절로
       T('n1','홍길동',4,'11:20',0,50000,''),T('n2','홍길동',4,'11:20',50000,0,'','bc'),               # 저절로, 안 나눈 것
       T('t1','홍길동',5,'09:00',0,70000,'priv'),T('t2','홍길동',5,'09:03',70000,0,'priv','bb'),       # 시각이 달라 물음
       T('u1','홍길동',6,'',0,80000,'priv'),T('u2','홍길동',6,'',80000,0,'priv','bb'),                 # 시각이 없어 물음
       T('z1','홍길동',7,'00:00',0,90000,'priv'),T('z2','홍길동',7,'00:00',90000,0,'priv','bb'),       # 00:00은 못 믿음
       T('q1','홍길동',8,'08:00',0,10000,'priv'),T('q2','홍길동',8,'08:00',10000,0,'priv','bb'),T('q3','손님',8,'08:00',10000,0,'','bc'), # 후보가 둘이라 물음
       T('s1','거래처',9,'12:00',0,40000,'pur'),T('s2','손님',9,'12:00',40000,0,'sale','bb'),          # 회사로 나눈 것은 그대로
       T('c1','가게',10,'12:00',0,6000,'priv','ca'),T('c2','아무개',10,'12:00',6000,0,'priv','bb'),    # 카드는 짝이 아님
       T('h1','홍길동',11,'12:00',0,1000,'priv'),T('h2','홍길동',11,'12:00',1000,0,'priv','ba')]       # 같은 통장 안은 짝이 아님
    C0={t['id']:t['cat'] for t in X};WANT=dict(C0,m1='skip',m2='skip',n1='skip',n2='skip')
    # 1. 전부터 있던 자료: 열면 한 번 빠지고 알림과 표시
    x=page(D(X));eq('저절로 뺀 것',cat(x),WANT);eq('표시',x.locator('.mo [data-a=mvs]').text_content(),'옮긴 돈 2건 보기')
    # 입금 70,000+80,000+90,000+10,000+10,000+40,000+6,000+1,000 / 출금 70,000+80,000+90,000+10,000+40,000+6,000+1,000
    eq('탭 건수',tabs(x),[f"입금 {sum(t['in']>0 and t['acc']=='ba' for t in X)}",f"출금 {sum(t['out']>0 and t['acc']=='ba' for t in X)}"])
    eq('나머지는 물음',sorted(x.evaluate("dups().flatMap(g=>g.L.map(t=>t.id)).filter(i=>!'q2 q3'.includes(i))")),['q1','t1','t2','u1','u2','z1','z2']);eq('묻는 건수',x.evaluate('dups().length'),4)
    x.click('[data-a=ts][data-v=o]');eq('줄에 어디로 갔는지',x.locator('.rows tbody td',has_text='옮김').all_inner_texts(),['생활비로 옮김','비상금으로 옮김']) if 0 else eq('메모에 어디로 갔는지',[q for q in x.evaluate("S.txs.filter(t=>t.date<'2026-12-05').map(memoT)")],['생활비로 옮김','사업자에서 옮겨 옴','비상금으로 옮김','사업자에서 옮겨 옴'])
    # 되돌리면 다시 열어도 저절로 빼지 않고 묻는다
    x.click('main [data-a=undo]');x.wait_for_timeout(60);eq('되돌림',[cat(x),x.evaluate('dups().length'),x.locator('.mo [data-a=mvs]').count()],[C0,6,0]);x.reload();x.click('nav [data-v=tx]');eq('다시 열어도 그대로',cat(x),C0)
    # 2. [보기]에서 하나만 되돌리기
    x=page(D(X));x.evaluate('mvDlg()');eq('보기 창',[x.locator('dialog label b').all_inner_texts(),x.inner_text('dialog [data-y]'),x.inner_text('.dps')],[['사업자 → 비상금','사업자 → 생활비'],'확인','2건 350,000원']);x.click('dialog [data-y]');x.wait_for_timeout(80);eq('확인은 그대로',cat(x),WANT)
    x.evaluate('mvDlg()');x.locator('dialog label:has-text("300,000") input').click();eq('단추',[x.inner_text('dialog [data-y]'),x.inner_text('.dps')],['1건 다시 계산에 넣기','1건 50,000원']);x.click('dialog [data-y]');x.wait_for_timeout(60)
    eq('전 구분으로 돌아감',cat(x),dict(WANT,m1='priv',m2='priv'));eq('다시 안 물음',x.evaluate("dups().some(g=>g.L.some(t=>t.id==='m1'))"),False);x.reload();x.click('nav [data-v=tx]');eq('다시 열어도',[cat(x)['m1'],cat(x)['n1']],['priv','skip'])
    # 3. 노란 줄에서 확인한 것도 [보기]에 나온다
    x=page(D(X));x.click('[data-a=dup]');x.click('dialog [data-y]');x.wait_for_timeout(80);eq('묻고 뺀 것까지',x.locator('.mo [data-a=mvs]').text_content(),'옮긴 돈 6건 보기')
    # 4. 29판에서 이미 확인해 둔 자료: 구분은 안 바뀌고 표시만 생긴다
    x=page(D([dict(X[0],cat='skip'),dict(X[1],cat='skip')]));eq('이미 뺀 것',[cat(x),x.locator('.mo [data-a=mvs]').count(),x.locator('main [data-a=undo]').is_disabled()],[dict(m1='skip',m2='skip'),1,True])
    # 5. 엑셀 넣기: 두 통장을 따로 넣어도, 한 번에 넣어도 빠진다. 같은 엑셀을 지우고 다시 넣어도 된다
    def book(f,no,rows):
        w=openpyxl.Workbook();v=w.active;v.append(['계좌번호',no]);v.append(['거래일시','적요','기재내용','출금금액','입금금액','거래후잔액']);[v.append(r) for r in rows];w.save(TMP/f);return str(TMP/f)
    F1=book('n1.xlsx','국민은행 123-45-671111',[['2026-12-01 10:15:03','이체','홍길동',200000,0,800000],['2026-12-02 11:00:00','이체','나가게',30000,0,770000]])
    F2=book('n2.xlsx','기업은행 110-22-332222',[['2026-12-01 10:15:04','이체','홍길동',0,200000,200000],['2026-12-03 09:00:00','이체','김손님',0,55000,255000]])
    def imp(x,*f):
        with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
        fc.value.set_files(list(f));x.wait_for_timeout(400)
        for _ in range(4):
            if x.locator('dialog [data-y]').count(): x.locator('dialog [data-y]').last.click();x.wait_for_timeout(250)
    byn=lambda x:sorted((t['desc'],t['cat']) for t in S(x)['txs'])
    G=[('김손님',''),('나가게',''),('홍길동','skip'),('홍길동','skip')]
    x=page();imp(x,F1);eq('한쪽만 있을 때',byn(x),[('나가게',''),('홍길동','')]);imp(x,F2);eq('다른 쪽을 넣으면 빠짐',byn(x),G);eq('알림 글','옮긴 돈 1건은 계산에서 뺐습니다' in x.inner_text('#toast'),True)
    x.click('main [data-a=undo]');x.wait_for_timeout(80);eq('넣기와 함께 되돌림',byn(x),[('나가게',''),('홍길동','')])
    x=page();imp(x,F1,F2);eq('한 번에 넣기',[byn(x),'옮긴 돈 1건은 계산에서 뺐습니다' in x.inner_text('#toast')],[G,True]);x.click('main [data-a=undo]');x.wait_for_timeout(80);eq('한 번에 되돌림',S(x)['txs'],[])
    x=page();imp(x,F1,F2);more(x,'wipe');x.select_option('#wa',index=1);x.click('dialog [data-y]');x.wait_for_timeout(100);n=len(S(x)['txs']);imp(x,F1);imp(x,F2);eq('지우고 다시 넣어도 빠짐',[n,byn(x)],[2,G])
    # 6. 백업을 되살리면 옛 자료에서도 빠진다
    f=TMP/'job-ledger-backup-t.json';f.write_text(json.dumps(dict(app='job-ledger',v=1,date='2026-12-20',data=D(X))),encoding='utf8');x=page();x.click('nav [data-v=set]');x.click('[data-a=st][data-v=save]')
    with x.expect_file_chooser() as fc: x.click('[data-a=restore]')
    fc.value.set_files(str(f));x.wait_for_selector('dialog [data-y]');x.click('dialog [data-y]');x.wait_for_timeout(200);eq('되살린 자료',cat(x),WANT)
    # 7. 짝이 사라진 자료, 엉뚱한 짝
    x=page(D([T('a1','홍길동',1,'10:00',0,5000,'skip',mv='없음',mc='priv'),T('a2','홍길동',2,'10:00',0,7000,'skip',mv='a1',mc='엉뚱')]));eq('짝 없는 표시는 안 나옴',[x.locator('.mo [data-a=mvs]').count(),len(cat(x))],[0,2])
    # 8. 좁은 창과 큰 글씨
    L=[T(f'k{i}','홍길동',1+i,'10:00',0,123456789,'priv') for i in range(9)]+[T(f'l{i}','홍길동',1+i,'10:00',123456789,0,'priv','bb') for i in range(9)]
    for w in(768,1024,1366,1920):
        for z in(1,1.5):
            x=page(D(L,set=dict(size=z)),w,800,**(dict(has_touch=True,is_mobile=True) if w<500 else {}));eq(f'넘침 {w} {z}',[x.evaluate("document.documentElement.scrollWidth<=innerWidth"),x.locator('.mo [data-a=mvs]').count()==1],[True,True])
            x.evaluate('mvDlg()');eq(f'보기 창 {w} {z}',x.evaluate("(d=>d.scrollWidth<=d.clientWidth+1&&d.getBoundingClientRect().right<=innerWidth)(document.querySelector('dialog'))"),True)
    eq('화면 오류',er,[])
print('통과',R[0],'실패',R[1])
