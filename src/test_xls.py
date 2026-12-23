"""은행마다 다른 엑셀 모양 시험(이름은 모두 지어낸 것). python src/test_xls.py"""
import json,openpyxl
from playwright.sync_api import sync_playwright
from util_test import *
import sys
PART=sys.argv[1] if len(sys.argv)>1 else '' # 1: 엑셀 읽기, 2: 목록에서 하는 일. 비우면 모두
R=[0,0]
def eq(n,a,b):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 결과',a,'| 기대',b)
# 날짜, 시각, 입금, 출금, 방법, 이름, 은행, 지점, 메모 (위가 최근)
T=[('2026-11-30','20:06:10',1000000,0,'폰카카오','김가온','카카오뱅크','900032',''),('2026-11-30','17:42:39',0,2900000,'스마트당행','박나래(가나광고기획)','NH농협은행','453091',''),('2026-11-30','16:22:26',0,200000,'S-신한은행','최다온','NH농협은행','453091','모임'),('2026-11-30','16:19:30',0,300000,'스마트당행','박나래','NH농협은행','453091',''),('2026-11-29','16:18:49',0,1100000,'S-하나은행','가나자재','NH농협은행','453091',''),('2026-11-29','14:10:43',3800000,0,'폰하나은행','이라온','하나','816896','')]
B=[];b=1070149
for t in T: B.append(b);b-=t[2]-t[3]
won=lambda v:f'{v:,}원'
W=[[t[0],t[1][:5],t[5],t[2],t[3],q] for t,q in zip(T,B)]
def book(f,rows,merge=()):
    w=openpyxl.Workbook();s=w.active;[s.append(list(q)) for q in rows];[s.merge_cells(m) for m in merge];w.save(TMP/f);return str(TMP/f)
mail=[['거래일시','구분','금액','거래후잔액','거래내용','거래기록사항','거래점','이체메모']];mg=[]
for i,(t,q) in enumerate(zip(T,B)):
    mail+=[[t[0],'입금' if t[2] else '출금',won(t[2]+t[3]),won(q),t[4],t[5],t[6],t[8]],[t[1],'','','','','',t[7],'']];mg+=[f'{c}{2*i+2}:{c}{2*i+3}' for c in 'BCDEFH']
F={}
F['이메일 두 줄']=book('mail.xlsx',mail,mg)
F['내려받은 한 줄']=book('down.xlsx',[['농협은행 입출금 거래내역'],['거래일시','출금금액','입금금액','거래후잔액','거래내용','거래기록사항','거래점','이체메모']]+[[t[0].replace('-','/')+' '+t[1],t[3],t[2],q,t[4],t[5],t[6],t[8]] for t,q in zip(T,B)])
F['시각 없는 한 줄']=book('nt.xlsx',[['거래일자','출금금액','입금금액','거래후잔액','거래내용','거래기록사항']]+[[t[0],t[3],t[2],q,t[4],t[5]] for t,q in zip(T,B)])
two=lambda h2:[['거래일자','적요','출금','입금','잔액']]+([h2] if h2 else [])+[r for t,q in zip(T,B) for r in([t[0],t[4],t[3],t[2],q],[t[1],t[5],'','',t[6]])]
F['제목 없는 아랫줄 이름']=book('h1.xlsx',two(None));F['제목도 두 줄']=book('h2.xlsx',two(['시간','내용','','','거래점']))
F['한 칸에 두 줄']=book('nl.xlsx',[['거래일자\n거래시간','적요\n기재내용','출금금액','입금금액','거래후잔액']]+[[t[0]+'\n'+t[1],t[4]+'\n'+t[5],t[3],t[2],q] for t,q in zip(T,B)])
F['묶은 제목']=book('gr.xlsx',[['거래일시','기재내용','거래금액','','잔액'],['','','출금','입금','']]+[[t[0]+' '+t[1],t[5],t[3],t[2],q] for t,q in zip(T,B)],['C1:D1'])
F['이름이 윗줄']=book('up.xlsx',[['거래일시','출금금액','입금금액','거래후잔액']]+[r for t,q in zip(T,B) for r in(['받는 이 '+t[5]],[t[0]+' '+t[1],t[3],t[2],q])])
F['끝에 합계와 안내']=book('sum.xlsx',mail+[['합계','','8,300,000원','','','','',''],['※ 이 표는 참고용입니다']],mg)
th='<table><tr><th>거래일시</th><th>출금</th><th>입금</th><th>거래금액<br>잔액</th><th>거래내용</th><th>보낸분/받는분</th></tr>'
(TMP/'w.xls').write_text('<meta charset=utf-8>'+'<table><tr>'+''.join(f'<th>{h}</th>' for h in('거래일시','구분','금액<br>거래후잔액','거래내용<br>보낸분'))+'</tr>'+''.join(f"<tr><td>{t[0]}<br>{t[1]}</td><td>{'입금' if t[2] else '출금'}</td><td>{won(t[2]+t[3])}<br>{won(q)}</td><td>{t[4]}<br>{t[5]}</td></tr>" for t,q in zip(T,B))+'</table>',encoding='utf-8');F['웹 표 한 칸에 두 줄']=str(TMP/'w.xls')
F['같은 날짜는 한 번만']=book('day.xlsx',[['거래일자','적요','출금','입금','잔액']]+[[t[0] if i==0 or T[i-1][0]!=t[0] else '',t[5],t[3],t[2],q] for i,(t,q) in enumerate(zip(T,B))])
OLD='이메일 두 줄'
with sync_playwright() as p:
  br=fix(p.chromium.launch());er=[]
  def page(w=1366):
    for c in br.contexts[:-1]: c.close() # 다 쓴 창을 쌓아 두면 메모리가 모자라 꺼진다
    x=br.new_context(viewport=dict(width=w,height=800),offline=True).new_page();x.set_default_timeout(6000);x.on('pageerror',lambda e:er.append(str(e)));x.goto(html());return x
  S=lambda x:json.loads(x.evaluate("localStorage.getItem('job-ledger-data')"))
  def imp(x,f):
    with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
    fc.value.set_files(f);x.wait_for_timeout(350)
  def ok(x): x.click('dialog [data-y]');x.wait_for_timeout(250)
  got=lambda x:sorted([t['date'],t['time'],t['desc'].replace('받는 이 ',''),t['in'],t['out'],t['bal'] if 'bal' in t else 0] for t in S(x)['txs'])
  def want(nt=False): return sorted([w[0],'' if nt else w[1],w[2],w[3],w[4],0] for w in W)
  K=['이메일 두 줄','내려받은 한 줄','시각 없는 한 줄','제목 없는 아랫줄 이름']
  if PART!='2':
    for n,f in F.items():
      x=page();imp(x,f)
      if x.locator('#ck').count()==0: eq(n+' 읽기',x.inner_text('body')[-200:],'확인 창');continue
      eq(n+' 잔액','잔액 계산이 모두 맞습니다' in x.inner_text('#ck') and x.get_attribute('#ck','class')=='gr',True);x.fill('[name=nm]','농협');ok(x);nt=n in('시각 없는 한 줄','같은 날짜는 한 번만');eq(n,got(x),want(nt))
      imp(x,f)
      if x.locator('#ac').count(): x.select_option('#ac',index=1);ok(x)
      eq(n+' 있다고 알림','이미 모두 들어' in x.inner_text('dialog'),True);x.click('dialog [data-y]');x.wait_for_timeout(200)
      eq(n+' 다시 넣기',got(x),want(nt))
    # 같은 은행의 두 모양을 번갈아 넣어도 돈이 두 번 들어가지 않음
    0;tot=(sum(w[3] for w in W),sum(w[4] for w in W),6)
    for a in K:
      for c in K:
        if a==c: continue
        x=page();imp(x,F[a]);x.fill('[name=nm]','농협');ok(x);imp(x,F[c]);x.select_option('#ac',index=1);ok(x);x.locator('dialog').count() and ok(x);t=S(x)['txs'];eq(f'{a} 다음 {c}',[(sum(q['in'] for q in t),sum(q['out'] for q in t),len(t)),sorted(q['desc'] for q in t)],[tot,sorted(w[2] for w in W)])
    # 새 통장으로 잘못 골라도 알아챔
    x=page();imp(x,F[K[0]]);x.fill('[name=nm]','농협');ok(x);imp(x,F[K[2]]);x.select_option('#ac','');x.fill('[name=nm]','다른 이름');x.click('dialog [data-y]');x.wait_for_timeout(250);eq('겹치면 묻기','이미 넣은 거래' in x.inner_text('body'),True)
    # 17판이 방법 이름으로 넣어 둔 자료: 이름만 고치고, 나눈 것은 그대로, 안 나눈 입금은 작업에 연결
    tx=[dict(id='o'+str(i),acc='a',date=t[0],time='',desc=t[4],memo=t[8],out=t[3],key='|'.join(map(str,(t[0],'',t[2],t[3],q,'',t[4]))),apv='',cat='' if t[2] else 'priv',job='',nox=0,**{'in':t[2]}) for i,(t,q) in enumerate(zip(T,B))]
    d=dict(v=1,jobs=[dict(id='j',client='가온상사',payer='김가온',work='간판',memo='',stage=2,site='2026-11-20',created='2026-11-10',amount=1000000,pays=[])],accs=[dict(id='a',name='농협',bank='농협',last4='',type='bank')],txs=tx,rules={},fmts={'거래일시|구분|금액|거래후잔액|거래내용|거래기록사항|거래점|이체메모':['date','typ','amt','bal','desc','','','memo']},mine=[],set={})
    x=page();x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",d);x.reload();imp(x,F[OLD]);x.select_option('#ac','a');ok(x);s=S(x);q=s['txs']
    eq('옛 자료 이름만 고침',[len(q),sorted(t['desc'] for t in q),{t['id'] for t in q}=={t['id'] for t in tx},sum(t['cat']=='priv' for t in q),x.inner_text('#toast span')],[6,sorted(w[2] for w in W),True,4,'농협: 새 거래 0건, 이름을 다시 읽은 것 6건, 자동으로 나눈 것 1건 (작업에 연결한 입금 1건)'])
    eq('고친 이름으로 작업 연결',[len(s['jobs'][0]['pays']),s['jobs'][0]['pays'][0]['amt'] if s['jobs'][0]['pays'] else 0],[1,1000000]);x.keyboard.press('Control+z');x.wait_for_timeout(200);eq('되돌리기',sorted(t['desc'] for t in S(x)['txs']),sorted(t[4] for t in T))
    # 내가 고친 이름은 지킴 / 잔액이 다르면 다른 거래
    d['txs'][0]['desc']='내가 고친 이름';d['txs'][1]['key']=d['txs'][1]['key'].replace('|70149|','|99|');x=page();x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",d);x.reload();imp(x,F[OLD]);x.select_option('#ac','a');ok(x);q=S(x)['txs'];eq('고친 이름 지킴',['내가 고친 이름' in [t['desc'] for t in q],len(q)],[True,7])
    # 이름 칸을 눌러서 고르기, 그 양식은 기억
    x=page();imp(x,F[OLD]);eq('이름 칸 보기',x.locator('#nc button').count()>=2,True);x.locator('#nc button',has_text='거래내용').click();eq('누르면 이름이 바뀜','폰카카오' in x.inner_text('#pv'),True);x.locator('#nc button',has_text='거래기록사항').click();eq('다시 이름','김가온' in x.inner_text('#pv'),True);x.screenshot(path=str(SHOTS/'xls_두줄.png'));ok(x)
    x.click('nav [data-v=set]');x.click('[data-a=fmt0]');x.wait_for_timeout(150);eq('칸 다시 고르기',[S(x)['fmts'],len(S(x)['txs'])],[{},6])
    # 지우고 새로 넣기: 이름을 잘못 고른 자료를 바로잡음. 취소하면 그대로
    x=page();imp(x,F[OLD]);x.fill('[name=nm]','농협');ok(x);x.evaluate("commit(()=>{S.txs.forEach(t=>{t.desc='잘못';t.cat='priv'});const t=S.txs.find(t=>t.in===3800000);t.in=3000000;S.txs.push({...t,id:'nn',key:'',in:800000,memo:'나눈 거래'})},'x')");b0=S(x)
    imp(x,F[OLD]);x.select_option('#ac',index=1);ok(x);eq('지우고 새로 묻기',x.locator('dialog .ft [data-n]').inner_text(),'지우고 새로 넣기');x.screenshot(path=str(SHOTS/'xls_있음.png'));x.click('dialog .ft [data-n]');x.wait_for_timeout(250);eq('고르는 동안 저장 안 함',S(x)['txs'],b0['txs']);x.click('dialog [data-x]');x.wait_for_timeout(200);eq('취소하면 그대로',[S(x)['txs'],x.evaluate('S.txs')],[b0['txs']]*2)
    imp(x,F[OLD]);x.select_option('#ac',index=1);ok(x);x.click('dialog .ft [data-n]');x.wait_for_timeout(250);x.select_option('#ac',index=1);ok(x);eq('지우고 새로 넣기',got(x),want());x.keyboard.press('Control+z');x.wait_for_timeout(200);eq('한 번에 되돌리기',S(x)['txs'],b0['txs'])
  if PART!='1':
    # 여러 건 지우기: 통장·달만, 작업 입금은 풀고 작업은 남김, 다시 넣기
    k=lambda i,a,d,**z:dict(dict(id=i,acc=a,date=d,time='',desc=i,memo='',out=0,key='',apv='',cat='sale',job='',nox=0,**{'in':1000}),**z);d=dict(v=1,jobs=[dict(id='j',client='가온',work='간판',memo='',stage=2,site='2026-11-20',created='2026-11-10',amount=5000,pays=[dict(id='p',date='2026-11-30',amt=1000,tx='t1')])],accs=[dict(id='a',name='농협',bank='',last4='',type='bank'),dict(id='b',name='국민',bank='',last4='',type='bank'),dict(id='c',name='현금',bank='',last4='',type='cash')],txs=[k('t1','a','2026-11-30',job='j'),k('t2','a','2026-12-01'),k('t3','b','2026-11-02'),k('t4','c','2026-11-03')],rules={'가게':'buy'},fmts={'x':['date']},mine=[],set={})
    def seed(): x=page();x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",d);x.reload();x.click('nav [data-v=tx]');x.click('[data-a=wipe]');return x
    ids=lambda x:[t['id'] for t in S(x)['txs']]
    x=seed();x.select_option('#wa','a');x.select_option('#wm','2026-11');w=x.inner_text('.wi');eq('지울 내용 안내',['거래 1건' in w,'미수금이 1,000원 늘어납니다' in w],[True,True]);x.screenshot(path=str(SHOTS/'지우기.png'));eq('누르기 전엔 그대로',len(ids(x)),4);x.click('dialog [data-y]');x.wait_for_timeout(200);s=S(x);eq('고른 것만 지움',[ids(x),len(s['jobs']),s['jobs'][0]['pays'],s['rules'],s['fmts'],len(s['accs'])],[['t2','t3','t4'],1,[],{'가게':'buy'},{},3]);x.keyboard.press('Control+z');x.wait_for_timeout(200);eq('지운 것 되돌리기',[ids(x),len(S(x)['jobs'][0]['pays'])],[['t1','t2','t3','t4'],1])
    x=seed();x.click('dialog [data-y]');x.wait_for_timeout(200);eq('모두 지워도 현금은 남음',ids(x),['t4'])
    x=page();imp(x,F[OLD]);x.fill('[name=nm]','농협');ok(x);x.click('[data-a=wipe]');x.click('dialog [data-y]');x.wait_for_timeout(200);eq('다 지움',ids(x),[]);imp(x,F[K[1]]);x.select_option('#ac',index=1);ok(x);eq('지우고 다른 모양 넣기',got(x),want())
    # 골라서 삭제·구분·옮기기
    def list_(): x=page();x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",dict(d,txs=[k(f'n{i}','a',f'2026-12-0{i}',job='j' if i==1 else '',**({'in':0,'out':500*i,'cat':''} if i>3 else {})) for i in range(1,7)]+[k('old','a','2026-11-05')],jobs=[dict(d['jobs'][0],pays=[dict(id='p',date='2026-12-01',amt=1000,tx='n1')])],rules={},fmts={}));x.reload();x.click('nav [data-v=tx]');return x
    bx=lambda x:x.locator('tbody .pk input');bar=lambda x:x.inner_text('.pkb') if x.locator('.pkb.on').count() else ''
    x=list_();bx(x).nth(0).click();eq('하나 고름',['1건 고름' in bar(x),x.locator('dialog').count()],[True,0]);bx(x).nth(2).click(modifiers=['Shift']);eq('이어 고르기','3건 고름' in bar(x) and x.locator('.pkm button').all_inner_texts()==['매입','개인','계산 안 함'],True);x.screenshot(path=str(SHOTS/'고르기.png'))
    x.click('.pkb [data-c=pur]');x.wait_for_timeout(200);s=S(x);eq('구분 한 번에',[sorted(t['id'] for t in s['txs'] if t['cat']=='pur'),s['rules'],bar(x)],[['n4','n5','n6'],{'out|n4':'pur','out|n5':'pur','out|n6':'pur'},''])
    x.locator('thead .pk input').click();eq('전체 선택은 보이는 달만','6건 고름' in bar(x),True);x.click('[data-a=pkDel]');eq('삭제 물음',['거래 6건을 삭제' in x.inner_text('dialog'),'미수금이 1,000원 늘어납니다' in x.inner_text('dialog'),len(ids(x))],[True,True,7]);x.click('dialog [data-x]');x.wait_for_timeout(100);eq('취소하면 그대로 고름','6건 고름' in bar(x),True);x.click('[data-a=pkDel]');x.click('dialog [data-y]');x.wait_for_timeout(200);eq('고른 것만 삭제',[ids(x),S(x)['jobs'][0]['pays'],bar(x)],[['old'],[],'']);x.keyboard.press('Control+z');x.wait_for_timeout(200);eq('삭제 되돌리기',[len(ids(x)),len(S(x)['jobs'][0]['pays'])],[7,1])
    x=list_();bx(x).nth(0).click();bx(x).nth(1).click();eq('옮길 곳',x.locator('[data-s=pkM] option').all_inner_texts(),['통장 옮기기','국민']);x.select_option('[data-s=pkM]','b');x.wait_for_timeout(200);eq('통장 옮기기',sorted(t['id'] for t in S(x)['txs'] if t['acc']=='b'),['n5','n6'])
    bx(x).nth(0).click();x.locator('.t h2 button, .t button',has_text='이전').first.click();x.wait_for_timeout(150);eq('달을 바꾸면 비움',bar(x),'')
    x=list_();bx(x).nth(5).click();x.click('.pkb [data-c=ref]');x.wait_for_timeout(150);eq('연결된 입금은 물음','연결이 풀려' in x.inner_text('dialog'),True);x.click('dialog [data-y]');x.wait_for_timeout(150);eq('연결 풀림',[S(x)['jobs'][0]['pays'],next(t['cat'] for t in S(x)['txs'] if t['id']=='n1')],[[],'pur'])
    # 입금과 출금을 섞어 골라도 각각 정함
    x=list_();y0=x.evaluate("document.querySelector('tbody tr').getBoundingClientRect().top");eq('고르기 전',x.locator('.pkm button').all_inner_texts(),['입금만 선택','출금만 선택']);x.screenshot(path=str(SHOTS/'고르기_전.png'));x.locator('thead .pk input').click();eq('골라도 목록이 안 밀림',x.evaluate("document.querySelector('tbody tr').getBoundingClientRect().top"),y0);eq('섞어 고르면 한쪽 고르기',[x.locator('.pkm button').count(),x.locator('.pkm [data-a=pkI]').count()],[2,2]);x.click('[data-a=pkI][data-v=o]');eq('출금만',['3건 고름' in bar(x),x.locator('.pkm button').all_inner_texts()],[True,['매입','개인','계산 안 함']]);x.screenshot(path=str(SHOTS/'고르기_섞음.png'));x.click('.pkb [data-c=pur]');x.wait_for_timeout(150);c=lambda i:next(t['cat'] for t in S(x)['txs'] if t['id']==i);eq('출금만 바뀜',[c('n1'),c('n4'),c('n6'),bar(x)],['sale','pur','pur','']);x.evaluate("S.txs.forEach(t=>{if(t.in&&!t.job)t.cat=''})");x.click('[data-a=pkI][data-v=i]');eq('입금 단추',x.locator('.pkm button').all_inner_texts(),['매출','환불','개인','계산 안 함']);x.click('.pkb [data-c=sale]');x.wait_for_timeout(150);eq('입금 한 번에 매출',[c('n2'),c('n3'),bar(x),x.evaluate("document.querySelector('tbody tr').getBoundingClientRect().top")==y0],['sale','sale','',True])
    # 정렬: 제목을 누를 때마다 내림·오름, 0원은 늘 아래, 고른 것은 그대로
    x=page();x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",dict(d,jobs=[],rules={},fmts={},txs=[k('a1','a','2026-12-03',desc='다',**{'in':300}),k('a2','b','2026-12-01',desc='가',**{'in':0,'out':19717798,'cat':'buy'}),k('a3','a','2026-12-02',desc='나',**{'in':70}),k('a4','a','2026-12-04',desc='라',**{'in':0,'out':500,'cat':'priv'})]));x.reload();x.click('nav [data-v=tx]');od=lambda:''.join(q[0] for q in x.locator('.rows tbody .who').all_inner_texts());V=[od()]
    bx(x).nth(1).click()
    for q in('date','desc','desc','in','in','out','out','acc','cat'): x.click(f'.so[data-v={q}]');V.append(od())
    eq('정렬',V,['라다나가','가나다라','가나다라','라다나가','다나라가','나다라가','가라다나','라가다나','가라다나','라가다나']);eq('정렬해도 고른 것 그대로','1건 고름' in bar(x),True);eq('합계는 그대로',x.locator('.rows tfoot td').all_inner_texts()[1:3],['370','19,718,298']);eq('합계 글씨가 더 큼',x.evaluate("()=>{const f=q=>parseFloat(getComputedStyle(document.querySelector(q)).fontSize);return f('.rows tfoot td.r')>f('.rows tbody td.r')*1.15}"),True);x.click('.so[data-v=out]');x.screenshot(path=str(SHOTS/'정렬.png'))
    # 같은 이름 합치기와 고른 것 합산. 손계산: 쿠팡 출금 12,000+30,500+7,500=50,000 / 환불 입금 4,000, 고른 셋 50,000
    x=page();x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",dict(d,jobs=[],rules={},fmts={},txs=[k('g1','a','2026-12-01',desc='쿠팡',**{'in':0,'out':12000,'cat':'priv'}),k('g2','a','2026-12-05',desc='쿠팡',**{'in':0,'out':30500,'cat':'priv'}),k('g3','b','2026-12-03',desc='쿠팡',**{'in':0,'out':7500,'cat':'cost'}),k('g4','a','2026-12-04',desc='쿠팡',**{'in':4000,'out':0,'cat':'priv'}),k('g5','a','2026-12-02',desc='마트',**{'in':0,'out':9000,'cat':''}),k('g6','a','2026-12-06',desc='손님',**{'in':100000,'out':0})]));x.reload();x.click('nav [data-v=tx]');rw=lambda:x.locator('.rows tbody tr').count();ft=lambda:x.locator('.rows tfoot td').all_inner_texts()[:3]
    F0=ft();eq('처음엔 한 건씩',[rw(),x.locator('.gp').count()],[6,0]);x.click('.so[data-v=desc]');gp=x.locator('.gp');T1=gp.inner_text();eq('같은 이름 합침',[rw(),gp.count(),[q in T1 for q in('4건','쿠팡','2곳','4,000','50,000','2가지')]],[3,1,[True]*6]);eq('합계는 그대로',ft(),F0)
    gp.locator('.who').click();eq('누르면 세부내용',[rw(),[q[:5] for q in x.locator('.rows tbody tr.o td:first-child').all_inner_texts()]],[7,['12.05','12.04','12.03','12.01']]);x.locator('tr.o .who').nth(2).click();eq('세부내용에서 한 건 보기','7,500원' in x.inner_text('#side') if x.locator('#side').count() and '7,500' in x.inner_text('#side') else '7,500원' in x.inner_text('body'),True);x.screenshot(path=str(SHOTS/'합치기.png'))
    for i in(0,2,3): x.locator('tr.o .pk input').nth(i).click()
    eq('고른 것 합산',['3건 고름' in bar(x),x.locator('.pks').inner_text()],[True,'출금 50,000원']);x.locator('.gp .pk input').click();eq('합친 줄로 모두 고름',['4건 고름' in bar(x),x.locator('.pks').inner_text().split('원')[0],'출금 50,000원' in x.inner_text('.pks')],[True,'입금 4,000',True]);x.locator('.gp .who').click();eq('접기',rw(),3);x.locator('.gp .pk input').click();eq('해제하면 금액 없음',x.locator('.pks').count(),0)
    x.click('.so[data-v=date]');eq('날짜를 누르면 원래대로',[rw(),x.locator('.gp').count()],[6,0])
    for w,z in((360,1),(360,1.6),(1024,1.3),(1366,1)):
      x.set_viewport_size(dict(width=w,height=800));x.evaluate("z=>{S.set.size=z;render()}",z)
      if w<500: x.select_option('.som','desc|1')
      elif not x.locator('.gp').count(): x.click('.so[data-v=desc]')
      if x.locator('tr.o').count()==0: x.locator('.gp .who').click()
      if not x.locator('.pks').count(): x.locator('.gp .pk input').click()
      eq(f'합치기 폭 {w} {z}',x.evaluate("()=>[document.documentElement.scrollWidth-innerWidth>1,(q=>{const a=q(4),b=q(5);return a.left<b.right&&b.left<a.right&&a.top<b.bottom-1&&b.top<a.bottom-1})(i=>document.querySelector('.gp td:nth-child('+i+') b').getBoundingClientRect()),(p=>p.right>innerWidth)(document.querySelector('.pks').getBoundingClientRect())]"),[False]*3);x.screenshot(path=str(SHOTS/f'합치기_{w}_{z}.png'))
    # 환불: 매입에서 빠지고 매출은 그대로. 손계산 매출 1000, 자재 500-100, 경비 300-50, 순수익 350
    x=page();z=lambda i,n,a,b,c:k(i,'a','2026-12-0'+i[1],desc=n,cat=c,**{'in':a,'out':b});x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",dict(d,jobs=[],rules={},fmts={},txs=[z('r1','손님',1000,0,'sale'),z('r2','자재상',0,500,'buy'),z('r3','주유소',0,300,'cost'),z('r4','자재상',100,0,''),z('r5','주유소',50,0,''),z('r6','엄마',70,0,'')]));x.reload();x.click('nav [data-v=tx]');x.click('[data-a=tf][data-v=todo]')
    [x.locator('tr',has_text=q).locator('.pk input').click() for q in('자재상','주유소')];x.click('.pkb [data-c=ref]');x.wait_for_timeout(150);m=lambda x:[x.locator(f'.bd [data-m={q}]').first.text_content() for q in('buy','exp')]+[x.locator('.bd '+q+'>b').text_content() for q in('.bi','.bn')];eq('환불 여러 건',[{t['id']:t['cat'] for t in S(x)['txs'] if t['id'] in('r4','r5')},m(x)],[{'r4':'buy','r5':'cost'},['400','250','1,000원','350원']])
    x.locator('tr',has_text='엄마').locator('.act [data-c=priv]').click();x.wait_for_timeout(150);eq('개인 입금은 회사 계산에 없음',m(x)[2:],['1,000원','350원']);x.click('nav [data-v=tx]');eq('환불 이름',sorted(x.locator('.rows .g').all_inner_texts()),sorted(['매출','매입','매입','환불','환불','개인']));x.screenshot(path=str(SHOTS/'환불.png'))
    x.click('nav [data-v=my]');x.click('[data-a=mT][data-v=use]');T0=x.inner_text('.myu');eq('내 돈에 들어온 돈',['개인으로 들어온 돈' in T0,'엄마' in T0,'합계 1건' in T0],[True]*3);x.screenshot(path=str(SHOTS/'내돈_들어옴.png'))
    # 카드에 들어온 환불
    x=list_();x.evaluate("S.accs[0].type='card'");bx(x).nth(4).click();x.click('.pkb [data-c=priv]');x.wait_for_timeout(150);eq('카드 환불',next(t['cat'] for t in S(x)['txs'] if t['id']=='n2'),'priv')
    x=list_();x.click('[data-a=tf][data-v=todo]');bx(x).nth(0).click();eq('미분류에서 고르기','1건 고름' in bar(x),True);x.click('[data-a=pkS]');x.click('[data-a=pkS]');eq('미분류 전체 선택','3건 고름' in bar(x),True);x.click('[data-a=pkS]');eq('선택 해제',bar(x),'')
    x=list_();x.evaluate("S.txs.forEach(t=>{if(!t.job)t.cat=''});tf='todo';render()");eq('칸마다 따로',[q.split('\n')[-1] and x.locator('.pkb').nth(i).locator('.pkm button').all_inner_texts() for i,q in enumerate(x.locator('.pkb').all_inner_texts())],[['매출','환불','개인','계산 안 함'],['매입','개인','계산 안 함']]);B=x.locator('.pkb');B.nth(0).locator('[data-a=pkS]').click();B.nth(1).locator('[data-a=pkS]').click();x.screenshot(path=str(SHOTS/'칸따로.png'));B.nth(1).locator('.del').click();eq('출금 칸 삭제는 출금만','거래 3건을 삭제' in x.inner_text('dialog'),True);x.click('dialog [data-y]');x.wait_for_timeout(200);eq('입금은 남음',[len(ids(x)),'3건 고름' in x.locator('.pkb').first.inner_text()],[4,True]);x.locator('.pkb').first.locator('[data-c=sale]').click();x.wait_for_timeout(200);eq('입금 칸에서 매출',sum(t['cat']=='sale' for t in S(x)['txs']),4)
    for w in(360,1024,1366,1440):
      for z in(1,1.3,1.6):
        x=page(w);x.evaluate("([d,z])=>{d.set.size=z;localStorage.setItem('job-ledger-data',JSON.stringify(d))}",[dict(d,set={}),z]);x.reload();x.evaluate("mon='2026-11';tab='tx';render()")
        for v in('all','todo'):
          x.evaluate("v=>{S.txs.forEach((t,i)=>t.cat=v==='todo'?'':'sale');tf=v;render()}",v);Y="document.querySelector('tbody tr').getBoundingClientRect().top+scrollY";y1=x.evaluate(Y);bx(x).nth(0).click();eq(f'안 밀림 {w} {z} {v}',abs(x.evaluate(Y)-y1)<1,True);r=x.evaluate("()=>{const b=document.querySelector('.pkb');return[document.documentElement.scrollWidth<=innerWidth,b.scrollWidth<=b.clientWidth+1&&b.getBoundingClientRect().right<=innerWidth&&b.getBoundingClientRect().top>0]}");eq(f'고르기 폭 {w} {z} {v}',r,[True,True])
          if v=='all' and w>=1366 and z==1: x.evaluate("S.txs.forEach(t=>{t.cat='';t.out=t.in||5;t.in=0});render()");eq(f'구분 단추 안 잘림 {w}',x.evaluate("()=>[...document.querySelectorAll('.rows .act button')].filter(b=>b.getBoundingClientRect().right>b.closest('td').getBoundingClientRect().right+1).length"),0);x.locator('.pkb.on').count() or bx(x).nth(0).click()
          if w==360 and z==1 and v=='all': x.screenshot(path=str(SHOTS/'고르기_360.png'))
          x.click('[data-a=pkS]')
    # 카드: 잔액이 없으면 이름이 다른 같은 금액은 다른 거래
    c1=book('c1.xlsx',[['이용일자','가맹점명','이용금액'],['2026-11-30','가게하나',5000]]);c2=book('c2.xlsx',[['이용일자','가맹점명','이용금액'],['2026-11-30','가게하나',5000],['2026-11-30','가게둘',5000]]);x=page();imp(x,c1);x.fill('[name=nm]','카드');ok(x);imp(x,c2)
    if x.locator('dialog').count(): x.select_option('#ac',index=1);ok(x)
    eq('카드 같은 금액',sorted(t['desc'] for t in S(x)['txs']),['가게둘','가게하나'])
    for w in(360,1024):
      for z in(1,1.6):
        x=page(w);x.evaluate("z=>{S.set.size=z;render()}",z);x.evaluate("n=>document.querySelectorAll('dialog').length",0)
        x.evaluate("async([T])=>{importRows([T],'농협.xlsx')}",[mail]);x.wait_for_timeout(250);eq(f'확인 창 폭 {w} {z}',x.evaluate("()=>{const d=document.querySelector('dialog');return[d.scrollWidth<=d.clientWidth+1,document.documentElement.scrollWidth<=innerWidth]}"),[True,True]);
        if z==1: x.screenshot(path=str(SHOTS/f'xls_{w}.png'))
  eq('화면 오류',er,[])
print('통과',R[0],'실패',R[1])
