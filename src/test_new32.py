"""32판: 일부 취소, 짝이 깨진 옮긴 돈, 체크카드 두 번, 매출로 넣은 옮긴 돈. 이름과 금액은 모두 지어낸 것. 기대 금액은 손계산"""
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
    def cat(x,m,n,c): x.evaluate("async([m,n,c])=>{pk.clear();S.txs.filter(t=>t.date.startsWith(m)&&t.desc.includes(n)).forEach(t=>pk.add(t.id));await pkCat(c,c==='sale'?'i':'o')}",[m,n,c]);x.wait_for_timeout(40)
    see=lambda x,m='':x.evaluate("m=>S.txs.filter(t=>t.date.startsWith(m)).map(t=>[t.date.slice(5),t.desc,t.in-t.out,t.cat]).sort()",m)
    ask=lambda x:x.evaluate("dups().map(g=>g.k)")
    M=lambda x,m:x.evaluate("m=>{const a=month(m);return[a.inn,a.out,a.net,a.un]}",m)
    def home(x,m): x.click('nav [data-v=home]');x.evaluate("m=>{mon=m;render()}",m);x.wait_for_timeout(40)
    flat=lambda s:' '.join(s.split())
    nts=lambda x:[flat(t) for t in x.locator('main .nt').all_inner_texts()]
    C=lambda f,rows:card(f,'1111',rows,can=True);O=('2026-11-03','11111111','가나자재',100000,'정상');K=lambda v,d='2026-11-05':(d,'11111111','가나자재',v,'취소')
    out=lambda x:x.evaluate("sum(S.txs,t=>t.out)");n=lambda x:x.evaluate("S.txs.length");nop=('2026-11-20','22222222','다라문구',1000,'정상')
    # 1 일부 취소: 넣는 순서가 달라도, 다시 넣어도 10만 - 3만 = 7만 (+다라문구 1천)
    f0,f1,f2,f3=C('o.xlsx',[O,nop]),C('k.xlsx',[nop,K(-30000)]),C('ok.xlsx',[O,nop,K(-30000)]),C('k2.xlsx',[nop,K(-70000,'2026-11-09')])
    for nm,L in dict(한파일=[f2],한파일두번=[f2,f2],원래뒤취소=[f0,f1],취소먼저=[f1,f0],원래뒤둘다=[f0,f2],다시원래=[f0,f1,f0,f1],둘다뒤원래=[f2,f0]).items():
        x=page()
        for f in L: imp(x,f)
        eq('일부 취소 '+nm,[out(x),n(x)],[71000,2])
    imp(x,f3);eq('나머지도 취소하면 빠짐',[out(x),n(x)],[1000,1])
    x=page();imp(x,C('pos.xlsx',[O,nop,K(30000)]));eq('취소 금액이 양수여도',out(x),71000)
    x=page();imp(x,C('full.xlsx',[O,nop,K(-100000)]));eq('전부 취소',[out(x),n(x)],[1000,1])
    x=page();imp(x,C('two.xlsx',[('2026-11-03','11111111','가나자재',50000,'정상'),('2026-11-03','11111111','가나자재',50000,'정상'),K(-50000)]));eq('같은 번호 두 줄 중 하나만',out(x),50000)
    # 2 짝이 깨지면
    two=lambda t1='10:00:00',t2='10:00:00',a='홍길동',c='홍길동':(bank('a.xlsx',A,[('2026-11-03 '+t1,a,1000000,0)]),bank('b.xlsx',B,[('2026-11-03 '+t2,c,0,1000000)]))
    cs=lambda x:x.evaluate("S.txs.slice().sort((a,b)=>b.out-a.out).map(t=>t.cat+(t.mv?'+':''))")
    def pair(*k): x=page();imp(x,*two(*k));return x
    x=pair();eq('짝',cs(x),['skip+','skip+']);x.evaluate("commit(()=>{S.txs=S.txs.filter(t=>!t.in)},'지움')");eq('한쪽 지움',cs(x),['']);x.evaluate('undo()');eq('되돌리면 짝도 돌아옴',cs(x),['skip+','skip+'])
    x.evaluate("async()=>{pk.clear();pk.add(S.txs.find(t=>t.out).id);await pkCat('priv','o')}");eq('한쪽 개인',[cs(x),ask(x)],[['priv',''],[]]);x.reload();eq('껐다 켜도',cs(x),['priv',''])
    x=pair();x.evaluate("commit(()=>{const i=S.txs.find(t=>t.in).acc;S.txs=S.txs.filter(t=>t.acc!==i);S.accs=S.accs.filter(a=>a.id!==i)},'통장 삭제')");eq('통장 삭제',cs(x),['']);imp(x,two()[1]);eq('다시 넣으면 다시 짝',cs(x),['skip+','skip+'])
    # 3 매출로 넣은 옮긴 돈
    x=pair('10:00:00','10:02:00','홍길동','사업자이체');x.evaluate("async()=>{pk.clear();pk.add(S.txs.find(t=>t.in).id);await pkCat('sale','i')}");eq('매출로 넣어도 물음',[ask(x),M(x,'2026-11')[0]],[['mv'],1000000]);x.click('[data-a=dup]');x.click('dialog [data-y]');x.wait_for_timeout(60);eq('맞다고 하면 빠짐',[cs(x),M(x,'2026-11')[0]],[['skip+','skip+'],0])
    x=pair('10:00:00','15:00:00','가나자재','행복치킨');x.evaluate("async()=>{for(const[k,c,io]of[['in','sale','i'],['out','pur','o']]){pk.clear();pk.add(S.txs.find(t=>t[k]).id);await pkCat(c,io)}}");eq('우연히 같은 금액은 묻지 않음',ask(x),[])
    # 4 체크카드
    def chk(name='가나자재'):
        x=page();imp(x,bank('p4.xlsx',A,[('2026-11-03 10:00:00','가나자재',50000,0)]),card('p4c.xlsx','1111',[('2026-11-03','11111111',name,50000)]));x.evaluate("commit(()=>S.txs.forEach(t=>t.cat='pur'),'x')");return x
    x=chk();eq('체크카드 물음',[ask(x),M(x,'2026-11')[1]],[['chk'],100000]);x.click('[data-a=dup]');eq('어디에 있는지',['롯데카드에도 있음' in x.inner_text('dialog')],[True]);x.click('dialog [data-y]');x.wait_for_timeout(60);eq('한 번만 셈',[ask(x),M(x,'2026-11')[1]],[[],50000])
    x=chk();x.click('[data-a=dup]');x.click('dialog [data-n="0"]');x.click('dialog [data-y]');x.wait_for_timeout(60);eq('아니라고 하면 그대로',[ask(x),M(x,'2026-11')[1]],[[],100000])
    x=chk('바사철물');eq('이름이 다르면 묻지 않음',ask(x),[]);x.evaluate("commit(()=>{S.accs.find(a=>a.type==='card').pay={chk:1}},'x')");eq('체크카드로 정한 카드면 물음',ask(x),['chk'])
    # 5 안 나눈 거래: 위 금액이 어느 달인지, 다른 달 건수
    x=page();imp(x,bank('m.xlsx',A,[('2026-10-03 10:00:00','가나자재',1000,0),('2026-11-03 10:00:00','다라문구',2000,0),('2026-11-04 10:00:00','바사철물',3000,0)]));x.click('nav [data-v=biz]');t=flat(x.inner_text('main'));eq('달과 건수',['사업내역 2026년 11월' in t,'순수익 -3,000원 적자 짐작 1건 포함, 모르는 1건은 아직 안 넣음: 출금 2,000원' in t,x.inner_text('nav [data-v=tx] i')],[True,True,'볼 것 3']);x.click('nav [data-v=tx]')
    # 6 도중에 오류가 나면 반만 바뀌지 않는다. 창 두 개에서 한쪽이 먼저 지운 거래
    s=x.evaluate('JSON.stringify(S)');x.evaluate("commit(()=>{S.txs[0].cat='priv';S.txs.pop();null.x},'x')");x.wait_for_timeout(60);eq('반만 바뀌지 않음',[x.evaluate('JSON.stringify(S)')==s,'바꾸지 못했습니다' in x.inner_text('dialog')],[True,True]);x.click('dialog [data-y]')
    y=x.context.new_page();y.goto(html());x.evaluate("txDlg(S.txs[0].id)");y.evaluate("commit(()=>{S.txs.shift()},'지움')");x.wait_for_timeout(150);x.locator('dialog [data-y]').last.click();x.wait_for_timeout(80);eq('다른 창에서 지운 거래',[x.evaluate('S.txs.length'),y.evaluate('S.txs.length'),'바꾸지 못했습니다' in x.locator('dialog').last.inner_text()],[2,2,True])
    eq('화면 오류',er,[]);b.close()
print('통과',R[0],'실패',R[1]);sys.exit(1 if R[1] else 0)
