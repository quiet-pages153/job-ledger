"""37판: 십일조 탭이 늘 보이고 오갈 수 있는지, 숨기기, 빈 앱, 글로 묻히던 단추"""
from playwright.sync_api import sync_playwright
from util_test import *
T=lambda i,a,d,n,inn,out,c:dict(id=i,acc=a,date='2026-'+d,time='',desc=n,memo='',out=out,key='',apv='',cat=c,job='',nox=0,**{'in':inn})
A=[dict(id='b1',name='사업 통장',bank='국민은행',last4='1111',type='bank'),dict(id='b2',name='집 통장',bank='우리은행',last4='2222',type='bank')]
MV=lambda t,o:dict(t,mv=o,mc='')
D=lambda **s:dict(v=1,jobs=[],accs=A,txs=[T('1','b1','12-01','다온빌딩',3000000,0,'sale'),T('2','b1','12-02','가람아크릴',0,1000000,'pur'),T('3','b1','12-03','OO교회',0,50000,'tithe'),MV(T('4','b1','12-04','홍길동',0,70000,'skip'),'5'),MV(T('5','b2','12-04','홍길동',70000,0,'skip'),'4')],rules={},fmts={},mine=[],set=s)
ok=0
def eq(a,b,n):
    global ok
    assert a==b,(n,a,b);ok+=1
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);x=b.new_context(viewport=dict(width=1440,height=820),offline=True).new_page();x.set_default_timeout(4000);E=[];x.on('pageerror',lambda e:E.append(str(e)));x.goto(html())
    ST=lambda d:(x.evaluate("d=>{localStorage.setItem('job-ledger-data',JSON.stringify(d));localStorage.setItem('job-ledger-meta',JSON.stringify({mvd:1,rev:0,backRev:0,backAt:'2026-12-20'}))}",d),x.reload(),x.wait_for_timeout(150))
    tb=lambda:x.locator('.tl [data-a=tab]').all_inner_texts()
    ST(D(tithe=1));x.click('nav [data-v=home]');eq(tb(),['한 달','한 해','십일조'],'한 달에서')
    x.click('.tl [data-v=an]');eq(tb(),['한 달','한 해','십일조'],'한 해에서');x.click('.tl [data-v=ti]');eq(tb(),['한 달','한 해','십일조'],'십일조에서')
    eq([v.strip() for v in x.locator('.net b').all_inner_texts()],['200,000원','50,000','150,000'],'십일조, 낸, 남은 금액')
    x.click('.tl [data-v=home]');eq(x.locator('.hm button.tx').count(),0,'글씨 단추 없음');x.click('.hm [data-a=mvs]');x.wait_for_timeout(100);eq('홍길동' in x.inner_text('body'),True,'옮긴 돈 보기')
    ST(D(tithe=0));x.click('nav [data-v=home]');eq(tb(),['한 달','한 해'],'숨기면 탭도 없음')
    # 십일조 보기 상태에서 1366, 1024와 큰 글씨까지 탭이 한 줄에 다 보임
    for w in(1024,1366):
        for z in(1,1.3,1.5):
            x.set_viewport_size(dict(width=w,height=800));ST(D(tithe=1,size=z));x.click('nav [data-v=home]')
            eq(x.evaluate("()=>{const r=[...document.querySelectorAll('.tl [data-a=tab]')].map(e=>e.getBoundingClientRect());return r.every(q=>q.right<=innerWidth&&Math.abs(q.top-r[0].top)<2)&&document.documentElement.scrollWidth<=innerWidth}"),True,f'탭 한 줄 {w} {z}')
    ST(dict(D(tithe=1),txs=[],accs=[]));x.evaluate("()=>{tab='ti';render()}");eq(x.locator('.drop').count(),1,'빈 앱')
    eq(E,[],'오류');b.close()
print('37판 시험 통과',ok)
