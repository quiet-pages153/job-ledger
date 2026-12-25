"""31판: 조용히 틀리던 9가지와 이번 달 화면. 이름과 금액은 모두 지어낸 것. 기대 금액은 손으로 계산해 적었다"""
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
    nts=lambda x:[flat(t) for t in x.locator('main .br.w').all_inner_texts()]
    # 1. 카드값을 계산 안 함으로 정해도 이름으로 기억하지 않는다
    x=page();imp(x,bank('a9.xlsx',A,[('2026-09-05 10:00:00','한빛상가',0,5000000),('2026-09-14 09:00:00','롯데카드',800000,0)]),card('c9.xlsx','1111',[('2026-09-03','11111111','가나자재',800000)]))
    eq('카드값은 물음',ask(x),['bill']);x.click('[data-a=dup]');eq('넣은 카드 이름',"넣은 엑셀: 롯데카드" in x.inner_text('dialog') and '1111' in x.inner_text('dialog label'),True);x.click('dialog [data-y]');x.wait_for_timeout(60)
    eq('뺀 뒤',[see(x,'2026-09')[2],x.evaluate("Object.values(S.rules).filter(isNo).length")],[['09-14','롯데카드',-800000,'skip'],0])
    imp(x,bank('a11.xlsx',A,[('2026-11-05 10:00:00','한빛상가',0,5000000),('2026-11-14 09:00:00','롯데카드',700000,0)],13200000))
    eq('다음 카드값은 안 나눔으로 남음',see(x,'2026-11'),[['11-05','한빛상가',5000000,''],['11-14','롯데카드',-700000,'']])
    # 2. 석 달 안에 자료가 있던 카드가 없으면 알린다
    home(x,'2026-11');eq('자료 없는 카드',[t for t in nts(x) if '자료가 없는' in t][0].startswith('11월 자료가 없는 곳: 롯데카드'),True)
    cat(x,'2026-11','롯데카드','skip');home(x,'2026-11');eq('엑셀 없는 카드값',[t for t in nts(x) if '카드값' in t],['카드값 700,000원은 뺐는데 그 카드의 엑셀이 없습니다. 카드로 쓴 돈이 빠져 있습니다'])
    # 전 판이 기억해 둔 계산 안 함도 쓰지 않는다
    x=page(dict(v=1,jobs=[],accs=[],txs=[],rules={'out|롯데카드':'skip','out|박가상':'skip','out|나라문구':'pur'},fmts={},mine=[],set={}));imp(x,bank('o.xlsx',A,[('2026-11-14 09:00:00','롯데카드',700000,0),('2026-11-15 09:00:00','박가상',500000,0),('2026-11-16 09:00:00','나라문구',3000,0)]))
    eq('옛 기억',[r[3] for r in see(x)],['','','pur'])
    # 3. 빌린 돈: 사람 이름을 기억하지 않는다. 회사 카드에서 개인으로 기억한 곳은 묻는다
    x=page();imp(x,bank('a9b.xlsx',A,[('2026-09-05 10:00:00','박가상',3000000,0)]));cat(x,'2026-09','박가상','debt');imp(x,bank('a10b.xlsx',A,[('2026-10-05 10:00:00','박가상',500000,0)],6000000));eq('빌린 돈',[r[3] for r in see(x)],['debt','']);eq('매입 아님',M(x,'2026-09'),[0,0,0,0])
    x=page();imp(x,card('d9.xlsx','1111',[('2026-09-03','21111111','중앙마트',50000)]));cat(x,'2026-09','중앙마트','priv');x.evaluate("S.accs[0].use='biz'");imp(x,card('d10.xlsx','1111',[('2026-10-05','31111111','중앙마트',400000)]));eq('회사 카드의 개인 기억',see(x,'2026-10')[0][3]+str(x.evaluate("S.txs.at(-1).g||0")),'priv1')
    x=page();imp(x,card('e9.xlsx','1111',[('2026-09-03','21111112','중앙철물',50000)]));cat(x,'2026-09','중앙철물','pur');x.evaluate("S.accs[0].use='home'");imp(x,card('e10.xlsx','1111',[('2026-10-05','31111112','중앙철물',400000)]));eq('집 카드의 매입 기억',see(x,'2026-10')[0][3]+str(x.evaluate("S.txs.at(-1).g||0")),'pur1')
    # 4. 같은 분, 같은 금액이어도 이름이 다르면 묻는다. 한 번 확인한 이름 짝은 다음부터 저절로
    x=page();imp(x,bank('a4.xlsx',A,[('2026-10-05 10:15:10','가나자재',300000,0)]),bank('b4.xlsx',B,[('2026-10-05 10:15:40','한빛상가',0,300000)]));eq('이름이 다르면 저절로 빼지 않고 물음',[['skip' in r for r in see(x)],ask(x)],[[False,False],['mv']])
    x=page();imp(x,bank('a4b.xlsx',A,[('2026-10-05 10:15:10','홍길동국민',300000,0)]),bank('b4b.xlsx',B,[('2026-10-05 10:15:40','길동홍',0,300000)]));eq('처음엔 물음',ask(x),['mv']);x.click('[data-a=dup]');x.click('dialog [data-y]');x.wait_for_timeout(60)
    imp(x,bank('a4c.xlsx',A,[('2026-11-05 10:15:10','홍길동국민',200000,0)],8700000),bank('b4c.xlsx',B,[('2026-11-05 10:15:40','길동홍',0,200000)],9300000));eq('아는 짝은 저절로',[r[3] for r in see(x,'2026-11')],['skip','skip'])
    x=page();imp(x,bank('a4d.xlsx',A,[('2026-10-05 10:15:10','이체',300000,0)]),bank('b4d.xlsx',B,[('2026-10-05 10:15:40','이체',0,300000)]));eq('이체라는 말은 이름이 아님',ask(x),['mv'])
    # 9. 자정을 넘긴 이체(달도 바뀜)
    x=page();imp(x,bank('a5.xlsx',A,[('2026-10-31 23:59:50','홍길동',300000,0)]),bank('b5.xlsx',B,[('2026-11-01 00:00:10','홍길동',0,300000)]));eq('자정',[ask(x),[r[3] for r in see(x)]],[['mv'],['','']])
    x.click('[data-a=dup]');x.click('dialog [data-y]');x.wait_for_timeout(60);eq('자정 뺌',[r[3] for r in see(x)],['skip','skip']);home(x,'2026-10');eq('달이 갈린 옮긴 돈도 통장과 맞음',flat(x.inner_text('.fe')),'통장에서 줄어든 돈 300,000')
    x=page();imp(x,bank('a5b.xlsx',A,[('2026-10-05 23:40:00','홍길동',300000,0)]),bank('b5b.xlsx',B,[('2026-10-06 00:10:00','홍길동',0,300000)]));eq('30분 차이는 짝이 아님',ask(x),[])
    # 5. 손으로 적은 작업 입금과 겹치는 매출
    T=lambda i,n,v:dict(id=i,acc='ba',date='2026-10-05',time='10:00',desc=n,memo='',out=0,key='',apv='',cat='',job='',nox=0,**{'in':v})
    J=[dict(id='j1',client='한빛상가',work='간판',amount=300000,memo='',stage=2,site='2026-10-01',due='',created='2026-10-01',pays=[dict(id='p1',date='2026-10-05',amt=300000,tx='')])]
    x=page(dict(v=1,jobs=J,accs=[dict(id='ba',name='사업자',bank='국민은행',last4='1111',type='bank')],txs=[T('t1','한빛상가',300000),T('t2','별학원',200000)],rules={},fmts={},mine=[],set={}))
    x.click('nav [data-v=tx]');x.evaluate("()=>{pk.add('t1');pk.add('t2');render();pkCat('sale','i')}");x.wait_for_timeout(80);eq('겹치는 입금',x.inner_text('dialog h4'),'1건은 이미 적어 둔 입금과 같습니다');x.click('dialog [data-y]');x.wait_for_timeout(80);eq('나머지만 매출',[M(x,'2026-10')[0],[r[3] for r in see(x)]],[500000,['sale','']])
    # 6. 달마다 시트를 나눈 엑셀. '전체' 시트가 있어도 두 번 들어가지 않는다. 계좌가 다르면 따로
    r9=[('2026-09-05 10:00:00','가게일',0,100000),('2026-09-06 10:00:00','가게이',30000,0)];r10=[('2026-10-05 10:00:00','가게삼',0,200000),('2026-10-06 10:00:00','가게사',40000,0)]
    w=openpyxl.Workbook();v=sheet(w.active,A,r9);sheet(w.create_sheet('10월'),A,r10,v);w.save(TMP/'s1.xlsx');x=page();imp(x,str(TMP/'s1.xlsx'));eq('두 시트',[len(see(x)),M(x,'2026-10')[3],asked],[4,2,['이 거래가 맞나요?']])
    w=openpyxl.Workbook();sheet(w.active,A,r9+r10);v=sheet(w.create_sheet('9월'),A,r9);sheet(w.create_sheet('10월'),A,r10,v);w.save(TMP/'s2.xlsx');x=page();imp(x,str(TMP/'s2.xlsx'));eq('전체 시트',len(see(x)),4)
    w=openpyxl.Workbook();sheet(w.active,A,r9);sheet(w.create_sheet('b'),B,r10);w.save(TMP/'s3.xlsx');x=page();imp(x,str(TMP/'s3.xlsx'));eq('계좌가 다른 시트',[len(see(x)),x.evaluate("S.accs.map(a=>a.last4)")],[4,['1111','2222']]);x.keyboard.press('Control+z');x.wait_for_timeout(60);eq('한 번에 되돌림',len(see(x)),0)
    w=openpyxl.Workbook();sheet(w.active,A,r9);v=w.create_sheet('해외');v.append(['승인일자','상점','청구액']);[v.append([d,'해외가게',5000]) for d in('2026-09-01','2026-09-02')];w.save(TMP/'s4.xlsx');x=page();imp(x,str(TMP/'s4.xlsx'));eq('다른 모양 표는 알림',[len(see(x)),any('안 넣은 표가 1개' in a for a in asked)],[2,True])
    # 7. 취소
    o=('2026-09-20','41111111','가나자재',900000,'');c=('2026-10-02','41111111','가나자재',900000,'취소')
    x=page();imp(x,card('k10.xlsx','1111',[c,('2026-10-03','51111111','나라문구',7000,'')],can=True));imp(x,card('k9.xlsx','1111',[o,('2026-09-21','61111111','나라문구',8000,'')],can=True));eq('취소가 먼저',see(x),[['09-21','나라문구',-8000,''],['10-03','나라문구',-7000,'']])
    x=page();n9=[('2026-09-20','','커피집',4500,''),('2026-09-20','','커피집',4500,''),('2026-09-21','','나라문구',8000,'')];n10=[('2026-10-02','','커피집',4500,'취소'),('2026-10-03','','나라문구',7000,'')]
    imp(x,card('m9.xlsx','1111',n9,can=True));imp(x,card('m10.xlsx','1111',n10,can=True));eq('번호 없는 취소는 하나만',sum(r[1]=='커피집' for r in see(x)),1);imp(x,card('m10b.xlsx','1111',n10+[('2026-10-04','','별약국',100,'')],can=True));eq('다시 넣어도 하나만',[sum(r[1]=='커피집' for r in see(x)),len(see(x))],[1,4])
    x=page();imp(x,card('q1.xlsx','1111',n9,can=True));imp(x,card('q2.xlsx','1111',n9+n10,can=True));eq('한 파일에 산 것과 취소',[sum(r[1]=='커피집' for r in see(x)),len(see(x))],[1,3])
    x=page();imp(x,card('q3.xlsx','1111',[('2026-10-02','','커피집',9999,'취소'),('2026-10-03','','커피집',4500,'')],can=True));imp(x,card('q4.xlsx','1111',[('2026-10-05','','커피집',9999,''),('2026-10-06','','커피집',10,'')],can=True));eq('취소보다 나중에 산 것은 남음',len(see(x)),3)
    # 8. 열두 파일을 넣고 한 번에 되돌리기
    x=page();F=[bank(f'z{i}.xlsx',A,[(f'2026-{i:02d}-05 10:00:00',f'가게{i}',0,1000*i)],9000000+sum(1000*k for k in range(1,i))) for i in range(1,13)];imp(x,*F);[x.wait_for_timeout(100) for _ in range(80) if not x.evaluate('S.txs.length===12&&UN.length===1')];eq('열두 파일',len(see(x)),12);x.keyboard.press('Control+z');x.wait_for_timeout(80);eq('한 번에 되돌림(12)',[len(see(x)),x.evaluate('S.accs.length'),x.evaluate('UN.length')],[0,0,0])

    # 이번 달 화면. 들어온 돈 5,000,000+200,000(개인)+300,000(빌림) / 회사 1,000,000-100,000(환불) / 카드값 800,000 / 개인 600,000 / 십일조 400,000 / 갚음 500,000
    # 늘어난 돈 5,500,000-900,000-800,000-600,000-400,000-500,000=2,300,000. 순수익 5,000,000-900,000-카드 회사 700,000=3,400,000
    def t(i,n,inn=0,out=0,cat='',acc='ba',d='05',**k): return dict({'id':i,'acc':acc,'date':f'2026-11-{d}','time':'10:00','desc':n,'memo':'','in':inn,'out':out,'key':'','apv':'','cat':cat,'job':'','nox':0},**k)
    AC=[dict(id='ba',name='사업자',bank='국민은행',last4='1111',type='bank'),dict(id='bb',name='생활비',bank='우리은행',last4='2222',type='bank'),dict(id='ca',name='롯데카드',bank='롯데카드',last4='4444',type='card')]
    X=[t('a','한빛상가',5000000,0,'sale'),t('b','어머니',200000,0,'priv'),t('c','박가상',300000,0,'debt'),t('d','가나자재',0,1000000,'pur'),t('e','가나자재',100000,0,'pur'),t('f','롯데카드',0,800000,'skip'),t('g','아파트관리비',0,600000,'priv',acc='bb'),t('h','교회',0,400000,'tithe'),t('i','박가상',0,500000,'debt'),
       t('m1','홍길동',0,250000,'skip',mv='m2',mc=''),t('m2','홍길동',250000,0,'skip',acc='bb',mv='m1',mc=''),t('k1','나라철물',0,750000,'pur',acc='ca'),t('k2','나라철물',50000,0,'pur',acc='ca'),t('k3','중앙마트',0,320000,'priv',acc='ca')]
    D=dict(v=1,jobs=[],accs=AC,txs=X,rules={},fmts={},mine=[],set={})
    x=page(D);eq('첫 화면',[x.evaluate('[tab,mon]'),x.locator('nav button').all_inner_texts()],[['home','2026-11'],['이번 달','거래내역','사업내역','개인내역','카드내역','내 돈','설정']]);eq('미수금 없음','미수금' in x.inner_text('body') or '업무일지' in x.inner_text('body') or '새 작업' in x.inner_text('body'),False)
    eq('순수익 줄',[flat(x.inner_text(f'.net [data-m={k}]')) for k in('inn','out','net')],['5,000,000','1,600,000','3,400,000원']);eq('비율','수입의 68%' in x.inner_text('.net'),True)
    eq('흐름',[flat(q) for q in x.locator('.fw').all_inner_texts()],['들어온 돈사업 수입과 그 밖에 받은 돈 5,500,000','사업 지출자재, 외주, 경비 − 900,000','카드값카드로 쓴 돈을 낸 것 − 800,000','개인 지출집과 가족 − 600,000','십일조 − 400,000','빌리고 갚은 돈쓴 돈 아님 − 500,000','통장에 늘어난 돈 2,300,000'])
    eq('카드와 개인',[flat(q) for q in x.locator('.h2c>div').all_inner_texts()],['카드로 쓴 돈1,020,000원 사업 지출 700,000 개인 지출 320,000','개인 지출920,000원 통장에서 600,000 카드로 320,000'])
    eq('옮긴 돈','옮긴 돈 250,000원은' in x.inner_text('main'),True);eq('알림 없음',nts(x),[])
    x.click('[data-v=co][data-a=dtl]');eq('어디에 썼나',flat(x.inner_text('dialog')),'사업 지출, 통장에서 2026년 11월, 2건 900,000원 가나자재 2건 900,000 닫기');x.click('dialog [data-x]')
    x.click('.tl [data-v=an]');eq('한 해',[x.inner_text('main h2'),x.locator('nav [aria-current]').inner_text(),x.locator('h3',has_text='작업내용별').count()],['2026년 한 해','이번 달',0]);x.click('.tl [data-v=home]');x.click('.hm [data-v=ti]');eq('십일조',x.evaluate('tab'),'ti');x.click('nav [data-v=home]')
    # 무작위 자료로 '들어온 돈 − 줄들 = 통장 입금 − 통장 출금'과 '매입 = 통장 회사 + 카드 회사 + 현금 회사'
    eq('언제나 맞음',x.evaluate("""()=>{let s=7,bad=0;const r=n=>(s=s*16807%2147483647)%n,C=Object.keys(CAT).concat('');for(let k=0;k<400;k++){S.accs=[{id:'a',type:'bank',name:'a',bank:'',last4:''},{id:'b',type:'bank',name:'b',bank:'',last4:''},{id:'c',type:'card',name:'c',bank:'롯데카드',last4:''},{id:'h',type:'cash',name:'h',bank:'',last4:''}];S.txs=Array.from({length:25},(_,i)=>{const o=r(2),v=1+r(99999);return{id:'x'+i,acc:'abch'[r(4)],date:'2026-1'+(r(2))+'-0'+(1+r(9)),time:'',desc:['롯데카드','가','나'][r(3)],memo:'',in:o?0:v,out:o?v:0,key:'',apv:'',cat:C[r(C.length)],job:'',nox:0}});
      for(let i=0;i<24;i+=2)if(!r(3)){const a=S.txs[i],b=S.txs[i+1];Object.assign(a,{acc:'a',in:0,out:500,cat:'skip',mv:b.id});Object.assign(b,{acc:'b',in:500,out:0,cat:'skip',mv:a.id})}
      const f=flow('2026-11'),B=S.txs.filter(t=>t.date.startsWith('2026-11')&&'ab'.includes(t.acc)),d=sum(B,t=>t.in-t.out),l=f.inn-f.co-f.card-f.priv-f.tithe-f.debt-f.un-f.etc;if(d!==f.delta||l!==d||month('2026-11').out!==f.co+f.cco+f.hco)bad++}S=load();render();return bad}"""),0)
    # 빠진 거래: 잔액이 끊기면 알린다. 순서가 뒤섞여도, 달이 바뀌어도 이어지면 조용하다
    g=[('2026-10-05 10:00:00','가게일',0,100000),('2026-10-06 10:00:00','가게이',30000,0),('2026-11-06 10:00:00','가게삼',50000,0),('2026-11-07 10:00:00','가게사',20000,0),('2026-11-08 10:00:00','가게오',0,5000)]
    x=page();imp(x,bank('g1.xlsx',A,g));home(x,'2026-11');eq('이어짐',[t for t in nts(x) if '잔액' in t],[])
    x=page();imp(x,bank('g2.xlsx',A,g[:3]),bank('g3.xlsx',A,g[4:],9000000+100000-30000-50000-20000));home(x,'2026-11');eq('빠진 거래',[t for t in nts(x) if '잔액' in t],['국민은행 11월 8일에서 잔액이 이어지지 않습니다. 빠진 거래가 있는지 봐 주세요'])
    # 빈 앱, 업무일지를 쓰던 사람
    x=page();eq('빈 앱',[x.evaluate('tab'),x.locator('nav button').count(),x.locator('main .drop').count()],['home',7,1])
    x=page(dict(D,jobs=J));eq('작업이 있으면 그대로 보임',[x.evaluate('tab'),x.locator('nav button').all_inner_texts()[:3],x.locator('#total').count()],['tab',['이번 달','업무일지','달력보기'],1])
    # 폭과 큰 글씨: 넘치거나 잘리는 곳
    for w,h,z in((1920,950,1),(1366,700,1),(1366,700,1.3),(1024,768,1),(768,900,1)):
        x=page(dict(D,set=dict(size=z)),w,h);x.wait_for_timeout(80);eq(f'넘침 {w} {z}',x.evaluate("[document.documentElement.scrollWidth-innerWidth>1,[...document.querySelectorAll('main *')].filter(e=>!e.closest('svg')&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline').map(e=>e.className+e.textContent.slice(0,20))]"),[False,[]])
        if z==1: x.screenshot(path=str(SHOTS/f'31_{w}.png'),full_page=w<800)
    for w,z in((1024,1.3),(1366,1)): # 고를 구분이 빠지지 않는다
        x=page(dict(D,set=dict(size=z)),w,800);x.click('nav [data-v=tx]')
        for io in 'io': x.evaluate("v=>{pm=true;pk.clear();ta='ba';A.ts({v})}",io);x.locator('.rows tbody .pk input').first.click();eq(f'구분 다 나옴 {w} {z} {io}',cats(x),['사업 수입','개인 수입','내 통장에서 옮김','빌린 돈','환불받은 돈'] if io=='i' else ['사업 지출','개인 지출','내 통장으로 옮김','빚 갚은 돈','카드값','십일조'])
    eq('화면 오류',er,[]);b.close()
print('통과',R[0],'실패',R[1])
