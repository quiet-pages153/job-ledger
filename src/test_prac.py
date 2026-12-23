"""연습해 보기가 진짜 자료를 건드리지 않는지, 엑셀 확인 창, 폰 화면. python src/test_prac.py"""
from playwright.sync_api import sync_playwright
from util_test import *
F=html();FX=str(FIX)+'/';SH=str(SHOTS)+'/';R=[0,0]
def eq(n,a,b):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 결과',a,'| 기대',b)
with sync_playwright() as p:
  b=fix(p.chromium.launch(),True);er=[];c=b.new_context(viewport=dict(width=1440,height=850),offline=True);x=c.new_page();x.set_default_timeout(6000);x.on('pageerror',lambda e:er.append(str(e)));x.goto(F)
  store=lambda:x.evaluate("JSON.stringify(Object.entries(localStorage).sort())")
  un=lambda:x.inner_text('.bd .bn>b')
  x.screenshot(path=SH+'9_첫화면.png');s0=store();x.click('main [data-a=pracOn]');eq('빈 앱에서 연습',[store()==s0,x.inner_text('#total')],[True,'4,590,000원']);x.screenshot(path=SH+'9_연습.png')
  x.click('main tr:has-text("행복치킨") [data-c=sale]');x.click('dialog [data-y]');x.wait_for_timeout(100);eq('1단계',[x.inner_text('#total'),un()],['2,290,000원','2,300,000원'])
  eq('출금 탭 안내',['위의 [출금]을 누르고' in x.inner_text('.pr'),x.locator('main tr:has-text("OO자재")').count()],[True,0]);x.click('[data-a=ts][data-v=o]');x.click('tr:has-text("OO자재") [data-c=pur]');eq('2단계 230만-117만',un(),'1,130,000원');x.click('tr:has-text("건물임대료") [data-c=pur]');eq('3단계 -70만',un(),'430,000원')
  x.click('tr:has-text("OO마트") [data-c=priv]');x.click('tr:has-text("OO주유소") [data-c=pur]');x.wait_for_timeout(100);eq('끝 -7.2만',[un(),'다 했습니다' in x.inner_text('.pr')],['358,000원',True]);x.screenshot(path=SH+'9_연습끝.png')
  x.click('main [data-a=undo]');eq('연습 되돌리기',un(),'430,000원');eq('저장 안 됨',store(),s0)
  for a in('imp','paste'): x.locator(f'main [data-a={a}]').first.click();eq('연습 중 막기 '+a,'연습 중입니다' in x.inner_text('dialog'),True);x.click('dialog [data-y]');x.wait_for_timeout(80)
  x.click('nav [data-v=set]');x.click('[data-a=color][data-v="2"]')
  for a in('backup','restore'): x.locator(f'#rt [data-a={a}]').first.click();eq('연습 중 막기 '+a,'연습 중입니다' in x.inner_text('dialog'),True);x.click('dialog [data-y]');x.wait_for_timeout(80)
  x.click('[data-a=pracOff]');x.wait_for_timeout(100);eq('끝내면 비어 있음',[store()==s0,x.inner_text('#total'),x.evaluate('S.jobs.length+S.txs.length+S.set.color'),x.locator('.pr').count()],[True,'0원',0,0])
  # 진짜 자료가 있을 때
  x.locator('main [data-a=new]').first.click();x.fill('[name=client]','진짜가게');x.fill('[name=amount]','550000');x.click('dialog button.p:text-is("저장")');x.wait_for_timeout(100);s1=store()
  x.click('nav [data-v=set]');x.click('[data-a=pracOn]');x.wait_for_timeout(100);x.click('main tr:has-text("행복치킨") [data-c=sale]');x.click('dialog [data-y]');x.wait_for_timeout(100)
  y=c.new_page();y.goto(F);eq('다른 창은 진짜 자료',y.inner_text('#total'),'550,000원');y.locator('main [data-a=new]').first.click();y.fill('[name=client]','둘째');y.fill('[name=amount]','100000');y.click('dialog button.p:text-is("저장")');y.wait_for_timeout(150);s2=store();eq('연습 창은 연습 그대로',x.inner_text('#total'),'2,290,000원')
  x.click('main .ndn [data-a=todo]');x.click('tr:has-text("OO자재") [data-c=pur]');eq('다른 창 자료 안 덮음',store(),s2);x.click('[data-a=pracOff]');x.wait_for_timeout(100);eq('끝내면 최신 진짜 자료',x.inner_text('#total'),'650,000원');y.close()
  x.click('nav [data-v=set]');x.click('[data-a=pracOn]');x.click('main tr:has-text("행복치킨") [data-c=sale]');x.click('dialog [data-y]');x.reload();eq('연습 중 새로 고침',[x.inner_text('#total'),store()==s2],['650,000원',True])
  # 엑셀 확인 창
  def imp(f):
    with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
    fc.value.set_files(FX+f);x.wait_for_selector('#ck')
  imp('통장A.xlsx');eq('맞으면 표 접음',[x.evaluate("$('#mp').open"),x.inner_text('dialog h4'),x.locator('#pv tr').count()],[False,'이 거래가 맞나요?',4]);x.screenshot(path=SH+'9_엑셀확인.png')
  x.click('#mp summary');sels=x.locator('#mp select');n=[sels.nth(i).input_value() for i in range(sels.count())].index('in');sels.nth(n).select_option('');x.wait_for_timeout(80);eq('칸을 틀리면 경고',['맞지 않습니다' in x.inner_text('#ck'),x.evaluate("$('#mp').open")],[True,True]);sels.nth(n).select_option('in');x.wait_for_timeout(80);eq('다시 맞춤','모두 맞습니다' in x.inner_text('#ck'),True)
  x.fill('[name=nm]','사업자');x.click('dialog [data-y]');x.wait_for_timeout(300)
  # 폰
  for w,k in((360,1),(360,1.3),(360,1.6),(390,1)):
    x.set_viewport_size(dict(width=w,height=780))
    for t in('tab','tx','todo'):
      x.evaluate("t=>{tab=t==='tab'?'tab':'tx';tf=t==='todo'?'todo':'all';render()}",t);x.evaluate("k=>document.documentElement.style.setProperty('--k',k)",k);x.wait_for_timeout(60)
      eq(f'폰 표 안 잘림 {w} {k} {t}',x.evaluate("()=>[...document.querySelectorAll('.pn')].filter(e=>e.scrollWidth>e.clientWidth+1).length+(document.documentElement.scrollWidth>innerWidth)"),0);x.screenshot(path=SH+f'9_폰{w}_{k}_{t}.png',full_page=True)
    if k==1: h=x.evaluate("$('#side').offsetHeight");eq(f'폰 위쪽 높이 {w} ({h})',h<=130,True)
  eq('오류 없음',er,[]);print('통과',R[0],'실패',R[1]);b.close()
