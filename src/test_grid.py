"""여러 개 적기(엑셀처럼)와 되돌리기 단추. 기대 값은 모두 손으로 적은 것"""
import json,sys
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 결과',a,'| 기대',b)
F=html();SH=str(SHOTS/'g_')
PASTE="""([r,c,t])=>{const x=document.querySelector('.xg tbody').rows[r].cells[c+1].firstElementChild;x.focus();const d=new DataTransfer();d.setData('text/plain',t);x.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}"""
with sync_playwright() as p:
  b=fix(p.chromium.launch());er=[]
  def page(w=1440,h=900,d=None):
    x=b.new_context(viewport=dict(width=w,height=h),offline=True).new_page();x.set_default_timeout(5000);x.on('pageerror',lambda e:er.append(str(e)));x.goto(F)
    if d: x.evaluate("d=>localStorage.setItem('job-ledger-data',d)",json.dumps(d));x.reload()
    return x
  S=lambda x:json.loads(x.evaluate("localStorage.getItem('job-ledger-data')") or '{"jobs":[],"txs":[]}')
  cell=lambda x,r,c:x.locator('.xg tbody tr').nth(r).locator('[data-c]').nth(c);val=lambda x,r:[cell(x,r,c).input_value() for c in range(9)]
  opn=lambda x:x.locator('main [data-a=many]').first.click();save=lambda x:(x.click('dialog.gx [data-y]'),x.wait_for_timeout(100));K=lambda x,*k:[x.keyboard.press(q) for q in k]
  J=lambda x:[[j['client'],j['work'],j['amount'],j['stage'],j['site'],j['due'],j['memo'],[[q['date'],q['amt']] for q in j['pays']]] for j in S(x)['jobs']]
  # 1. 글쇠로만 적기
  x=page();opn(x);x.screenshot(path=SH+'1.png');x.keyboard.type('행복치킨');K(x,'Tab');x.keyboard.type('전면 간판');K(x,'Tab');x.keyboard.type('3300000');K(x,'Tab');x.keyboard.type('100만');K(x,'Tab');x.keyboard.type('12/5');K(x,'Tab','Tab');x.keyboard.type('12.10');K(x,'Tab')
  eq('칸이 저절로 고쳐짐',val(x,0),['행복치킨','전면 간판','3,300,000','1,000,000','2026-12-05','2','2026-12-10','',''])
  cell(x,1,0).click();x.keyboard.type('바른약국');K(x,'Enter');x.keyboard.type('소담카페');K(x,'ArrowUp','ArrowUp');eq('위로 두 칸',x.evaluate("document.activeElement.value"),'행복치킨');K(x,'ArrowRight','ArrowDown','Control+d');eq('Ctrl+D 위 칸과 똑같이',cell(x,1,1).input_value(),'전면 간판')
  K(x,'Control+z');eq('창 안의 Ctrl+Z',[cell(x,1,1).input_value(),cell(x,2,0).input_value()],['','소담카페']);K(x,'Control+y');eq('창 안의 Ctrl+Y',cell(x,1,1).input_value(),'전면 간판')
  cell(x,1,2).click();x.keyboard.type('1,870,000원');K(x,'Tab');eq('합계 줄',x.inner_text('.gs').split(),['3건','총금액','5,170,000','계약·선수금','1,000,000','미수금','4,170,000']);save(x)
  eq('저장',J(x),[['행복치킨','전면 간판',3300000,2,'2026-12-10','','',[['2026-12-05',1000000]]],['바른약국','전면 간판',1870000,0,'','','',[]],['소담카페','',None,0,'','','',[]]]);eq('미수금',x.inner_text('#total'),'4,170,000원');eq('12월 매출',x.evaluate("month('2026-12').inn"),1000000)
  # 되돌리기 한 번에 세 건
  eq('단추 옆 글',x.inner_text('.um'),'작업 3건을 등록했습니다');K(x,'Control+z');x.wait_for_timeout(50);eq('Ctrl+Z',[len(S(x)['jobs']),x.locator('[data-a=undo]').is_disabled()],[0,True]);K(x,'Control+y');x.wait_for_timeout(50);eq('Ctrl+Y',len(S(x)['jobs']),3)
  # 2. 여러 번 되돌리기, 새로 바꾸면 다시 하기는 사라짐, 설정은 그대로
  for i in range(12): x.evaluate("i=>commit(()=>S.jobs[0].memo='m'+i,'바꿈'+i)",i)
  x.evaluate("setS('size',1.1)")
  n=0
  while not x.locator('[data-a=undo]').is_disabled(): x.click('[data-a=undo]');n+=1
  eq('10번까지',[n,S(x)['jobs'][0]['memo'],S(x)['set']['size']],[10,'m1',1.1]);x.click('[data-a=redo]');eq('다시 하기',[S(x)['jobs'][0]['memo'],x.inner_text('.um')],['m2','다시 함: 바꿈2']);x.evaluate("commit(()=>S.jobs[0].memo='새','새로')");eq('새로 바꾸면 다시 하기 없음',x.locator('[data-a=redo]').count(),0);x.evaluate("setS('size',1)")
  x.click('nav [data-v=tab]');x.focus('#q');x.keyboard.type('행복');K(x,'Control+z');eq('찾기 칸에서는 자료를 안 되돌림',S(x)['jobs'][0]['memo'],'새');x.fill('#q','')
  x.keyboard.press('Escape');x.locator('h1').click();x.evaluate("document.dispatchEvent(new KeyboardEvent('keydown',{key:'ㅋ',code:'KeyZ',ctrlKey:true,bubbles:true}))");x.wait_for_timeout(50);eq('한글 상태 Ctrl+Z',S(x)['jobs'][0]['memo'],'m2')
  # 3. 엑셀 표 붙여넣기: 제목 줄, 다른 순서, 안 쓰는 칸, 합계 줄, 칸 안 줄바꿈
  x=page();opn(x);t='번호\t시공일\t업체명\t연락처\t금액\t입금액\t입금일\t품목\t비고\t진행상황\n1\t12월 1일\t가나상회\t\t1,500,000\t500,000\t11/28\t돌출\t"두 줄\n메모"\t시공 완료\n\n2\t2027-01-05\t다라치과\t\t200만원\t-\t\tLED\t\t제작중\n3\t\t마바슈퍼\t\t\t\t\t현수막\t\t보류\n\t\t합계\t\t3,500,000\t\t\t\t\t\r\n'
  x.evaluate(PASTE,[0,0,t]);eq('제목 줄로 맞춤',[val(x,i) for i in range(4)],[['가나상회','돌출','1,500,000','500,000','2026-11-28','2','2026-12-01','','두 줄 메모'],['다라치과','LED','2,000,000','','','1','2027-01-05','',''],['마바슈퍼','현수막','','','','','','',''],['']*9])
  g=x.inner_text('.gi');eq('붙인 뒤 안내',[q in g for q in('3줄','연락처','1줄은 [접수]')],[True]*3);x.screenshot(path=SH+'2.png');save(x);eq('붙인 것 저장',J(x),[['가나상회','돌출',1500000,2,'2026-12-01','','두 줄 메모',[['2026-11-28',500000]]],['다라치과','LED',2000000,1,'2027-01-05','','',[]],['마바슈퍼','현수막',None,0,'','','',[]]])
  # 제목 줄 없이 가운데 칸부터, 이미 있는 작업
  opn(x);x.evaluate(PASTE,[2,1,'간판\t100\n시트\t200']);eq('누른 칸부터',[val(x,2)[:3],val(x,3)[:3]],[['','간판','100'],['','시트','200']]);save(x);eq('빠진 칸 안내',['3번째 줄' in x.inner_text('dialog .er'),len(S(x)['jobs'])],[True,3])
  cell(x,2,0).fill('가');K(x,'Enter');cell(x,2,0).click();x.click('[data-g=fill]');eq('아래 빈 칸 채우기',cell(x,3,0).input_value(),'가');x.locator('.xg [data-del]').nth(2).click();eq('줄 지우기',val(x,2)[:3],['가','시트','200'])
  x.evaluate(PASTE,[3,0,'가나상회\t돌출\t1500000\t\t\t\t2026-12-01']);eq('시공일이 지나면 시공 완료',cell(x,3,5).input_value(),'2');save(x);eq('똑같은 작업 물음','똑같은 줄이 1개' in x.locator('dialog').last.inner_text(),True);x.locator('dialog').last.locator('[data-x]').click();x.wait_for_timeout(60);eq('취소하면 창 그대로',[len(S(x)['jobs']),val(x,2)[0]],[3,'가'])
  K(x,'Escape');x.wait_for_timeout(60);eq('닫기 전에 물음','2줄이 사라집니다' in x.locator('dialog').last.inner_text(),True);x.locator('dialog').last.locator('[data-y]').click();x.wait_for_timeout(60);eq('닫힘',[x.locator('dialog').count(),len(S(x)['jobs'])],[0,3])
  # 잘못 적은 것은 저장하지 않는다
  for c,v,m in((2,'백만','숫자로'),(3,'1.5억','숫자로'),(4,'13/40','12/5나'),(6,'내일','12/5나'),(4,'2026-12-25','뒤입니다'),(3,'1000','받은 날을')):
    x=page();opn(x);cell(x,0,0).fill('가');cell(x,0,c).fill(v);cell(x,0,3).fill('5000') if '12-25' in v else 0;save(x);eq('막기 '+v,[m in x.inner_text('dialog .er'),S(x)['jobs']],[True,[]])
  # 4. 통장에 이미 매출로 들어온 돈과 같은 받은 금액
  def bank(): return dict(v=1,jobs=[],accs=[dict(id='b',name='통장',bank='',last4='',type='bank')],rules={},fmts={},mine=[],set={},txs=[dict(id='t'+str(i),acc='b',date=d,time='',desc=n,memo='',out=0,key='',apv='',cat=c,job='',nox=0,**{'in':v}) for i,(d,n,v,c) in enumerate([('2026-12-05','행복치킨',1000000,'sale'),('2026-12-05','다른곳',1000000,''),('2026-12-10','약국',300000,'')])])
  T='행복치킨\t간판\t3000000\t1000000\t2026-12-05\n바른약국\t간판\t500000\t300000\t2026-12-09\n없는곳\t간판\t700000\t700000\t2026-12-01'
  for btn,inn,links in(('data-y',2000000,2),('data-n',3000000,0)):
    x=page(d=bank());x.click('nav [data-v=tab]');opn(x);x.evaluate(PASTE,[0,0,T]);save(x);eq('같은 돈 물음','통장에 들어온 돈과 같아' in x.locator('dialog').last.inner_text(),True);x.locator('dialog').last.locator(f'[{btn}]').click();x.wait_for_timeout(120);eq('매출 '+btn,[x.evaluate("month('2026-12').inn"),x.inner_text('#total'),sum(bool(q['job']) for q in S(x)['txs'])],[inn,'2,200,000원',links])
  x=page(d=bank());x.click('nav [data-v=tab]');x.locator('main [data-a=new]').first.click();x.fill('[name=client]','행복치킨');x.fill('[name=amount]','3000000');x.fill('[name=got]','1000000');x.fill('[name=gd]','2026-12-05');x.click('dialog form button.p');x.wait_for_timeout(80);x.locator('dialog').last.locator('[data-y]').click();x.wait_for_timeout(100);eq('한 개씩 적을 때도 두 번 안 더함',[x.evaluate("month('2026-12').inn"),x.inner_text('#total')],[1000000,'2,000,000원'])
  # 추천 한 번에 넣기: 확실한 이름만, 체크를 뺀 것은 그대로, 한 번에 되돌리기
  tx=lambda i,acc,day,n,o,q=0,cat='':dict(id=f'g{i}',acc=acc,date='2026-12-'+day,time='',desc=n,memo='',out=o,key='',apv='',cat=cat,job='',nox=0,**{'in':q})
  g=dict(v=1,rules={},fmts={},mine=[],set={},accs=[dict(id='b',name='국민',bank='국민은행',last4='1111',type='bank'),dict(id='e',name='토스',bank='토스뱅크',last4='2222',type='bank'),dict(id='c',name='카드',bank='롯데카드',last4='3333',type='card')],jobs=[dict(id='j1',client='소담카페',work='',amount=420000,stage=2,site='2026-12-01',pays=[])],
    txs=[tx(1,'b','02','하나아크릴',100000),tx(2,'b','03','한국전력공사',50000),tx(3,'c','04','GS25 성수',7000),tx(4,'c','05','GS25 성수',3000),tx(5,'b','06','롯데카드',200000),tx(6,'b','06','현대카드',90000),tx(7,'c','07','쿠팡',30000),tx(8,'b','08','(주)소담카페',0,420000),tx(9,'b','09','김대표',500000),tx(10,'e','09','김대표',0,500000),tx(11,'b','10','모르는손님',0,420000),tx(12,'b','11','은혜교회',70000),tx(13,'b','12','국민건강보험',60000),tx(14,'b','13','약국 간판',10000)])
  x=page(d=g);x.click('nav [data-v=tx]');only(x,'todo');x.click('[data-a=dup]');eq('두 번 센 돈 먼저',sorted(x.locator('dialog label b').all_inner_texts()),['12월 6일 롯데카드','12월 9일 김대표']);x.click('dialog [data-y]');x.wait_for_timeout(100);eq('추천 단추',x.inner_text('.gsn b'),'7건');x.click('[data-a=guess]');x.locator('.gl label:has-text("한국전력공사") input').click();eq('체크를 빼면 줄어듦',x.inner_text('dialog [data-y]'),'6건 넣기');x.screenshot(path=SH+'3.png');x.click('dialog [data-y]');x.wait_for_timeout(100)
  eq('추천 결과',{t['id']:t['cat'] for t in S(x)['txs']},dict(g1='buy',g2='',g3='priv',g4='priv',g5='skip',g6='',g7='',g8='sale',g9='skip',g10='skip',g11='',g12='tithe',g13='ins',g14=''))
  eq('추천 뒤 금액',[x.inner_text('#total'),x.evaluate("(a=>[a.inn,a.buy,a.exp,a.tpaid])(month('2026-12'))"),x.inner_text('.um')],['0원',[420000,100000,60000,70000],'추천 6건을 넣었습니다']);x.locator('h1').click();K(x,'Control+z');x.wait_for_timeout(60);eq('추천도 한 번에 되돌림',[sum(not t['cat'] for t in S(x)['txs']),S(x)['rules'],x.inner_text('#total')],[11,{'out|롯데카드':'skip'},'420,000원'])
  for w in(360,1100):
    for z in(1,1.3,1.6):
      x=page(d=g);x.set_viewport_size(dict(width=w,height=780));x.evaluate("z=>{S.set.size=z;render()}",z);x.click('nav [data-v=tx]');only(x,'todo');x.click('[data-a=dup]');x.click('dialog [data-y]');x.wait_for_timeout(80);x.click('[data-a=guess]')
      eq(f'추천 창 {w} {z}',x.evaluate("[...document.querySelectorAll('.gl label')].filter(l=>{const r=l.getBoundingClientRect(),n=l.querySelector('.gn').getBoundingClientRect(),v=l.querySelector('.gv').getBoundingClientRect(),g=l.querySelector('.g').getBoundingClientRect();return g.right>r.right+1||(n.right>v.left+1&&n.bottom>v.top+1)||n.width<70}).length"),0)
      x.click('dialog [data-y]');x.wait_for_timeout(60);r=x.evaluate("(b=>[b.left>=0&&b.right<=innerWidth&&b.top>=0&&b.bottom<=innerHeight,document.documentElement.scrollWidth<=innerWidth])(document.querySelector('main [data-a=undo]').getBoundingClientRect())");eq(f'되돌리기 단추가 화면 안 {w} {z}',r,[True,True])
  # 카드·통장 엑셀: 이름 미리 채움, 다음 달에도 같은 카드, 파일 여러 개를 한 번에 되돌림
  import openpyxl
  def wb(f,R): w=openpyxl.Workbook();s=w.active;[s.append(q) for q in R];w.save(TMP/f);return str(TMP/f)
  card=lambda f,m,no='본인 3333':wb(f,[['카드번호','승인일자','가맹점명','승인금액(원)','승인번호'],[no,f'2026-{m}-03','가게',f'{m}000',m+'1'],[no,f'2026-{m}-04','나게','5,000',m+'2']]);bk=lambda f,m:wb(f,[['계좌번호','123456-04-556677'],['거래일시','보낸분/받는분','출금액(원)','입금액(원)','잔액(원)'],[f'2026.{m}.05 10:00:00','가','0','1,000','1,000'],[f'2026.{m}.06 10:00:00','나','500','0','500']])
  def imp(*F):
    x.click('nav [data-v=tx]')
    with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
    fc.value.set_files(list(F));x.wait_for_timeout(400);n=0
    while x.locator('dialog [data-y]').count() and n<5: x.locator('dialog [data-y]').last.click();n+=1;x.wait_for_timeout(300)
    return n
  x=page();eq('이름을 안 적어도 넣어짐',[imp(card('롯데카드_11.xlsx','11'),bk('국민_11.xlsx','11')),[[a['name'],a['bank'],a['last4']] for a in S(x)['accs']]],[2,[['롯데카드','롯데카드','3333'],['국민은행','국민은행','6677']]]);x.click('[data-a=undo]');x.wait_for_timeout(60);eq('두 파일을 한 번에 되돌림',[len(S(x)['txs']),x.locator('[data-a=undo]').is_disabled()],[0,True]);x.click('[data-a=redo]')
  eq('다음 달은 묻지 않고 같은 카드에',[imp(card('롯데카드_12.xlsx','12'),bk('국민_12.xlsx','12')),len(S(x)['accs']),len(S(x)['txs'])],[0,2,8]);eq('다른 카드는 따로',[imp(card('롯데카드_b.xlsx','10','본인 4444')),[a['name'] for a in S(x)['accs']]],[1,['롯데카드','국민은행','롯데카드 4444']])
  # 6. 입금자명: 계약금·선수금·잔금이 저절로 연결된다
  def seed(jobs,txs=[],rules={}): return dict(g,jobs=[dict(dict(id=f'p{i}',work='',memo='',stage=2,site='2026-12-01',created='2026-12-01',pays=[]),**j) for i,j in enumerate(jobs)],txs=txs,rules=rules)
  def dep(f,R):
    b=5000000;q=[['계좌번호','123456-04-551111'],['거래일시','보낸분/받는분','출금액(원)','입금액(원)','잔액(원)']]
    for d,n,v in R: b+=v;q.append([f'2026.12.{d} 10:00:00',n,'0',f'{v:,}',f'{b:,}'])
    return wb(f,q)
  st=lambda x:[[t['desc'],t['in'],t['cat'],t['job']] for t in S(x)['txs']]
  x=page();opn(x);x.evaluate(PASTE,[0,0,'상호\t품목\t금액\t선수금\t입금일\t시공일\t입금자\n바른약국\t간판\t3,000,000\t1,000,000\t12/1\t12/3\t김약사, 최영수']);eq('선수금·입금자 제목',val(x,0),['바른약국','간판','3,000,000','1,000,000','2026-12-01','2','2026-12-03','김약사, 최영수','']);save(x);eq('입금자명 저장',S(x)['jobs'][0]['payer'],'김약사, 최영수')
  imp(dep('국민_a.xlsx',[('05','최영수',1500000),('10','(주)김약사',500000),('12','김약사',100000),('13','모르는',70000)]));j=S(x)['jobs'][0]['id'];eq('선수금과 잔금 저절로',[st(x),x.inner_text('#total')],[[['최영수',1500000,'sale',j],['(주)김약사',500000,'sale',j],['김약사',100000,'',''],['모르는',70000,'','']],'0원'])
  eq('12월 매출',x.evaluate("month('2026-12').inn"),3000000);x.click('nav [data-v=tab]');eq('계약금 선수금 잔금 이름',[k in x.inner_text('#rt') for k in('계약금','선수금','잔금','입금자명')],[True]*4);x.click('[data-a=undo]');x.wait_for_timeout(60);eq('넣기를 되돌리면 연결도',[len(S(x)['txs']),x.inner_text('#total')],[0,'2,000,000원'])
  # 저절로 연결하면 안 되는 때
  for nm,jobs,dp,rl in(('받을 돈보다 많음',[dict(client='가',payer='최영수',amount=100000)],[('05','최영수',100001)],{}),('같은 이름 작업 둘',[dict(client='가',payer='최영수',amount=300000),dict(client='나',payer='최영수',amount=400000)],[('05','최영수',100000)],{}),('비슷한 이름',[dict(client='가',payer='최영',amount=300000)],[('05','최영수',100000)],{}),('적어 둔 입금과 같은 금액',[dict(client='가',payer='최영수',amount=300000,pays=[dict(id='q',date='2026-12-04',amt=100000,tx='')])],[('05','최영수',100000)],{}),('금액 미정',[dict(client='가',payer='최영수',amount=None)],[('05','최영수',100000)],{}),('훨씬 전 입금',[dict(client='가',payer='최영수',amount=300000,site='2027-06-01',created='2027-05-01')],[('05','최영수',100000)],{}),('거래처명만 같음',[dict(client='최영수',amount=300000)],[('05','최영수',100000)],{})):
    x=page(d=seed(jobs,rules=rl));imp(dep('국민_b.xlsx',dp));eq('안 연결: '+nm,[t[2:] for t in st(x)],[['','']])
  x=page(d=seed([dict(client='가',payer='최영수',amount=300000)],rules={'in|최영수':'skip'}));imp(dep('국민_b.xlsx',[('05','최영수',100000)]));eq('매출 아님으로 정한 이름은 그대로',st(x)[0][2:],['skip',''])
  x=page(d=seed([dict(client='가',payer='최영수',amount=300000),dict(client='나',payer='최영수',amount=400000)]));imp(dep('국민_c.xlsx',[('05','최영수',400000)]));eq('같은 이름이면 금액이 딱 맞는 것',st(x)[0][2:],['sale','p1'])
  # 통장을 먼저 넣고 작업을 나중에 적어도, 한 번 맞다고 하면 다음부터
  x=page(d=seed([]));imp(dep('국민_d.xlsx',[('05','최영수',100000)]));x.click('nav [data-v=tab]');x.locator('main [data-a=new]').first.click();x.fill('[name=client]','가게');x.fill('[name=amount]','300000');x.fill('[name=payer]','최영수');x.click('dialog form button.p');x.wait_for_timeout(100);eq('작업을 나중에',[st(x)[0][2],x.inner_text('#total'),x.inner_text('.um')],['sale','200,000원','가게 작업을 등록했습니다. 통장 입금 1건을 연결했습니다'])
  x=page(d=seed([dict(client='가게',amount=300000)],[tx(1,'b','05','(주)가게',0,100000)]));x.click('nav [data-v=tx]');only(x,'todo');put(x,'(주)가게','sale');x.click('dialog [data-y]');x.wait_for_timeout(100);imp(dep('국민_e.xlsx',[('15','(주)가게',200000)]));eq('맞다고 하면 다음부터',[S(x)['jobs'][0]['payer'],st(x)[1][2:],x.inner_text('#total')],['(주)가게',['sale','p0'],'0원'])
  # 7. 인쇄: 표로 전부, 합계가 화면과 같음, 끝나면 사라짐
  x=page(d=dict(g,jobs=[dict(id=f'r{i}',client=f'거래처{i}',work='간판',memo='',stage=2,site='2026-12-01',amount=1000+i,pays=[]) for i in range(230)]));pr=lambda:x.evaluate("()=>{dispatchEvent(new Event('beforeprint'));const s=document.querySelector('#ps'),o=s?[s.querySelectorAll('tbody tr').length,[...s.querySelectorAll('tfoot td')].map(e=>e.textContent),s.querySelectorAll('button').length]:null;dispatchEvent(new Event('afterprint'));return[o,!!document.querySelector('#ps'),document.body.className]}")
  eq('업무일지 인쇄',pr(),[[230,['합계 230건',f'{sum(1000+i for i in range(230)):,}','0',f'{sum(1000+i for i in range(230)):,}',''],0],False,'']);x.click('nav [data-v=tx]');only(x,'all');eq('거래내역 인쇄',pr()[0][:2],[14,['합계 14건','1,340,000','1,120,000','']]);x.click('nav [data-v=ti]');eq('십일조 인쇄',pr()[0][2],0);x.click('nav [data-v=an]');eq('분석은 도표 그대로',pr(),[None,False,''])
  # 8. 위쪽 정산: 네 화면에 한 번씩, 큰 금액도 안 잘림
  big=dict(g,jobs=[dict(id='h',client='큰곳',work='간판',memo='',stage=2,site='2026-12-01',amount=92000000,pays=[])],txs=[tx(1,'b','05','큰곳',0,88000000,'sale'),tx(2,'b','06','자재',90000000,0,'buy')])
  for w in(360,1100,1440):
    x=page(w,800,d=big)
    for t in('tab','cal','tx','an'):
      x.evaluate("t=>{tab=t;tf='all';mon='2026-12';render()}",t);eq(f'정산 {w} {t}',x.evaluate("()=>[document.querySelectorAll('.bd').length,...['.bi>b','.bo>b','.bn>b'].map(k=>document.querySelector('.bd '+k).textContent),[...document.querySelectorAll('.bd b,#total,main td.r')].filter(e=>e.scrollWidth>e.clientWidth+1).length,document.documentElement.scrollWidth<=innerWidth]"),[1,*([('88,000,000','90,000,000')] if t=='tx' else [('88,000,000원','90,000,000원')])[0],'-2,000,000원',0,True])
  # 5. 300줄, 화면 폭
  x=page();opn(x);x.evaluate(PASTE,[0,0,'\n'.join(f'가게{i}\t일\t{i*1000}' for i in range(1,311))]);eq('300줄까지',['10줄은' in x.inner_text('.gi'),x.locator('.gs b').first.inner_text()],[True,'300건']);save(x);eq('300건 저장',[len(S(x)['jobs']),x.evaluate('sum(S.jobs,j=>j.amount)')],[300,45150000])
  for w,h in((360,740),(1100,700),(1440,850)):
    for k in(1,1.3,1.6):
      x=page(w,h)
      for tab in('tab','cal','tx','an','ti','my','set'):
        x.evaluate("([t,k])=>{tab=t;S.set.size=k;UN=[{b:'',msg:'행복치킨 전면 간판 작업을 등록했습니다'}];RE=UN;render()}",[tab,k]);o=x.evaluate("[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('.ub')].map(e=>Math.round(e.getBoundingClientRect().right-document.querySelector('main').getBoundingClientRect().right))]");eq(f'안 넘침 {w} {k} {tab}',[o[0]<=0,all(q<=0 for q in o[1])],[True,True])
      x.evaluate("tab='tab';render()");opn(x);eq(f'창 안 넘침 {w} {k}',x.evaluate("(d=>d.scrollWidth-d.clientWidth)(document.querySelector('dialog.gx'))"),0)
      if k==1: x.screenshot(path=SH+f'w{w}.png')
  if er: R[1]+=1;print('화면 오류',er[:3])
  print('통과',R[0],'실패',R[1]);b.close()
