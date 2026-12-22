"""작업장부 시험 묶음. python src/test_app.py"""
import json,re,os
from playwright.sync_api import sync_playwright
from util_test import *
F=html();SH=str(SHOTS)+'/';FX=str(FIX)+'/';TM=str(TMP)+'/'
R=[0,0]
def eq(n,a,b):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 결과',a,'| 기대',b)
def has(n,t,*w):
    m=[q for q in w if q not in t];R[bool(m)]+=1
    if m: print('실패',n,'| 없음',m,'| 결과',t[:300])
with sync_playwright() as p:
  b=fix(p.chromium.launch());c=b.new_context(viewport=dict(width=1360,height=900),device_scale_factor=1.5,locale='ko-KR',accept_downloads=True,offline=True);x=c.new_page();x.set_default_timeout(8000);er=[]
  x.on('pageerror',lambda e:er.append(str(e)));x.on('console',lambda m:m.type=='error' and er.append(m.text));x.on('request',lambda r:r.url.startswith('http') and er.append('외부 요청 '+r.url))
  x.goto(F);ev=x.evaluate;shot=lambda n:(x.wait_for_timeout(120),x.screenshot(path=SH+n+'.png',full_page='양식' not in n and '십일조' not in n))
  toast=lambda:x.inner_text('#toast span');S=lambda q=x:json.loads(q.evaluate("localStorage.getItem('job-ledger-data')"));go=lambda t:x.click(f'nav [data-v={t}]');dt=lambda:x.inner_text('dialog')
  shot('0_처음')
  def ok(): x.click('dialog [data-y]');x.wait_for_timeout(300)
  def new(cl,amt,**k):
    x.locator('main [data-a=new]').first.click();x.fill('[name=client]',cl);x.fill('[name=amount]',str(amt or ''))
    for w in k.get('work',[]): x.click(f'#wk button:text-is("{w}")')
    if 'stage' in k: x.click(f'#sg button:text-is("{k["stage"]}")')
    for f in('site','due','got','gd'):
      if f in k: x.fill(f'[name={f}]',k[f])
    x.click('dialog button.p:text-is("저장")')
  new('행복치킨',3300000,work=['전면 간판'],stage='시공 완료',site='2026-11-11',due='2026-12-10',got='1000000',gd='2026-10-28')
  new('바른약국',1870000,work=['돌출 간판','유리창 시트'],stage='시공 완료',site='2026-11-16')
  new('소담카페',2420000,work=['현수막'],site='2026-12-24',got='1200000',gd='2026-11-28');new('미정상회',None)
  eq('미수금',x.inner_text('#total'),'5,390,000원');eq('작업내용 여러 개',S()['jobs'][1]['work'],'돌출 간판, 유리창 시트')
  x.locator('main [data-a=new]').first.click();x.click('dialog button.p:text-is("저장")');eq('빈 거래처',x.inner_text('dialog .er'),'거래처명을 적어 주세요.');x.click('dialog [data-c]');x.wait_for_timeout(200);eq('창 닫힘',x.locator('dialog').count(),0)
  def imp(f):
    with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
    fc.value.set_files(f);x.wait_for_timeout(500)
  imp(FX+'통장A.xlsx');has('A 확인',x.inner_text('#ck'),'거래 9건','잔액 계산이 모두 맞습니다');eq('A 뒷자리',x.input_value('[name=l4]'),'1234');eq('A 은행',x.input_value('[name=bk]'),'국민은행');x.fill('[name=nm]','사업자');shot('4_양식확인');ok()
  eq('A 건수',toast(),'사업자: 새 거래 9건');eq('계좌번호 가림',any(k in json.dumps(S()) for k in('333444','001234')),False)
  imp(FX+'통장A.xlsx');has('있던 파일',dt(),'이미 모두 들어');ok();eq('다시 넣기',toast(),'사업자: 새 거래 0건, 이미 있던 9건은 뺐습니다')
  imp(FX+'통장B.xls');has('B 확인',x.inner_text('#ck'),'거래 4건','모두 맞습니다');eq('B 뒷자리',x.input_value('[name=l4]'),'5678');x.fill('[name=nm]','주거래');ok();eq('B 날짜',[t['date'] for t in S()['txs'] if t['desc']=='박OO'],['2026-12-18'])
  imp(FX+'카드C.xls');has('C 확인',x.inner_text('#ck'),'거래 5건','취소 1건 제외','1,754,000원');eq('C 뒷자리',x.input_value('[name=l4]'),'9012');x.fill('[name=nm]','자재 카드');ok()
  imp(FX+'암호.xlsx');has('암호 안내',dt(),'비밀번호');ok();imp(FX+'엉뚱.xlsx');has('엉뚱한 파일',dt(),'찾지 못했습니다');ok()
  shot('3_거래내역');x.click('[data-a=xok]');eq('이체 제외',sum(t['cat']=='skip' for t in S()['txs']),2)
  row=lambda s:x.locator(f'tr:has(:is(b,.who):text-is("{s}"))').first
  row('박OO').locator('[data-c=sale]').click();x.click('dialog [data-y]');x.wait_for_timeout(200);eq('연결 뒤 미수금',x.inner_text('#total'),'4,170,000원')
  for n in('최OO','한OO','이OO'): row(n).locator('[data-c=sale]').click()
  for n,k in(('OO자재','buy'),('OO출력','buy'),('건물임대료','cost'),('OO마트','priv'),('OO주유소','priv'),('국민건강보험','ins'),('국민연금','ins'),('OO교회 십일조','tithe'),('신한카드','skip')): row(n).locator(f'[data-c={k}]').first.click()
  x.click('main [data-a=undo]');x.click('[data-a=tf][data-v=todo]')
  row('신한카드').locator('[data-c=skip]').click()
  eq('다 나누면 전체로',[ev('tf'),x.locator('[data-a=tf][data-v=todo]').count()],['all',0])
  go('tab');eq('12월 합계',[re.sub(r'[^\d,-]','',x.inner_text('.bd '+k)) for k in('.bi>b','[data-m=buy]','[data-m=exp]','.bn>b')],['4,420,000','2,360,000','800,000','1,260,000']);go('ti');has('십일조 계산',x.inner_text('#rt'),'1,560,000','156,000','100,000');shot('7_십일조')
  shot('1_작업표');go('cal');shot('2_달력');go('an');shot('5_분석');go('set');shot('6_설정')
  go('tx');x.click('[data-a=paste]');x.fill('dialog textarea','거래일시\t적요\t보낸분/받는분\t출금액(원)\t입금액(원)\t잔액(원)\t거래점\n2026-12-22 09:00:00\t인터넷\tOO자재\t30,000\t0\t1,000\t강남\n2026-12-22 10:00:00\t타행\t행복치킨\t0\t2,300,000\t2,301,000\t강남');ok();x.wait_for_selector('#ac');x.select_option('#ac',index=1);ok()
  go('tx');eq('메뉴는 전체부터',ev('tf'),'all');x.click('[data-a=tf][data-v=todo]') if x.locator('[data-a=tf][data-v=todo]').count() else 0;eq('붙여넣기 자동 분류',toast(),'사업자: 새 거래 2건, 자동으로 나눈 것 1건');has('이름 추천',x.inner_text('main'),'행복치킨 작업:')
  eq('받은 날 달에 계산',[ev("month('2026-10').inn"),ev("month('2026-11').inn")],[1000000,3700000])
  go('tab');row('행복치킨').locator('[data-a=pay]').click();x.click('dialog button.p');x.wait_for_selector('dialog [data-y]');ok();x.wait_for_timeout(200)
  eq('중복 입금 막기',ev("month('2026-12').inn"),6720000);eq('수금 완료',x.inner_text('#total'),'1,870,000원');x.click('main [data-a=undo]');eq('되돌리기',x.inner_text('#total'),'4,170,000원')
  go('tx');x.click('[data-v=priv][data-a=tf]');x.locator('main tr:has-text("OO마트")').first.click();x.click('#rt [data-a=tx]');x.fill('[name=p]','36000');x.select_option('#c2','buy');ok();eq('나누기',sorted((t['out'],t['cat']) for t in S()['txs'] if t['desc']=='OO마트'),[(36000,'buy'),(50000,'priv'),(86000,'priv')])
  imp(FX+'카드C.xls')
  if x.locator('dialog').count(): ok()
  has('나눈 뒤 다시 넣기',toast(),'새 거래 0건')
  x.click('[data-a=addtx]');x.fill('[name=desc]','현금 헌금');x.fill('[name=amt]','56000');x.select_option('[name=cat]','tithe');x.click('dialog button.p');eq('현금 십일조',ev("month('2026-12').tpaid"),156000)
  ev("()=>{M.mode='down';saveMeta()}");go('set')
  with x.expect_download() as dl: x.click('#rt [data-a=backup]')
  dl.value.save_as(TM+'b.json');keep=S();eq('백업 이름',bool(re.match(r'job-ledger-backup-\d{4}-\d\d-\d\d-\d{6}\.json',dl.value.suggested_filename)),True);x.reload();eq('다시 열기',ev('S'),keep)
  c2=b.new_context(offline=True,accept_downloads=True);y=c2.new_page();y.goto(F);y.click('nav [data-v=set]')
  def rst(f):
    with y.expect_file_chooser() as fc: y.click('[data-a=restore]')
    fc.value.set_files(f);y.wait_for_selector('dialog [data-y]')
  rst(TM+'b.json');y.click('dialog [data-y]');y.wait_for_timeout(200);eq('새 PC에서 되살리기',S(y),keep);rst(FX+'csv.csv');has('엉뚱한 백업',y.inner_text('dialog'),'불러올 수 없는')
  go('an')
  with x.expect_download() as dl: x.click('[data-a=xlsx]')
  dl.value.save_as(TM+'o.xlsx');import openpyxl;w=openpyxl.load_workbook(TM+'o.xlsx');eq('엑셀 시트',w.sheetnames,['작업','거래내역','월별 정산']);eq('엑셀 거래 수',w['거래내역'].max_row-1,len(keep['txs']))
  go('tx');imp(FX+'csv.csv');has('csv',x.inner_text('#ck'),'입금 10,000원','출금 3,000원','모두 맞습니다');x.click('dialog [data-x]')
  ev("()=>{S.set.dark=1;render()}")
  for t in('tab','cal','tx','an','ti','set'): go(t);shot('어둡게_'+t)
  for w,k,H in((1360,1.3,800),(1366,1,640),(1536,1,730),(1905,1.3,912),(2560,1,1300),(1100,1,700),(1024,1.6,800),(360,1,800),(360,1.3,800),(360,1.6,800)):
    x.set_viewport_size(dict(width=w,height=H))
    for t in('tab','cal','tx','an','ti','set'):
      go(t);ev("k=>document.documentElement.style.setProperty('--k',k)",k);eq(f'넘침 {w} {k} {t}',ev('''()=>document.documentElement.scrollWidth<=innerWidth?[]:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1&&!e.closest('.pn')).slice(0,4).map(e=>e.className+'|'+e.textContent.slice(0,30))'''),[])
      shot(f'폭{w}_{k}_{t}');eq(f'칸 잘림 {w} {k} {t}',ev('''()=>innerWidth<1000?[]:[...document.querySelectorAll('#main .tf')].flatMap(T=>{const P=T.closest('.pn');return[...(P.scrollWidth>P.clientWidth+1&&!(document.querySelector('#main').clientWidth/parseFloat(getComputedStyle(document.documentElement).fontSize)<54)?['표 넘침']:[]),...[...T.querySelectorAll('td.r,th,.act')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.slice(0,20))]})'''),[]);eq(f'잘린 단추 {w} {k} {t}',ev('''()=>[...document.querySelectorAll('#rt button,#main .t button,#side button')].filter(b=>b.scrollWidth>b.clientWidth+1).map(b=>b.textContent)'''),[])
  x.set_viewport_size(dict(width=1360,height=900));ev("()=>commit(()=>{S.jobs.push({id:'zz',client:'<img src=x onerror=alert(1)>',work:'\"><b>',amount:1,memo:'<script>',stage:0,site:'',due:'',created:today(),pays:[]})})");go('tab');eq('글자 그대로',x.locator('main img').count(),0)
  ms=ev("()=>{for(let i=0;i<5000;i++)S.txs.push({id:'q'+i,acc:S.accs[0].id,date:'2026-0'+(1+i%9)+'-1'+i%9,time:'10:00',desc:'거래처'+i%400,memo:'인터넷',in:i%5?0:1e4+i,out:i%5?5e3+i:0,key:'2026-01-01|10:00|0|5000|123456||거래처'+i,apv:'',cat:'',job:'',nox:0});tab='tx';tf='todo';const t=performance.now();commit(()=>{});return Math.round(performance.now()-t)}");print('5,000건 화면',ms,'ms, 저장 글자 수',ev("localStorage.getItem('job-ledger-data').length"))
  y.locator('dialog [data-y]').click();y.set_viewport_size(dict(width=1905,height=912));y.on('pageerror',lambda e:er.append(str(e)));y.click('nav [data-v=ti]');y.click('[data-a=payT]');eq('낸 금액 미리 채움',y.input_value('dialog [name=cat]'),'tithe');y.fill('dialog [name=amt]','10000');y.click('dialog button.p');y.wait_for_timeout(200);eq('십일조 낸 금액 저장',S(y)['txs'][-1]['out'],10000)
  y.click('nav [data-v=set]');y.select_option('main tr:has-text("OO자재") select','cost');y.wait_for_timeout(100);eq('자동 분류 바꾸기',{q['cat'] for q in S(y)['txs'] if q['desc']=='OO자재'},{'cost'})
  y.fill('[data-set=biz]','가나광고');y.locator('[data-set=biz]').blur();y.wait_for_timeout(100);has('독촉 미리보기',y.inner_text('.pv'),'가나광고');y.click('nav [data-v=tx]');y.locator('main tr:has-text("행복치킨")').first.click();y.wait_for_timeout(100)
  y.click('#rt .rec [data-a=link]');y.wait_for_timeout(200);has('오른쪽에서 연결',y.inner_text('#rt'),'작업에서 받은 돈');y.click('#rt [data-a=unlk]');y.wait_for_timeout(100);eq('연결 풀기',any(q['desc']=='행복치킨' and q['job'] for q in S(y)['txs']),False)
  y.locator('main tr:has-text("최OO")').first.click();y.click('#rt [data-a=mk]');y.click('dialog button.p:text-is("저장")');y.wait_for_timeout(200);eq('입금으로 새 작업',[j['client'] for j in S(y)['jobs']][-1],'최OO')
  z=b.new_context(offline=True,viewport=dict(width=1897,height=912)).new_page();z.on('pageerror',lambda e:er.append(str(e)));z.goto(F)
  for f,n in((FX+'통장A.xlsx','가'),(FX+'카드C.xls','나')):
    with z.expect_file_chooser() as fc: z.locator('main [data-a=imp]').first.click()
    fc.value.set_files(f);z.wait_for_selector('[name=nm]');z.fill('[name=nm]',n);z.click('dialog [data-y]');z.wait_for_timeout(300)
  eq('한 화면에 보임',z.evaluate('document.documentElement.scrollHeight-innerHeight')<=0,True)
  z.click('h3 [data-a=bulk][data-c=sale]');z.click('dialog [data-y]');z.wait_for_timeout(200);z.click('tr:has-text("OO자재") [data-c=buy]');z.wait_for_timeout(200);z.click('h3 [data-a=bulk][data-c=priv]');z.click('dialog [data-y]');z.wait_for_timeout(200)
  T=S(z)['txs'];eq('모두 매출',sum(t['cat']=='sale' for t in T),3);eq('한꺼번에 개인',sorted({t['desc'] for t in T if t['cat']=='priv'}),['OO마트','OO주유소','OO출력','김사장 ****']);eq('추천은 남김',sum(t['cat']=='' for t in T),3)
  eq('오류 없음',er,[]);print('통과',R[0],'실패',R[1]);b.close()
