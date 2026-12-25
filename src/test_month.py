"""석 달 치 모의 거래로 합계와 클릭 수 확인. python src/test_month.py"""
import random,openpyxl,json,sys,glob
from playwright.sync_api import sync_playwright
random.seed(7)
from util_test import *
U=str(TMP)+'/';F=html()
BUY=['하나자재','동방아크릴','명진출력','대성조명','서울크레인'];COST=['한국전력공사','KT통신요금','상가임대료','에스원'];PERS=['이마트 성수점','GS25 역삼','스타벅스','쿠팡','배달의민족','올리브영','CU편의점','다이소','넷플릭스','서울내과의원','약국','주유소SK','파리바게뜨','김밥천국','교보문고','CGV','미용실','세탁소','노브랜드','홈플러스','맥도날드','동네정육점','서점','꽃집','구글플레이']
FAM=['박영희','김민수'];names=lambda:random.choice('이최정강조윤장임한오')+random.choice(['서준','지우','도윤','하은','민재','수빈','현우','예진','태호','나연'])+''
def make(m):
    A=[];B=[];C=[];tr=dict(inn=0,buy=0,cost=0,ins=0,tithe=0)
    d=lambda:f'2026-{m:02}-{random.randint(1,20 if m==12 else 28):02} {random.randint(8,20):02}:{random.randint(0,59):02}:{random.randint(0,59):02}'
    for _ in range(14): v=random.randint(5,60)*55000;random.choice([A,B]).append((d(),names(),'타행이체',v,0));tr['inn']+=v
    for f in FAM:
        for _ in range(2): A.append((d(),f,'인터넷',random.randint(1,9)*100000,0))
    B.append((d(),'예금이자','결산',1234,0))
    for n in BUY:
        for _ in range(random.randint(1,4)):
            v=random.randint(10,120)*10000;(C if random.random()<.5 else A).append((d(),n,'인터넷',0,v));tr['buy']+=v
    for n in COST: v=random.randint(5,50)*10000;A.append((d(),n,'자동이체',0,v));tr['cost']+=v
    for n,v in(('국민건강보험',280000),('국민연금공단',240000)): A.append((d(),n,'자동이체',0,v));tr['ins']+=v
    A.append((d(),'은혜교회 헌금','인터넷',0,300000));tr['tithe']+=300000
    for _ in range(45): (C if random.random()<.75 else B).append((d(),random.choice(PERS),'체크',0,random.randint(3,150)*1000))
    for _ in range(3): v=random.randint(5,30)*100000;x=d();A.append((x,'김대표','인터넷',0,v));B.append((x,'김대표','인터넷',v,0))
    B.append((d(),'롯데카드','카드결제',0,1870000))
    def bank(R,f,no):
        R.sort();b=20000000;w=openpyxl.Workbook();s=w.active;s.append(['계좌번호',no]);s.append(['거래일시','적요','기재내용','출금금액','입금금액','거래후잔액'])
        for t,n,k,i,o in R: b+=i-o;s.append([t,k,n,o,i,b])
        w.save(f)
    bank(A,f'{U}A{m}.xlsx','국민은행 123-45-671111');bank(B,f'{U}B{m}.xlsx','기업은행 110-22-332222')
    w=openpyxl.Workbook();s=w.active;s.append(['롯데카드','카드번호 5310-****-****-3333']);s.append(['이용일','승인번호','가맹점명','이용금액','취소여부'])
    for i,(t,n,k,_,o) in enumerate(sorted(C)): s.append([t[:10],f'{m}{i:05}',n,o,''])
    w.save(f'{U}C{m}.xlsx');return tr,len(A)+len(B)+len(C)
T={m:make(m) for m in(10,11,12)}
with sync_playwright() as p:
  b=fix(p.chromium.launch(),old=True);x=b.new_page(viewport=dict(width=1897,height=912));x.set_default_timeout(6000);x.on('pageerror',lambda e:print('오류',e));x.goto(F);n=[0]
  def ck(l): l.click();n[0]+=1;x.wait_for_timeout(30)
  def pick(name,c):
      l=x.locator(f'main tr.u0:has(.who:text-is("{name}"))')
      if not l.count(): return
      ck(l.first.locator('.pk input'))
      if x.locator('[data-a=pkN]').count(): ck(x.locator('[data-a=pkN]'))
      x.select_option('[data-s=pkC]',c);n[0]+=2;x.wait_for_timeout(30);[ck(x.locator('dialog [data-y]').last) for _ in range(x.locator('dialog').count())]
  for m in(10,11,12):
    n[0]=0;x.click('nav [data-v=tx]')
    with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
    fc.value.set_files([f'{U}{k}{m}.xlsx' for k in 'ABC']);n[0]+=2
    for nm in('사업자','주거래','카드'):
      x.wait_for_timeout(350)
      if x.locator('dialog [name=nm]').count(): x.fill('[name=nm]',nm);ck(x.locator('dialog [data-y]'))
    x.wait_for_timeout(300);left0=x.locator('main tbody tr').count();H=x.evaluate('document.documentElement.scrollHeight');x.evaluate("$('#toast').hidden=true");x.screenshot(path=f'{U}{m}_시작.png',full_page=True)
    if x.locator('[data-a=dup]').count(): ck(x.locator('[data-a=dup]'));ck(x.locator('dialog [data-y]'));x.wait_for_timeout(100)
    only(x,'todo')
    if x.locator('[data-a=guess]').count(): ck(x.locator('[data-a=guess]'));[ck(e) for e in x.locator('.gl label:has-text("주유소") input').all()];ck(x.locator('dialog [data-y]'));x.wait_for_timeout(100)
    only(x,'todo');pick('주유소SK','priv')
    for f in FAM:
      pick(f,'priv')
    for q in BUY: pick(q,'pur')
    for q in COST+['국민건강보험','국민연금공단']: pick(q,'pur')
    pick('은혜교회 헌금','tithe');pick('예금이자','priv')
    for io,c in(('i','sale'),('o','priv')):
      if not x.evaluate("io=>S.txs.some(t=>!t.cat&&sideOf(t)===io)",io): continue
      only(x,'todo');ck(x.locator('.rows thead .pk input'));side(x,io);x.select_option('[data-s=pkC]',c);n[0]+=2;x.wait_for_timeout(200)
    rest=[r.replace('\n',' ').replace('\t',' ')[:70] for r in x.locator('main tbody tr.u0').all_inner_texts()]
    a=x.evaluate(f"month('2026-{m:02}')");tr=T[m][0]
    print(f'{m}월 거래 {T[m][1]}건 | 물어본 줄 {left0} | 화면 높이 {H} | 클릭 {n[0]}번 | 남은 것 {rest[:4]}')
    tr['co']=tr['buy']+tr['cost']+tr['ins'];tr['ins']=0
    for k,j in(('inn','inn'),('co','co'),('ins','ins'),('tithe','tpaid')):
      if tr[k]!=a[j]: print('실패 합계 다름',k,'정답',tr[k],'앱',a[j])
    x.screenshot(path=f'{U}{m}_끝.png',full_page=True)
