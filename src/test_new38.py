"""38판: 이번 달 윗부분(서류철 탭, 왼쪽 계산서와 볼 것, 오른쪽 흐름). 지어낸 자료"""
from util_test import *
from playwright.sync_api import sync_playwright
n=[0,0]
def eq(a,b,w):
    n[a!=b]+=1
    if a!=b:print('실패',w,a,b)
t=lambda i,d,o,m,c='',g=0,acc='a':dict(id=i,date='2026-12-'+d,time='10:00',desc=o,memo='',**{'in':max(m,0),'out':max(-m,0)},acc=acc,cat=c,**({'g':1} if g else {}))
ACC=[dict(id='a',name='사업자',bank='국민은행',type='bank',last4='1111'),dict(id='c',name='롯데카드',bank='롯데카드',type='card',last4='2222')]
BASE=[t('s','02','손님',50000000,'sale'),t('p','03','자재상',-1234567,'pur'),t('h','04','마트',-30000,'priv')]
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True)
    def page(tx,w=1366,h=800,z=1):
        x=b.new_context(viewport=dict(width=w,height=h),offline=True).new_page();x.er=[];x.on('pageerror',lambda e:x.er.append(str(e)));x.goto(html())
        x.evaluate("([a,t,z])=>{S=clean({...S,accs:a,txs:t,set:{...S.set,tithe:1,size:z}});mon='2026-12';tab='home';render()}",[ACC,tx,z]);x.wait_for_timeout(80);return x
    T=lambda x,q:' '.join(x.inner_text(q).split())
    x=page(BASE+[t('u','05','모름상사',700000),t('v','06','어디지',-88000)])
    eq(T(x,'.bill'),'수입 50,000,000 − 지출 1,234,567 예상 순수익 48,765,433원 수입의 98%','계산서')
    eq(T(x,'.qd'),'모르는 2건은 아직 안 넣음 입금 700,000 출금 88,000 거래 보기','볼 것')
    x.click('.qd [data-a=todo]');x.wait_for_timeout(80);eq(x.evaluate('tab'),'tx','거래 보기를 누르면 거래내역')
    x=page(BASE+[t('g','05','커피집',-9000,'cost',1)]);eq(['짐작 1건 포함' in T(x,'.bill'),'짐작한 1건이 맞는지' in T(x,'.qd')],[True,True],'짐작만 있을 때')
    x=page(BASE);eq([T(x,'.bill').endswith('모두 정리했습니다'),x.locator('.lf2').count()],[True,0],'볼 것이 없을 때')
    x=page(BASE[1:]);eq([T(x,'.eqs').startswith('순수익 -1,234,567원 적자'),'%' in T(x,'.bill')],[True,False],'적자');print(T(x,'.eqs'))
    # 탭은 세 화면에서 같은 자리, 되돌린 글도 탭 줄에
    x=page(BASE);P=lambda:x.evaluate("[...document.querySelectorAll('.fld [data-a=tab]')].map(e=>Math.round(e.getBoundingClientRect().x)+','+Math.round(e.getBoundingClientRect().y))")
    a=P();x.click('.fld [data-v=an]');c=P();x.click('.fld [data-v=ti]');d=P();eq([c,d],[a,a],'탭 자리');eq(x.locator('[data-a=undo]').count(),1,'되돌리기는 하나');x.click('.fld [data-v=home]')
    x.evaluate("()=>{mon='2026-11';render()}");eq([x.locator('.fld [data-a=tab]').count(),x.locator('.drop').count()],[3,1],'자료 없는 달에도 탭')
    # 창 폭과 글씨 크기마다: 겹침, 잘림, 옆으로 밀림
    for w,h,z in((1920,1000,1),(1366,700,1),(1280,720,1.15),(1100,760,1),(1024,768,1.3),(820,700,1)):
        x=page([t('s','02','손님',987654321,'sale')]+BASE[1:]+[t('u','05','모름상사',70000000),t('v','06','어디지',-8800000)],w,h,z)
        eq(x.evaluate("""()=>{const q=s=>document.querySelector(s).getBoundingClientRect(),o=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;
          return[o(q('.lft'),q('.hsc')),o(q('.bill'),q('.lf2')),o(q('.fld'),q('.hw')),document.documentElement.scrollWidth>innerWidth,[...document.querySelectorAll('.lft *,.fw b,.fld button')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline').length]}"""),[False,False,False,False,0],f'겹침 잘림 {w} {z}')
        x.locator('.hsc .h2c').scroll_into_view_if_needed();r=x.locator('.hsc .h2c').bounding_box();eq(r['y']<h,True,f'아래 그림까지 내려가 보임 {w}')
        x.click('.fld [data-v=ti]');eq(x.evaluate("[...document.querySelectorAll('.rows .ct td')].filter(e=>e.scrollWidth>e.clientWidth+1).length"),0,f'십일조 금액 안 잘림 {w} {z}');eq(x.er,[],'오류')
    b.close()
print('통과',n[0],'실패',n[1]);sys.exit(n[1]>0)
