"""29판: 두 번 더해진 돈 묻기, 시각·요일, 숫자 글쇠, 쓰임, 카드별 기억, 통장별 합계. 자료는 모두 지어낸 것. 금액은 손으로 계산해 적었다"""
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    ok=a==b;R[0 if ok else 1]+=1
    if not ok: print('실패',n,'| 결과',a,'| 기대',b)
A=[dict(id='a',name='새마을금고',bank='새마을금고',last4='',type='bank'),dict(id='b',name='생활비',bank='국민은행',last4='',type='bank'),dict(id='s',name='롯데 회사',bank='',last4='1111',type='card'),dict(id='n',name='KB기업',bank='',last4='2222',type='card')]
def T(i,name,d,inn=0,out=0,cat='',acc='a',tm='',memo='',**k): return dict({'id':i,'acc':acc,'date':f'2026-12-{d:02d}','time':tm,'desc':name,'memo':memo,'in':inn,'out':out,'key':'','apv':'','cat':cat,'job':'','nox':0},**k)
def D(txs,**k): return dict(dict(v=1,jobs=[],accs=A,txs=txs,rules={},fmts={},mine=[],set={}),**k)
SPEND="()=>sum(spend('2026-12'),spv)"
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    def page(d,w=1400,h=850,**k):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=h),offline=True,**k).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(4000);x.goto(html());x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",d);x.reload();x.click('nav [data-v=tx]');return x
    cat=lambda x:x.evaluate("Object.fromEntries(S.txs.map(t=>[t.id,t.cat]))")
    names=lambda x:x.locator('.rows tbody .who').all_inner_texts()
    # 1. 두 번 더해진 돈
    X=[T('u1','가게',1,0,30000,'pur','s'),T('u2','식당',1,0,20000,'priv','n'),
       T('k1','롯데카드',10,0,500000,'priv'),                      # 카드 엑셀이 있으니 물음
       T('k2','KB기업카드',10,0,200000,'priv'),                    # 은행 기업카드도 알아봄
       T('k3','우리카드',10,0,90000,'priv'),                       # 엑셀이 없으니 안 물음
       T('m1','홍길동',11,0,300000,'priv','a','10:00'),T('m2','홍길동',11,300000,0,'priv','b','10:02'),
       T('m3','홍길동',11,300000,0,'priv','b','15:00'),           # 짝은 시각이 가까운 하나만
       T('p1','홍길동',12,0,800000,'priv','a','09:00','롯데카드값'),T('p2','홍길동',12,800000,0,'priv','b','09:01'), # 적요에 카드 이름이 있어도 옮긴 돈
       T('r0','롯데카드',13,0,70000,'priv'),T('r1','롯데카드',14,70000,0,'buy'),   # 낸 것과 같은 금액이 돌아옴
       T('r2','롯데카드',15,55000,0,''),                           # 손님 카드값일 수 있어 체크 안 함
       T('r3','롯데카드',16,99000,0,'sale'),                       # 매출로 정했으면 안 물음
       T('z1','거래처',17,0,40000,'pur'),T('z2','손님',17,40000,0,'sale','b')] # 회사로 정한 것끼리는 안 물음
    x=page(D(X));g=x.evaluate("dups().map(g=>[g.k,...g.L.map(t=>t.id)]).sort((a,b)=>a[1]<b[1]?-1:1)")
    eq('묻는 것',g,[['bill','k1'],['bill','k2'],['mv','m1','m2'],['mv','p1','p2'],['bill','r0'],['back','r1'],['back','r2']])
    eq('저절로 안 바뀜',cat(x),{t['id']:t['cat'] for t in X});s0=x.evaluate(SPEND)
    eq('알림 줄','7건' in x.inner_text('.br.w'),True);x.click('[data-a=dup]')
    eq('처음 체크',[x.locator('dialog label input:checked').count(),x.locator('dialog label:has-text("55,000") input').is_checked(),x.locator('dialog label:has-text("70,000") input').last.is_checked()],[6,False,True])
    x.click('dialog [data-x]');eq('취소하면 그대로',cat(x),{t['id']:t['cat'] for t in X})
    x.click('[data-a=dup]');x.locator('dialog label:has-text("KB기업카드") input').click();eq('단추 글',x.inner_text('dialog [data-y]'),'5건 빼기')
    # 개인으로 쓴 돈: 50만 + 30만 + 80만 + 7만 = 167만 줄어듦
    eq('줄어들 금액','1,670,000원 줄어듭니다' in x.inner_text('.dps'),True);x.click('dialog [data-y]');x.wait_for_timeout(80)
    eq('쓴 돈',s0-x.evaluate(SPEND),1670000);eq('정한 것만',{k for k,v in cat(x).items() if v!=next(t['cat'] for t in X if t['id']==k)},{'k1','m1','m2','p1','p2','r0','r1'})
    eq('다시 안 물음',x.evaluate('dups().length'),0);x.click('main [data-a=undo]');x.wait_for_timeout(60);eq('한 번에 되돌림',[cat(x),x.evaluate('dups().length')],[{t['id']:t['cat'] for t in X},7])
    y=[dict(t,date=t['date'].replace('2026-12','2026-09')) if t['id'] in('u1','u2') else t for t in X];z=x.evaluate("L=>{const o=S.txs;S.txs=L;const r=dups().filter(g=>g.k==='bill').length;S.txs=o;return r}",y);eq('카드 엑셀이 없는 달의 카드값은 안 물음',z,0)
    x.click('nav [data-v=my]');x.click('[data-a=mT][data-v=use]');eq('내 돈에도 안내',x.locator('main [data-a=dup]').count(),1)
    # 2. 시각과 요일. 2026-12-19 토, 20 일, 21 월
    X=[T('wa','금요일것',18,0,1000,'','a','18:40'),T('wb','토요일것',19,0,2000,'','s'),T('wc','일요일것',20,0,3000,'','a','09:05'),T('wd','월요일것',21,0,4000,'','a','12:00'),T('we','월요일둘',21,0,5000,'','a','08:00')]
    x=page(D(X));x.click('[data-a=ts][data-v=o]')
    eq('날짜 요일 시각',[r.locator('td').first.get_attribute('title') if x.evaluate('!pm') else r.locator('td').nth(1).get_attribute('title') for r in x.locator('.rows tbody tr').all()],['12월 18일 18:40','12월 20일 09:05','12월 21일 08:00','12월 21일 12:00']);eq('날짜 칸 글',' '.join(x.locator('.rows tbody td').first.inner_text().split()),'12.18 금')
    x.select_option('[data-s=wk]','we');eq('토·일만',[names(x),x.inner_text('.rows tfoot').split()],[['일요일것'],['토·일','1건','합계','3,000']]);x.select_option('[data-s=wk]','');eq('풀기',len(names(x)),4)
    x.locator('.rows .wd2:visible',has_text='월').first.click();eq('요일 글자를 누르면 그 요일',names(x),['월요일둘','월요일것']);eq('고른 것은 없음',x.locator('.rows input:checked').count(),0);x.select_option('[data-s=wk]','');eq('풀림',x.evaluate('wk'),'')
    # 3. 숫자 글쇠
    x.click('[data-a=ts][data-v=o]');x.keyboard.press('1');eq('안 고르면 숫자는 아무 일 없음',set(cat(x).values()),{''})
    pick(x,'월요일것');x.keyboard.press('2');x.wait_for_timeout(60);eq('2는 개인',cat(x)['wd'],'priv');pick(x,'월요일둘');pick(x,'일요일것');x.keyboard.press('Numpad1');x.wait_for_timeout(60);eq('1은 사업 지출, 두 건',[cat(x)['we'],cat(x)['wc']],['pur','pur'])
    pick(x,'금요일것');x.fill('#q','2');x.locator('#q').press('2');eq('찾기 칸에서 치면 안 나눠짐',cat(x)['wa'],'');x.fill('#q','');x.keyboard.press('Control+z')
    # 4. 쓰임: 회사용 카드 평일은 매입, 토·일은 물어봄. 집용은 개인
    import openpyxl
    def book(f,rows):
        w=openpyxl.Workbook();v=w.active;v.append(['롯데카드','카드번호 5310-****-****-1111']);v.append(['이용일자','승인번호','가맹점명','이용금액']);[v.append(q) for q in rows];w.save(TMP/f);return str(TMP/f)
    def imp(x,f):
        with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
        fc.value.set_files(f);x.wait_for_timeout(300)
        for _ in range(3):
            if x.locator('dialog [data-y]').count(): x.locator('dialog [data-y]').last.click();x.wait_for_timeout(200)
    rows=[['2026-12-18','1','처음가게',1000],['2026-12-19','2','처음가게',2000],['2026-12-21','3','네이버페이',3000]]
    byd=lambda x:{t['date'][8:]:t['cat'] for t in x.evaluate("S.txs.filter(t=>t.acc==='s')")}
    for use,want in(('biz',{'18':'pur','19':'','21':'pur'}),('home',{'18':'priv','19':'priv','21':'priv'}),('',{'18':'','19':'','21':''})):
        x=page(D([],accs=[dict(A[2],bank='롯데카드',**(dict(use=use) if use else {}))]));imp(x,book(f'u{use}.xlsx',rows));eq('쓰임 '+(use or '섞어 씀'),byd(x),want)
    x=page(D([T('q','가게',4,0,1000,'','s'),T('q2','가게',5,0,1000,'','s')]));x.evaluate("accDlg('s')");x.select_option('#us','biz');x.click('dialog [data-y]');x.wait_for_timeout(80);eq('고치기에서 정함',[x.evaluate("S.accs.find(a=>a.id==='s').use"),cat(x)['q'],cat(x)['q2']],['biz','pur','']);x.reload();eq('다시 열어도',x.evaluate("S.accs.find(a=>a.id==='s').use"),'biz')
    # 5. 네이버페이: 카드는 그 카드만 기억, 통장은 기억 안 함
    x=page(D([T('1','네이버페이',3,0,1000,'','s'),T('2','네이버페이',4,0,1000,'','n'),T('3','네이버페이',5,0,1000,'','a'),T('4','대성자재',6,0,1000,'','a')]));x.click('[data-a=ts][data-v=o]')
    for i in('1','3','4'): x.evaluate("i=>{pm=true;pk.clear();ta=txo(i).acc;TS='o';render();pk.add(i);render()}",i);bar(x,'pur')
    rl=x.evaluate('S.rules');eq('카드별로만 기억',[len(rl),any('대성자재' in k for k in rl),sum('네이버페이' in k for k in rl)],[2,True,1])
    eq('다음에 쓰는 규칙',x.evaluate("['s','n','a'].map(a=>ruleOf({acc:a,desc:'네이버페이',in:0,out:1,date:'2026-12-22'})||'')"),['pur','',''])
    # 6. 규칙은 새 구분이 더 많아졌을 때만 바뀜
    x=page(D([T(str(i),'주유소',i+1,0,1000,'pur') for i in range(3)]+[T('9','주유소',9,0,1000)],rules={'out|주유소':'pur'}));x.click('[data-a=ts][data-v=o]');x.click('[data-a=pm]');x.locator('.rows .pk input[data-v="9"]').click();bar(x,'priv');eq('한 건으로는 규칙이 안 바뀜',[cat(x)['9'],x.evaluate('S.rules')],['priv',{'out|주유소':'pur'}])
    # 7. 통장별로 보면 들어온 돈과 나간 돈 (계산 안 함까지)
    x=page(D([T('1','가',1,70000),T('2','나',2,0,20000,'skip'),T('3','다',3,0,5000,'pur'),T('4','라',3,0,9000,'pur','b')]));acc(x,'a');v=lambda:x.locator('.sum td.r').inner_text();x.click('[data-a=ts][data-v=i]');t=v();x.click('[data-a=ts][data-v=o]');eq('통장 합계',[t,v()],['70,000','25,000'])
    x=page(D([T('1','가',1,70000),T('2','나',2,0,20000,'','s')]));acc(x,'s');x.wait_for_timeout(60);eq('카드를 고르면 출금부터',[x.evaluate('TS'),names(x)],['o',['나']])
    # 8. 통장·카드 이름이 길거나 큰 금액, 폰과 큰 글씨에서 넘침 없음
    L=[T(str(i),'아주긴거래처이름주식회사'+str(i),1+i,0,123456789,'','s','23:59') for i in range(9)]+[T('k','롯데카드',10,0,500000,'priv')]
    for w in(768,1024,1366,1920):
        for z in(1,1.5):
            x=page(D(L,set=dict(size=z)),w,800,**(dict(has_touch=True,is_mobile=True) if w<500 else {}));x.evaluate("i=>goAcc(i)",'s');x.click('[data-a=pm]');x.locator('.rows tbody .pk input').first.click();eq(f'넘침 {w} {z}',x.evaluate("document.documentElement.scrollWidth<=innerWidth"),True)
            x.click('[data-a=dup]');eq(f'묻는 창 {w} {z}',x.evaluate("(d=>d.scrollWidth<=d.clientWidth+1&&d.getBoundingClientRect().right<=innerWidth)(document.querySelector('dialog'))"),True);x.click('dialog [data-x]')
    # 9. 손자료가 이상해도 멈추지 않음
    x=page(D([T('1','롯데카드',1,0,1000,'priv','없는통장'),T('2','',2,0,500,'','a','9:5'),T('3','현대카드',2,500,0,'','b','25:99')]));eq('이상한 자료',len(x.evaluate('dups()')),1)
    eq('화면 오류',er,[])
print('통과',R[0],'실패',R[1])
