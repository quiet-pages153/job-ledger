"""36판: 엑셀처럼 보는 거래내역, 짐작, 요일, 여러 건 고르기, 쪼개기, 되돌리기. 답은 손으로 계산해 적어 두었다"""
from playwright.sync_api import sync_playwright
from util_test import *
A=[dict(id='b1',name='사업 통장',bank='국민은행',last4='1111',type='bank',hd='거래기록사항'),dict(id='b2',name='집 통장',bank='우리은행',last4='2222',type='bank',hd='적요'),dict(id='c1',name='회사 카드',bank='롯데카드',last4='3333',type='card',hd='가맹점명')]
X=[]
def T(i,a,d,n,inn,out,c='',**k): X.append(dict(dict(id=i,acc=a,date='2026-'+d,time='',desc=n,memo='',out=out,key='',apv='',cat=c,job='',nox=0,**{'in':inn}),**k))
# 11월: 가람아크릴 다섯 번 모두 사업, 중앙마트 모두 개인
for q in range(9): T(f'o{q}','b1',f'11-{q+2:02d}',['가람아크릴','OO철물','새길상사'][q%3],0,10000,'pur')
T('o9','b2','11-03','중앙마트',0,20000,'priv');T('o10','b1','11-04','다온빌딩',500000,0,'sale')
T('i1','b1','12-01','다온빌딩',1000000,0,memo='선금');T('i2','b1','12-05','처음상사',300000,0);T('i3','b1','12-06','김가상',200000,0,'sale')
T('t1','b1','12-01','가람아크릴',0,50000);T('t2','b1','12-05','가람아크릴',0,70000);T('t3','b1','12-06','중앙마트',0,30000);T('t4','b1','12-07','네이버페이',0,40000);T('t5','b1','12-08','모르는가게',0,15000)
T('p1','b2','12-02','중앙마트',0,60000);T('p2','b2','12-02','낯선가게',0,5000)
T('k1','c1','12-03','가람아크릴',0,80000);T('k2','c1','12-04','가람아크릴',30000,0)
D=dict(v=1,jobs=[],accs=A,txs=X,rules={},fmts={},mine=[],set={})
ok=0
def eq(a,b,n):
    global ok
    assert a==b,(n,a,b);ok+=1
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);x=b.new_context(viewport=dict(width=1480,height=860),offline=True).new_page();E=[];x.on('pageerror',lambda e:E.append(str(e)));x.goto(html())
    ST=lambda d:(x.evaluate("d=>{localStorage.setItem('job-ledger-data',JSON.stringify(d));localStorage.setItem('job-ledger-meta',JSON.stringify({mvd:1,rev:0,backRev:0,backAt:'2026-12-20'}))}",d),x.reload(),x.wait_for_timeout(150))
    ST(D);c=lambda i:x.evaluate("i=>{const t=txo(i);return[rowV(t),t.g?1:0]}",i);net=lambda:x.locator('.net [data-m=net]').inner_text();names=lambda:x.locator('.rows tbody .who').all_inner_texts()
    sel=lambda i,v:(x.select_option(f'.ca select[data-v={i}]',v),x.wait_for_timeout(60))
    x.click('nav [data-v=tx]');eq(x.locator('.t h2').inner_text(),'사업 통장 2026년 12월','제목');eq(x.locator('.rows th').all_inner_texts()[1][:6],'거래기록사항','엑셀 제목 그대로')
    eq(names(),['다온빌딩','처음상사','김가상'],'입금만, 날짜 빠른 순');eq(net(),'200,000원','순수익')
    # 옛 자료는 저절로 채우지 않고, 단추를 눌러야 채운다
    eq(x.evaluate("S.txs.filter(t=>t.g).length"),0,'저절로 채우지 않음')
    x.click('[data-a=fill]');eq(c('i1'),['sale',1],'같은 이름은 사업 수입 짐작');eq(c('i2'),['',0],'처음 보는 이름은 모름');eq(net(),'1,200,000원','짐작 포함 순수익')
    eq('짐작 1건 포함' in x.locator('.net').inner_text(),True,'괄호 안내')
    x.click('[data-a=ts][data-v=o]');eq(names(),['가람아크릴','가람아크릴','중앙마트','네이버페이','모르는가게'],'출금');x.click('[data-a=fill]')
    eq([c(i) for i in('t1','t2','t3','t4','t5')],[['pur',1],['pur',1],['priv',1],['',0],['pur',1]],'이름·통장으로 짐작, 네이버페이는 모름')
    eq(net(),'1,065,000원','1200000-50000-70000-15000')
    # 한 줄 바꾸기: 자리는 그대로, 이름 같은 것도 바꾸기
    sel('t1','priv');eq(names()[0],'가람아크릴','바꿔도 제자리');eq(c('t1'),['priv',0],'사람이 정하면 짐작이 아님');eq(x.locator('[data-a=same]').inner_text(),'이름 같은 1건(12.05, 70,000원)도 바꾸기','같은 통장 같은 쪽만')
    x.click('[data-a=same]');eq(c('t2'),['priv',0],'같이 바뀜');eq(c('k1'),['',0],'다른 카드는 그대로');eq(net(),'1,185,000원','1200000-15000')
    x.click('[data-a=undo]');x.click('[data-a=undo]');eq(c('t1'),['pur',1],'되돌리면 짐작으로');eq(net(),'1,065,000원','되돌린 순수익')
    x.click('[data-a=gall]');eq([c(i)[1] for i in('t1','t2','t3','t5')],[0,0,0,0],'짐작 다 맞아요');eq(c('i1')[1],1,'안 보이는 입금은 그대로')
    # 카드값과 옮긴 돈
    sel('t4','card');eq(x.evaluate("[txo('t4').cat,txo('t4').cb]"),['skip',1],'카드값은 계산에서 뺌');eq(net(),'1,065,000원','카드값은 순수익에 영향 없음');eq(x.evaluate("flow('2026-12').card"),40000,'흐름의 카드값')
    sel('t4','skip');eq(x.evaluate("flow('2026-12').card"),0,'옮긴 돈으로 바꾸면 카드값 아님');sel('t4','');eq(c('t4'),['',0],'모름으로 되돌리기')
    # 정렬
    x.click('[data-a=so][data-v=amt]');eq(x.locator('.rows tbody td.r').all_inner_texts(),['70,000','50,000','40,000','30,000','15,000'],'큰 금액부터');x.click('[data-a=so][data-v=amt]');eq(x.locator('.rows tbody td.r').first.inner_text(),'15,000','작은 금액부터')
    x.click('[data-a=so][data-v=desc]');eq(names()[0:2],['가람아크릴','가람아크릴'],'이름순');x.click('[data-a=so][data-v=cat]');eq(names()[0],'네이버페이','구분순은 모름부터')
    # 요일: 12월 5일 토, 6일 일
    x.select_option('[data-s=wk]','we');eq(names(),['중앙마트','가람아크릴'][::1] if names()[0]=='중앙마트' else ['가람아크릴','중앙마트'],'토·일');eq(x.locator('.sum').inner_text().split(),['토·일','2건','합계','100,000'],'요일 합계');eq(net(),'1,065,000원','순수익은 달 전체')
    acc(x,'b2');eq(x.input_value('[data-s=wk]'),'we','통장을 옮겨도 요일 유지');x.select_option('[data-s=wk]','');eq(x.locator('.rows th').all_inner_texts()[1][:2],'적요','통장마다 제목')
    eq(x.evaluate("TS"),'o','나간 돈만 있으면 출금 탭');x.click('[data-a=fill]');eq([c('p1'),c('p2')],[['priv',1],['',0]],'한 건 있는 통장은 이름만')
    # 카드: 환불은 빼기로
    acc(x,'c1');eq(x.locator('.rows tbody td.r').all_inner_texts(),['80,000','-30,000'],'환불은 빼기');eq(x.locator('.sum td.r').inner_text(),'50,000','카드 합계');eq(x.locator('.tl .tbs').inner_text(),'쓴 돈 2','카드 탭')
    x.click('[data-a=fill]');eq([c('k1'),c('k2')],[['pur',1],['ref',1]],'카드와 환불 짐작');eq(net(),'1,015,000원','1065000-80000+30000')
    # 여러 건 고르기
    acc(x,'b1');x.click('[data-a=ts][data-v=o]');x.click('[data-a=pm]');x.locator('.rows tbody tr').nth(0).click(position=dict(x=70,y=18));x.locator('.rows tbody tr').nth(2).click(position=dict(x=70,y=18),modifiers=['Shift'])
    eq(x.locator('.pkn').inner_text(),'3건 고름 150,000원','셋 고름');x.keyboard.press('2');x.wait_for_timeout(80);eq([c(i)[0] for i in('t1','t2','t3')],['priv']*3,'숫자 2는 개인');x.click('[data-a=undo]');eq([c(i)[0] for i in('t1','t2','t3')],['pur','pur','priv'],'한 번에 되돌리기');x.click('[data-a=pm]')
    # 찾기: 모든 통장·카드, 모든 달
    x.fill('#q','가람');x.wait_for_timeout(100);eq(len(names()),7,'11월 3건 + 12월 4건');eq(x.locator('.rows th').count(),7,'통장 칸과 입금·출금 칸');x.fill('#q','80,000');x.wait_for_timeout(100);eq(len(names()),1,'금액으로');x.click('[data-a=qx]');eq(x.locator('.t h2').inner_text(),'사업 통장 2026년 12월','보던 곳으로')
    # 거래 창: 쪼개기와 삭제
    x.click('[data-a=tx][data-v=t2]');x.fill('dialog [name=p]','20000');x.select_option('dialog #c2','priv');x.click('dialog [data-y]');x.wait_for_timeout(80);eq(x.locator('.rows tbody td.r').all_inner_texts()[:3],['50,000','50,000','20,000'],'쪼갠 줄은 바로 아래');eq(net(),'1,035,000원','1015000+20000');x.click('[data-a=undo]');eq(net(),'1,015,000원','쪼개기 되돌리기')
    x.click('[data-a=tx][data-v=t2]');x.click('dialog [data-del]');x.wait_for_timeout(60);eq(len(names()),4,'삭제');x.click('[data-a=undo]');eq(len(names()),5,'삭제 되돌리기')
    # 볼 것이 다른 통장에 남으면 [남은 N건 보기]
    n=x.evaluate("S.txs.filter(t=>opn(t)&&t.date.startsWith('2026-12')).length");eq(x.locator('nav i').inner_text(),f'볼 것 {n}','메뉴 숫자')
    x.reload();x.wait_for_timeout(150);eq(x.evaluate("month('2026-12').net"),1015000,'다시 열어도 같음');eq(x.evaluate("S.txs.filter(t=>t.g).length>0"),True,'짐작 표시도 저장')
    # 폭마다 잘림이 없는지
    x.click('nav [data-v=tx]')
    for w in(1920,1480,1366,1100,961,790,640):
        x.set_viewport_size(dict(width=w,height=800));x.wait_for_timeout(80);eq(x.evaluate("document.documentElement.scrollWidth<=innerWidth"),True,f'폭 {w} 옆으로 밀림');eq(x.evaluate("[...document.querySelectorAll('#main button,#main th,.net b,#main td.r')].filter(e=>e.offsetWidth&&!e.matches('.who')&&e.scrollWidth>e.clientWidth+1).map(e=>e.innerText)"),[],f'폭 {w} 글씨 잘림')
    eq(E,[],'오류');b.close()
print('36판 시험 통과',ok)
