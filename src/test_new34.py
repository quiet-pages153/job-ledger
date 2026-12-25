"""34판: 은행 메모를 빠짐없이 읽기, 늘 보이기, 다시 넣으면 메모만 채우기, 카드 엑셀의 [매입] 칸. 이름과 금액은 모두 지어낸 것"""
import json,openpyxl,sys
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    ok=a==b;R[0 if ok else 1]+=1
    if not ok: print('실패',n,'| 결과',a,'| 기대',b)
def sheet(v,no,rows,bal=9000000):
    v.append(['계좌번호',no]);v.append(['거래일시','적요','기재내용','출금금액','입금금액','거래후잔액'])
    for d,n,o,i in rows: bal+=i-o;v.append([d,'이체',n,o,i,bal])
    return bal
def bank(f,no,rows,bal=9000000): w=openpyxl.Workbook();sheet(w.active,no,rows,bal);w.save(TMP/f);return str(TMP/f)
def card(f,l4,rows,co='롯데카드',can=False,name='이용일자'):
    w=openpyxl.Workbook();v=w.active;v.append([co,f'카드번호 5310-****-****-{l4}']);v.append(['이용일자','승인번호','가맹점명','이용금액']+(['취소여부'] if can else []))
    for r in rows: v.append(list(r))
    w.save(TMP/f);return str(TMP/f)
A,B='국민은행 123-45-671111','우리은행 110-22-332222'
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    def page(d=None,w=1366,h=800):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=h),offline=True).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(5000);x.goto(html())
        if d: x.evaluate("d=>{localStorage.setItem('job-ledger-data',JSON.stringify(d))}",d);x.reload()
        return x
    asked=[]
    def imp(x,*f):
        asked.clear();x.click('nav [data-v=tx]')
        with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
        fc.value.set_files(list(f));x.wait_for_timeout(350)
        for _ in range(30):
            if not x.locator('dialog [data-y]').count(): break
            asked.append(x.locator('dialog h4').last.inner_text());x.locator('dialog [data-y]').last.click();x.wait_for_timeout(200)
    flat=lambda s:' '.join(s.split())
    ask=lambda x:x.evaluate("dups().map(g=>g.k)")
    M=lambda x,m:x.evaluate("m=>{const a=month(m);return[a.inn,a.out,a.net,a.un]}",m)
    H1=['거래일시','출금금액','입금금액','거래후잔액','','거래내용','','거래기록사항','거래점','','이체메모','','거래메모']
    def nh(f,rows,h=H1,no=A):
        w=openpyxl.Workbook();v=w.active;v.append(['계좌번호',no]);v.append(h)
        for r in rows: v.append(r)
        w.save(TMP/f);return str(TMP/f)
    r1=lambda d,n,o,i,b,m1='',m2='':[d+' 10:00:00',o,i,b,'','인터넷이체','',n,'지점','',m1,'',m2]
    Q=[r1('2026-12-01','홍길동',1000,0,9000,'회비'),r1('2026-12-02','김가상',2000,0,7000,'','월세'),r1('2026-12-03','박가상',3000,0,4000,'모임','저녁값'),r1('2026-12-04','이가상',500,0,3500),r1('2026-12-05','최가상',500,0,3000,'같은말','같은말'),r1('2026-12-06','정가상',0,700,3700,'정가상'),r1('2026-12-07','손가상',0,300,4000,'가'*60,'나'*60)]
    W={'홍길동':'회비','김가상':'월세','박가상':'모임, 저녁값','이가상':'','최가상':'같은말','정가상':'','손가상':('가'*60+', '+'나'*60)[:80]}
    ms=lambda x:x.evaluate("Object.fromEntries(S.txs.map(t=>[t.desc,t.memo]))")
    # 1 두 칸 모두 읽기. 껐다 켜도 같음
    x=page();f=nh('a.xlsx',Q);imp(x,f);eq('두 칸 모두',ms(x),W);x.reload();eq('껐다 켜도',ms(x),W)
    # 2 33판에서 메모 없이 들어간 자료를 다시 넣으면 메모만 채움. 구분, 금액, 짝, 규칙은 그대로
    x.evaluate("()=>commit(()=>{const c=['pur','priv','skip','','tithe','sale','debt'];S.txs.forEach((t,i)=>{t.cat=c[i];t.memo=t.desc==='박가상'?'모임':t.desc==='최가상'?'직접 적은 메모':''})},'x')")
    core="JSON.stringify([S.txs.map(({memo,...t})=>t),S.rules,S.accs,month('2026-12'),{...flow('2026-12'),L:0}])";c0=x.evaluate(core);u0=x.evaluate('UN.length');imp(x,f)
    eq('메모만 채움',ms(x),dict(W,최가상='직접 적은 메모'));eq('나머지는 그대로',x.evaluate(core)==c0,True);eq('묻지 않음',asked,[]);eq('알림','메모를 채운 것 4건' in x.inner_text('#toast'),True)
    x.keyboard.press('Control+z');x.wait_for_timeout(80);eq('되돌리면 전 메모',ms(x)['홍길동'],'');imp(x,f);imp(x,f);eq('또 넣으면 이미 있다고 알림',asked[:1],['이미 모두 들어 있는 파일입니다'])
    # 3 새 거래가 섞인 파일, 파일 두 개
    x=page();imp(x,f);x.evaluate("()=>commit(()=>S.txs.forEach(t=>{t.memo='';t.cat='priv'}),'x')");g=nh('b.xlsx',Q+[r1('2026-12-08','새가상',100,0,3900,'새메모')]);imp(x,g);eq('새 거래와 함께',[ms(x),x.evaluate("S.txs.filter(t=>t.cat==='priv').length")],[dict(W,새가상='새메모'),7])
    x=page();k=nh('c.xlsx',[r1('2026-12-01','다가상',10,0,90,'둘째메모')],no=B);imp(x,f,k);x.evaluate("()=>commit(()=>S.txs.forEach(t=>t.memo=''),'x')");imp(x,f,k);eq('파일 두 개',[ms(x),x.evaluate('S.txs.length')],[dict(W,다가상='둘째메모'),8])
    # 4 이름이 빈 칸이어도 두 번 들어가지 않음. 거래메모만 있는 모양, 적요가 이름인 모양
    e=nh('e.xlsx',[r1('2026-12-01','',1000,0,9000,'','메모뿐'),r1('2026-12-02','나가상',1000,0,8000)]);x=page();imp(x,e);n=x.evaluate('S.txs.length');imp(x,e);eq('빈 이름',[n,x.evaluate('S.txs.length')],[2,2])
    x=page();imp(x,nh('h.xlsx',[[1,'2026-12-01 10:00:00',1000,0,9000,'이체','홍길동','지점','거래메모글']],['순번','거래일시','출금금액','입금금액','거래후잔액','거래내용','거래기록사항','거래점','거래메모']));eq('거래메모만',ms(x),{'홍길동':'거래메모글'})
    # 5 화면: 앱 글이 있어도 메모가 먼저 보임. 세 내역과 엑셀에도
    T=lambda i,n,m,c='',o=1000,**k:dict({'id':i,'acc':'a','date':'2026-12-05','time':'','desc':n,'memo':m,'in':0,'out':o,'key':'','apv':'','cat':c,'job':'','nox':0},**k)
    x=page(dict(v=1,jobs=[],accs=[dict(id='a',name='사업자',bank='국민은행',last4='1',type='bank'),dict(id='b',name='생활비',bank='우리은행',last4='2',type='bank')],rules={},fmts={},mine=[],set={},txs=[T('1','롯데카드','메모C'),T('2','OO마트','메모D','priv'),T('3','가나자재','<b>메모G</b>','pur'),T('5','홍길동','메모E','skip',5000,mv='6',mc=''),dict(T('6','홍길동','메모F','skip',0,mv='5',mc='',acc='b'),**{'in':5000})]))
    x.click('nav [data-v=tx]');sm=lambda n:x.locator(f'.rows tbody tr:has(.who:text-is("{n}")) small').first.inner_text()
    x.click('[data-a=ts][data-v=o]');eq('출금',[flat(sm('롯데카드'))[:14],flat(sm('홍길동')),sm('OO마트'),sm('가나자재')],['메모C 카드 대금으로 보입','메모E 생활비로 옮김','메모D','<b>메모G</b>']);x.click('[data-a=ts][data-v=i]');eq('입금',flat(sm('홍길동')),'메모F 사업자에서 옮겨 옴')
    x.fill('#q','메모F');x.wait_for_timeout(80);eq('메모로 찾기',x.locator('.rows tbody tr').count(),1);x.fill('#q','')
    x.click('nav [data-v=biz]');eq('사업내역','<b>메모G</b>' in x.inner_text('.rr'),True);x.click('nav [data-v=prv]');eq('개인내역','메모D' in x.inner_text('.rr'),True)
    for w in(1024,1366,1920): x.set_viewport_size(dict(width=w,height=768));eq(f'넘침 {w}',x.evaluate("()=>{S.txs.forEach(t=>t.memo='긴메모'.repeat(26));return['tx','biz','prv'].map(k=>{tab=k;TS='';tf='all';render();return document.documentElement.scrollWidth>innerWidth})}"),[False]*3)
    # 카드값만 물을 때의 말. 일부만 체크를 빼면 그것은 다시 안 묻고 안 나눔으로 남음
    AK=[dict(id='a',name='사업자',bank='국민은행',last4='1',type='bank'),dict(id='c',name='롯데카드',bank='롯데카드',last4='4',type='card')]
    x=page(dict(v=1,jobs=[],accs=AK,rules={},fmts={},mine=[],set={},txs=[T('1','롯데카드','',o=70000),T('2','롯데카드값','',o=30000),T('3','가나자재','','pur',100000,acc='c',date='2026-12-01'),T('4','가나자재','','pur',100000,acc='c',date='2026-11-20')]))
    x.click('nav [data-v=tx]');n0=M(x,'2026-12')[2];eq('알림 줄','카드값이 맞는지 볼 것이 2건' in x.inner_text('.dpn'),True);x.click('[data-a=dup]');eq('묻는 말',[x.inner_text('dialog h4'),x.inner_text('dialog [data-y]')],['카드값이 맞나요?','네, 2건은 카드값입니다']);x.screenshot(path=str(SHOTS/'34_카드값.png'))
    x.locator('dialog label input').last.click();eq('하나 빼면',x.inner_text('dialog [data-y]'),'네, 1건은 카드값입니다');x.click('dialog [data-y]');x.wait_for_timeout(60);eq('카드값과 안 나눔',[x.evaluate("S.txs.filter(t=>t.acc==='a').map(t=>t.cat).sort()"),ask(x),M(x,'2026-12')[2]],[['','skip'],[],n0])
    # 6 카드 엑셀의 [매입] 칸은 이름이 아니다 (33판에서 잘못 읽던 것). 카드의 부분취소 표시는 다시 넣어도 새로 붙지 않음
    w=openpyxl.Workbook();v=w.active;v.append(['이용일','승인번호','매입','매장','승인금액'])
    for i,(a,c) in enumerate((('갑을병','가나상사'),('정무기','가나상사'),('경신임','다라문구'),('계자축','가나상사'),('인묘진','다라문구')),1): v.append([f'2026-12-0{i}',f'1234567{i}',a,c,1000*i])
    w.save(TMP/'m.xlsx');x=page();imp(x,str(TMP/'m.xlsx'));eq('매입 칸',sorted(set(ms(x))),['가나상사','다라문구'])
    eq('화면 오류',er,[]);b.close()
print('통과',R[0],'실패',R[1]);sys.exit(1 if R[1] else 0)
