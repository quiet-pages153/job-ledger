"""설치용 시험. python src/test_pwa.py (맨 위 파일을 /job-ledger/ 주소에 올린 것처럼 시험)"""
import http.server,threading,shutil,pathlib,json,functools
from playwright.sync_api import sync_playwright
from util_test import *
H=SRC;W=TMP/'www';A=W/'job-ledger';A.mkdir(parents=True,exist_ok=True)
put=lambda:[shutil.copy(f,A/f.name) for f in ROOT.iterdir() if f.suffix in('.html','.js','.json','.png','.webmanifest')]
put();V=json.loads((A/'version.json').read_text(encoding='utf-8'))['version'];N=str(int(V)+1);R=[0,0];DOWN=[0]
def eq(n,a,b):
    R[a!=b]+=1;print('통과' if a==b else '실패',n,'' if a==b else (a,b))
class S(http.server.SimpleHTTPRequestHandler):
    def end_headers(s): s.send_header('Cache-Control','max-age=600');super().end_headers()
    def do_GET(s): s.send_error(503) if DOWN[0] else super().do_GET()
    def log_message(*a): pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(S,directory=str(W)));threading.Thread(target=sv.serve_forever,daemon=True).start()
U='http://localhost:8765/job-ledger/'
def newver():
    for f in('index.html','sw-job-ledger.js','version.json'):
        t=(A/f).read_text(encoding='utf-8');t=t.replace(f"APP_V='{V}'",f"APP_V='{N}'").replace(f"-v{V}'",f"-v{N}'").replace(f'"version": "{V}"',f'"version": "{N}"');(A/f).write_text(t,encoding='utf-8')
D="localStorage.getItem('job-ledger-data')"
with sync_playwright() as p:
  b=fix(p.chromium.launch(),old=True);er=[]
  def ctx(**k):
    c=b.new_context(viewport=dict(width=1905,height=912),**k);return c
  def opn(c,u=U):
    x=c.new_page();x.on('pageerror',lambda e:er.append(str(e)));x.goto(u);x.wait_for_timeout(500);return x
  def seed(x):
    x.locator('main [data-a=new]').first.click();x.fill('[name=client]','행복치킨');x.fill('[name=amount]','3300000');x.click('dialog button.p:text-is("저장")');x.wait_for_timeout(100)
  c=ctx();x=opn(c);x.wait_for_timeout(1200);eq('처음엔 안내 창 없음',x.locator('dialog').count(),0);x.screenshot(path=H/'shots/설치전.png')
  x.evaluate("()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>window.P=1;e.userChoice=Promise.resolve({outcome:'accepted'});dispatchEvent(e)}");eq('설치하기 버튼',x.locator('[data-a=install]').count(),1);x.screenshot(path=H/'shots/설치버튼.png');x.click('[data-a=install]');eq('설치 창 부름',x.evaluate('window.P'),1)
  x.evaluate('waited=true;render()');eq('띠 하나',[x.locator('.ibd').count(),x.locator('main .nt').count()],[1,0])
  for w,k in((1366,1),(1024,1.3)):
    x.set_viewport_size(dict(width=w,height=780));x.evaluate("k=>document.documentElement.style.setProperty('--k',k)",k);x.wait_for_timeout(80);eq(f'띠 안 넘침 {w} {k}',x.evaluate("()=>{const B=document.querySelector('.ibd'),r=B.getBoundingClientRect();return[document.documentElement.scrollWidth>innerWidth,[...B.children].every(e=>{const q=e.getBoundingClientRect();return q.left>=r.left&&q.right<=r.right&&q.top>=r.top&&q.bottom<=r.bottom&&e.scrollWidth<=e.clientWidth+1})]}"),[False,True]);x.screenshot(path=H/f'shots/설치띠_{w}_{k}.png')
  x.evaluate("document.documentElement.style.removeProperty('--k')");x.set_viewport_size(dict(width=1905,height=912))
  x.click('nav [data-v=set]');eq('띠가 있으면 설정에는 없음',x.locator('[data-a=install]').count(),1);x.click('[data-a=insX]');x.click('[data-a=st][data-v=save]');eq('닫으면 띠 없고 설정에 단추',[x.locator('.ibd').count(),x.locator('main [data-a=install]').count()],[0,1]);x.screenshot(path=H/'shots/설치설정.png');x.reload();x.wait_for_timeout(400);x.evaluate('waited=true;render()');eq('닫은 것 기억',x.locator('.ibd').count(),0);x.click('nav [data-v=set]');x.evaluate("()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>window.P=2;e.userChoice=Promise.resolve({outcome:'accepted'});dispatchEvent(e)}");x.click('[data-a=st][data-v=save]');x.click('main [data-a=install]');eq('설정에서 설치 창 부름',x.evaluate('window.P'),2);x.evaluate("localStorage.removeItem('job-ledger-noband')");x.click('nav [data-v=tab]')
  x.evaluate("localStorage.setItem('다른앱','지킴')");x.evaluate("caches.open('sk-notebook-v1')");seed(x);d=x.evaluate(D)
  c.set_offline(True);y=opn(c);eq('인터넷 없이 열림',y.inner_text('#total'),'3,300,000원');y.evaluate("newV='99';render()");y.click('[data-a=update]');y.wait_for_timeout(300);eq('인터넷 없이 바꾸기 막음','지금은 바꿀 수 없습니다' in y.inner_text('dialog'),True);y.close();y=opn(c);eq('그 뒤에도 열림',y.inner_text('#total'),'3,300,000원');y.close();c.set_offline(False)
  # 다른 앱 파일을 잘못 올림
  (A/'index.html').write_text('<!DOCTYPE html><html><head><meta name="app-id" content="sk-notebook"><title>다른 앱</title></head>',encoding='utf-8');sw=A/'sw-job-ledger.js';sw.write_text(sw.read_text(encoding='utf-8').replace(f"-v{V}'","-v98'"),encoding='utf-8');(A/'version.json').write_text('{"app":"sk-notebook","version":"99"}',encoding='utf-8')
  y=opn(c);y.wait_for_timeout(1200);y.close();y=opn(c);eq('다른 앱 화면으로 안 바뀜',y.title(),'심플장부');eq('다른 앱 새 판 무시',y.locator('[data-a=update]').count(),0);y.close()
  DOWN[0]=1;y=opn(c);eq('깃허브가 멈춰도 열림',y.title(),'심플장부');y.close();DOWN[0]=0
  # 바꾸기 버튼
  put();newver();x.evaluate('checkNew()');x.wait_for_timeout(400);eq('새 판 알림',x.locator('[data-a=update]').count(),1);eq('크게 보임',x.evaluate("(b=>[b.offsetHeight>=56,parseFloat(getComputedStyle(b.querySelector('b')).fontSize)>=18,b.getBoundingClientRect().bottom<innerHeight/3])(document.querySelector('.upd'))"),[True]*3);x.screenshot(path=H/'shots/새판알림.png');x.click('[data-a=update]');x.wait_for_timeout(2500);eq('새 판으로',x.evaluate('APP_V'),N);eq('안내 창',x.locator('dialog').count(),1);x.click('dialog [data-y]');eq('자료 그대로',x.evaluate(D),d);eq('바꾸기 전 복사본',x.evaluate("localStorage.getItem('job-ledger-data-before-update')"),d)
  y=opn(c);eq('안내는 한 번만',y.locator('dialog').count(),0);eq('다른 앱 자료 지킴',[y.evaluate("localStorage.getItem('다른앱')"),y.evaluate("caches.has('sk-notebook-v1')")],['지킴',True]);c.close()
  # 저절로 바뀌는 길
  put();c=ctx();x=opn(c);x.wait_for_timeout(1000);seed(x);d=x.evaluate(D);newver();y=opn(c)
  for _ in range(60):  # 새 판을 다 받을 때까지(바쁜 컴퓨터에서는 1.5초로 모자랐다)
    if y.evaluate("n=>caches.keys().then(k=>k.some(q=>q.endsWith('-v'+n)))",N): break
    y.wait_for_timeout(250)
  y.wait_for_timeout(1500);y.close();y=opn(c);eq('저절로 새 판',y.evaluate('APP_V'),N);eq('저절로도 안내',y.locator('dialog').count(),1);y.click('dialog [data-y]');eq('저절로도 자료 그대로',y.evaluate(D),d);y.wait_for_timeout(300);eq('본 판 기억',y.evaluate("localStorage.getItem('job-ledger-seen')"),N);y.close();y=opn(c);eq('저절로도 한 번만',y.locator('dialog').count(),0);c.close();put()
  # 백업 파일 이어받기
  c=ctx();f=c.new_page();f.goto(html());seed(f);bk=json.dumps(dict(app='job-ledger',version='5',date='2026-12-22',data=json.loads(f.evaluate(D))));(TMP/'bk.json').write_text(bk,encoding='utf-8');x=opn(c)
  with x.expect_file_chooser() as fc: x.click('main [data-a=restore]')
  fc.value.set_files(str(TMP/'bk.json'));x.click('dialog [data-y]');x.wait_for_timeout(200);eq('파일로 쓰던 자료 옮김',x.inner_text('#total'),'3,300,000원')
  x.click('nav [data-v=set]');a=x.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)");x.click('[data-a=st][data-v=dsp]');x.click('[data-a=size][data-v="0.9"]');eq('화면 크기 90%',round(x.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")/a,2),.9);x.reload();x.wait_for_timeout(200);eq('크기 기억',x.evaluate('S.set.size'),.9);x.click('nav [data-v=set]');x.screenshot(path=H/'shots/크기.png');c.close()
  K='Mozilla/5.0 (Linux; Android 14; SM-S921N; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/140.0 Mobile Safari/537.36';E='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36 Edg/140.0'
  c=ctx(user_agent=K+' KAKAOTALK 11');x=c.new_page();go=[];s=c.new_cdp_session(x);s.send('Page.enable');s.on('Page.frameRequestedNavigation',lambda e:go.append(e['url']));s.on('Page.frameScheduledNavigation',lambda e:go.append(e['url']));x.goto(U,wait_until='commit');x.wait_for_timeout(1500);eq('카톡이면 크롬으로 넘김',any(u.startswith('intent://localhost:8765/job-ledger/') and 'com.android.chrome' in u for u in go),True);eq('크롬으로 열기 버튼',x.locator('[data-a=chrome]').count(),1);c.close()
  BIP="()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>window.P=1;e.userChoice=Promise.resolve({outcome:'accepted'});dispatchEvent(e)}"
  c=ctx(user_agent=E);x=opn(c);eq('엣지에 크롬 안내 없음',x.locator('[data-a=copyUrl]').count(),0);x.evaluate(BIP);eq('엣지 설치하기',x.locator('[data-a=install]').count(),1);x.screenshot(path=H/'shots/엣지설치.png');x.click('[data-a=install]');eq('엣지 설치 창 부름',x.evaluate('window.P'),1);x.wait_for_timeout(100);x.evaluate('waited=true;insE=null;render()');x.click('[data-a=install]');eq('신호가 없으면 엣지 메뉴 안내','엣지 오른쪽 위' in x.inner_text('dialog'),True);c.close()
  for n,ua,q in(('웨일',E.replace('Edg/140.0','Whale/4.0'),'copyUrl'),('폰 엣지',K.replace('; wv','').replace('Version/4.0 ','')+' EdgA/140.0','chrome'),('폰 크롬',K.replace('; wv','').replace('Version/4.0 ',''),'install')):
    c=ctx(user_agent=ua);x=opn(c);x.evaluate('waited=true;render()');eq(n,[x.locator(f'[data-a={k}]').count() for k in('copyUrl','chrome','install')],[int(k==q) for k in('copyUrl','chrome','install')]);c.close()
  eq('화면 오류',er,[]);print('통과',R[0],'실패',R[1]);b.close()
