"""입금이 두 번 더해지거나 미수금이 안 줄지 않는지. python src/test_pay.py (연습 통장에는 12.11 최OO 2,750,000 입금이 있다)"""
from playwright.sync_api import sync_playwright
from util_test import *
F=html();FX=str(FIX)+'/';R=[0,0]
def eq(n,a,b):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 결과',a,'| 기대',b)
with sync_playwright() as p:
  b=fix(p.chromium.launch());er=[]
  def start(jobs,hand='',w=1440):
    c=b.new_context(viewport=dict(width=w,height=900),offline=True);x=c.new_page();x.set_default_timeout(6000);x.on('pageerror',lambda e:er.append(str(e)));x.goto(F)
    for n,a in jobs:
      x.locator('main [data-a=new]').first.click();x.fill('[name=client]',n);x.fill('[name=amount]',str(a));x.click('dialog button.p:text-is("저장")');x.wait_for_timeout(80)
    if hand: pay(x,hand)
    with x.expect_file_chooser() as f: x.locator('main [data-a=imp]').first.click()
    f.value.set_files(FX+'통장A.xlsx');x.wait_for_selector('[name=nm]');x.fill('[name=nm]','사업자');x.click('dialog [data-y]');x.wait_for_timeout(300);return x
  def pay(x,d): x.locator('main [data-a=pay]').first.click();x.fill('dialog input[type=date]',d);x.click('dialog button.p:text-is("저장")');x.wait_for_timeout(200)
  R12=lambda x:[x.evaluate("month('2026-12').inn"),x.inner_text('#total')]
  sale=lambda x:(x.locator('main tr:has-text("최OO") [data-c=sale]').first.click(),x.wait_for_timeout(200))
  def btn(x,s): x.locator(f'dialog button:text-is("{s}")').last.click();x.wait_for_timeout(200)
  M='2,750,000원';T='최가게',2750000
  for d in('2026-12-11','2026-12-22'):
    x=start([T],d);sale(x);btn(x,'취소');eq('취소는 그대로 '+d,R12(x)+[x.evaluate("S.txs.find(t=>t.desc==='최OO').cat")],[2750000,'0원',''])
    sale(x);x.keyboard.press('Escape');x.wait_for_timeout(200);eq('Esc도 그대로',R12(x),[2750000,'0원'])
    sale(x);btn(x,'같은 돈입니다');eq('같은 입금',R12(x),[2750000,'0원'])
  x=start([T],'2026-12-11');sale(x);btn(x,'다른 돈입니다');eq('다른 입금은 더함',R12(x),[5500000,'0원'])
  x=start([T]);sale(x);btn(x,'취소');eq('미수금 작업 취소',R12(x),[0,M]);sale(x);btn(x,'아닙니다');eq('매출로만',R12(x),[2750000,M])
  # 매출로만 정한 뒤 입금 기록: 취소하면 저장 안 함
  x.click('nav [data-v=tab]');pay(x,'2026-12-11');btn(x,'취소');eq('입금 창 취소',R12(x),[2750000,M]);x.click('dialog button.p:text-is("저장")');x.wait_for_timeout(200);btn(x,'같은 돈입니다');eq('입금 창 연결',R12(x),[2750000,'0원'])
  x=start([T]);sale(x);btn(x,'맞습니다');eq('연결하면 미수금 줄음',R12(x),[2750000,'0원'])
  x=start([T,('이가게',2750000)]);sale(x);btn(x,'작업 고르기');x.locator('dialog [data-j]').first.click();x.wait_for_timeout(200);eq('같은 금액 둘 중 고르기',R12(x),[2750000,M])
  x=start([('먼가게',990000)]);sale(x);eq('맞는 작업 없으면 안 물음',[x.locator('dialog').count()]+R12(x),[0,2750000,'990,000원'])
  # 자세히 고치는 창
  x=start([T],'2026-12-11');x.locator('main tr:has-text("최OO") .who').first.click();x.click('#rt [data-a=tx]');x.select_option('#c','sale');btn(x,'저장');btn(x,'취소');eq('자세히 창 취소',R12(x),[2750000,'0원']);btn(x,'저장');btn(x,'같은 돈입니다');eq('자세히 창 연결',R12(x),[2750000,'0원'])
  # 확정 전 안내
  eq('확정 전 안내','확정 전' in x.inner_text('.bd'),True);x.evaluate("S.txs.forEach(t=>t.cat=t.cat||'priv');render()");eq('다 나누면 안내 없음',['아직 확정' in x.inner_text('.bd'),'모두 분류함' in x.inner_text('.bd')],[False,True])
  # 계좌번호가 없는 엑셀을 겹치게 넣기
  import openpyxl
  def bk(f,rows):
    w=openpyxl.Workbook();v=w.active;v.append(['거래일시','적요','기재내용','출금금액','입금금액','거래후잔액']);[v.append(r) for r in rows];w.save(TMP/f);return str(TMP/f)
  r1,r2,r3=['2026-12-01 10:00:00','이체','손님갑',0,500000,1500000],['2026-12-02 10:00:00','이체','OO자재',200000,0,1300000],['2026-12-03 10:00:00','이체','손님을',0,100000,1400000]
  f1,f2=bk('no1.xlsx',[r1,r2]),bk('no2.xlsx',[r2,r3])
  for how,want in(('취소',[2,1]),('다른 통장',[4,2]),('같은 통장, 통장',[3,1])):
    x=b.new_context(viewport=dict(width=1440,height=900),offline=True).new_page();x.set_default_timeout(6000);x.on('pageerror',lambda e:er.append(str(e)));x.goto(F)
    for f in(f1,f2):
      with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
      fc.value.set_files(f);x.wait_for_selector('[name=nm]');x.fill('[name=nm]','통장');x.click('dialog [data-y]');x.wait_for_timeout(200)
    btn(x,how);eq('겹친 엑셀 '+how,x.evaluate('[S.txs.length,S.accs.length]'),want)
  eq('오류 없음',er,[]);print('통과',R[0],'실패',R[1]);b.close()
