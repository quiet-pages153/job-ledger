"""사용성 점검. 금액이 아니라 '쓰기 편한가'를 본다. 이름과 금액은 모두 지어낸 것.
python src/test_use.py        전부 (PC 화면만. 휴대폰은 다시 말할 때까지 보지 않는다)
1 써 보기: 엑셀 넣기, 나누기, 고치기, 되돌리기를 사람처럼 단추로만 한다
2 눌러 보기: 화면마다 단추를 하나씩 눌러 반응이 없는 것, 닫히지 않는 창, 되돌릴 수 없는 변경을 찾는다
3 보기: 잘린 글, 작은 글씨, 흐린 글씨, 겹친 단추, 옆으로 넘치는 화면을 찾는다
4 말: 쓰지 않기로 한 말이 화면에 나오는지 본다"""
import json,sys
from playwright.sync_api import sync_playwright
from util_test import *
import openpyxl
PART=sys.argv[1] if len(sys.argv)>1 else 'abc' # a: 써 보기와 다 나눈 뒤 눌러 보기, b: 안 나눈 때 눌러 보기, c: 보기와 말
R=[0,0];SEEN=set();SMALL={}
def ok(n,good,why=''):
    if '작은 글씨' in n and not good: # 너무 많아 화면·크기별 개수로 묶는다
        a,_,c=str(why).rpartition(' > ');z,_,t=c.partition(' ');SMALL.setdefault((n.split(':')[0]+(' '+a if a else ''),z),set()).add(t);return
    k=(n,str(why))
    if not good and k in SEEN: return
    R[0 if good else 1]+=1
    if not good: SEEN.add(k);print('실패',n,'|',why)
def bank(f,no,rows,bal=9000000):
    w=openpyxl.Workbook();v=w.active;v.append(['계좌번호',no]);v.append(['거래일시','적요','기재내용','출금금액','입금금액','거래후잔액'])
    for d,n,o,i in rows: bal+=i-o;v.append([d,'이체',n,o,i,bal])
    w.save(TMP/f);return str(TMP/f)
def card(f,l4,rows):
    w=openpyxl.Workbook();v=w.active;v.append(['롯데카드',f'카드번호 5310-****-****-{l4}']);v.append(['이용일자','승인번호','가맹점명','이용금액'])
    for r in rows: v.append(list(r))
    w.save(TMP/f);return str(TMP/f)
def files(): return [
    bank('사업통장.xlsx','국민은행 123-45-671111',[('2026-12-01 09:10:00','행복치킨',0,3300000),('2026-12-02 11:00:00','가나자재',880000,0),('2026-12-03 12:00:00','홍길동',500000,0),('2026-12-10 09:00:00','롯데카드',160000,0),('2026-12-11 10:00:00','한빛상가관리사무소 십이월분 관리비',231000,0),('2026-11-05 09:00:00','새봄약국',0,1100000),('2026-11-06 09:00:00','가나자재',440000,0)][::1]),
    bank('생활통장.xlsx','우리은행 110-22-332222',[('2026-12-03 12:01:00','홍길동',0,500000),('2026-12-05 18:00:00','OO마트',74000,0),('2026-12-07 18:00:00','김아무개',0,50000)]),
    card('카드.xlsx','3333',[('2026-12-04','10000001','OO주유소',60000),('2026-12-06','10000002','OO문구',12000),('2026-12-08','10000003','네이버페이',45000)])]
LOOK='''()=>{const o=[],vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&(!e.checkVisibility||e.checkVisibility({visibilityProperty:true}))};
 const root=[...document.querySelectorAll('dialog[open]')].pop()||document.body,nm=e=>(e.innerText||e.getAttribute('aria-label')||'').trim().replace(/\\s+/g,' ').slice(0,28);
 const rgb=s=>{const m=/rgba?\\(([^)]+)\\)/.exec(s);if(!m)return[0,0,0,0];const a=m[1].split(/[ ,/]+/).map(Number);return[a[0],a[1],a[2],a[3]??1]},lum=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
 const bg=e=>{for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);if(s.backgroundImage!=='none')return null;const c=rgb(s.backgroundColor);if(c[3]>.95)return c}return[255,255,255,1]};
 if(document.documentElement.scrollWidth>innerWidth+1)o.push(['옆으로 넘침',document.documentElement.scrollWidth-innerWidth+'px']);
 for(const e of root.querySelectorAll('*')){if(!vis(e)||e.closest('svg,option,[hidden]'))continue;const own=[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim());const s=getComputedStyle(e);
  if(e.matches('button,a,select,input')&&!nm(e)&&!e.title&&!e.labels?.length&&!e.placeholder&&!e.closest('label'))o.push(['이름 없는 단추',e.outerHTML.slice(0,80)]);
  if(!own)continue;const f=parseFloat(s.fontSize);if(f<13.9)o.push(['14보다 작은 글씨',f.toFixed(1)+' '+nm(e)]);
  if(e.scrollWidth>e.clientWidth+1&&s.overflowX!=='visible'&&!e.title&&!e.closest('[title]')&&e.clientWidth)o.push(['잘렸는데 다 볼 방법이 없음',nm(e)]);
  if(!e.closest(':disabled,[aria-disabled=true]')){const b=bg(e);if(b){const a=lum(rgb(s.color)),c=lum(b),r=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);if(r<4.5)o.push(['흐린 글씨',r.toFixed(1)+' '+nm(e)])}}}
 const B=[...root.querySelectorAll('button')].filter(vis);for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){if(B[i].contains(B[j])||B[j].contains(B[i]))continue;const a=B[i].getBoundingClientRect(),c=B[j].getBoundingClientRect(),w=Math.min(a.right,c.right)-Math.max(a.left,c.left),h=Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top);if(w>3&&h>3){const at=document.elementFromPoint((Math.max(a.left,c.left)+Math.min(a.right,c.right))/2,(Math.max(a.top,c.top)+Math.min(a.bottom,c.bottom))/2);if(at&&(B[i].contains(at)||B[j].contains(at))&&!B[i].closest('.sticky')&&!(B[i].closest('.pkm')^B[j].closest('.pkm')))o.push(['겹친 단추',nm(B[i])+' / '+nm(B[j])])}}
 for(const e of B){const a=e.getBoundingClientRect();for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const s=getComputedStyle(p),c=p.getBoundingClientRect();if(s.overflowX!=='visible'&&a.right>c.right+.4&&a.left<c.right){if(p.scrollWidth<=p.clientWidth+1||s.overflowX==='hidden'||s.overflowX==='clip'||p.matches('td,th')||a.right-c.right<20)o.push(['잘린 단추',nm(e)+' '+(a.right-c.right).toFixed(0)+'px']);break}}}
 return o}'''
# 쓰지 않기로 한 말. 새로 정하면 여기에 더한다
BREAK="addEventListener('DOMContentLoaded',()=>{const r=render;render=()=>{const v=r();document.querySelector('main').insertAdjacentHTML('afterbegin','<button>먹통</button><p style=\"color:#bbb;background:#fff\">흐린글</p><div style=\"width:40px;overflow:hidden;white-space:nowrap\">아주아주아주긴글입니다</div><b>미수금</b>');return v};render()})" if '고장' in sys.argv else ''
WORDS=['업무일지','미수금','거래 확정','세그먼트','undefined','NaN','[object','null']
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    def page(d=None,w=1366,h=768):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=h),offline=True).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(4000)
        x.add_init_script("window.print=()=>{window.__p=1};window.showDirectoryPicker=async()=>{window.__p=2;throw new DOMException('x','AbortError')}");x.goto(html())
        if BREAK: x.add_init_script(BREAK)
        if d: put_(x,d)
        return x
    def put_(x,d): x.evaluate("d=>{for(const k in d)localStorage.setItem(k,d[k])}",d);x.reload()
    store=lambda x:x.evaluate("Object.fromEntries(Object.entries(localStorage).filter(e=>e[0].startsWith('job-ledger')))")
    # ---------- 1 써 보기
    x=page();n=[0]
    def tap(q): n[0]+=1;x.locator(q).first.click();x.wait_for_timeout(80)
    ok('첫 화면에 엑셀 넣는 단추가 보임',x.locator('main [data-a=imp]').first.is_visible())
    def imp(F):
        with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
        fc.value.set_files(F);x.wait_for_timeout(400);k=0
        while x.locator('dialog [data-y]').count() and k<20:
            for a in x.evaluate(LOOK): ok('엑셀 넣기 창: '+a[0],False,a[1])
            x.locator('dialog [data-y]').last.click();x.wait_for_timeout(200);k+=1
        return k
    x.click('nav [data-v=tx]');k=imp(files());ok('엑셀 3개 넣는 동안 묻는 창이 3개 이하',k<=3,f'{k}개');ok('세 파일이 다 들어감',x.evaluate('S.accs.length')==3,x.evaluate('S.accs.length'))
    BASE=store(x)
    ok('넣고 나면 나눌 거래가 바로 보임',x.locator('#main .rows tbody tr[data-v]').count()>0)
    # 단추만으로 끝까지 나눈다
    names={'행복치킨':'sale','새봄약국':'sale','김아무개':'priv','가나자재':'pur','한빛상가':'pur','OO마트':'priv','OO주유소':'pur','OO문구':'pur','네이버페이':'pur'}
    x.evaluate("A.mon&&0");left=lambda:x.evaluate("S.txs.filter(t=>!t.cat||t.g).map(t=>[t.id,t.desc,t.in>0?'i':'o',t.date.slice(0,7)])")
    k=0
    while k<30:
        L=[t for t in left() if any(t[1].startswith(m) for m in names)]
        if not L: break
        t=L[0];x.evaluate("([m,s,i])=>{mon=m;TS=s;ta=S.txs.find(t=>t.id===i).acc;render()}",[t[3],t[2],t[0]]);q=x.locator(f'#main .rows tbody tr[data-v="{t[0]}"]')
        if not q.count(): ok('안 나눈 거래가 목록에 나옴',False,t[1]);break
        c=next(v for m,v in names.items() if t[1].startswith(m));u=q.locator('[data-s=rc]')
        if not u.count() or not u.is_visible(): ok('줄에 구분 고르는 칸이 보임',False,t[1]);break
        u.select_option(c);x.wait_for_timeout(80);k+=1
    ok('줄에서 바로 거래를 다 나눔',not [t for t in left() if any(t[1].startswith(m) for m in names)],[t[1] for t in left()])
    a0=x.evaluate("JSON.stringify(month('2026-12'))");x.evaluate("mon='2026-12';render()")
    x.click('nav [data-v=home]');x.wait_for_timeout(80);ok('이번 달 화면에 12월 순수익이 나옴',x.evaluate("month('2026-12').net.toLocaleString()") in x.inner_text('main'))
    FULL=store(x)
    # 되돌리기가 한 번에 한 가지씩 돌아온다
    x.click('nav [data-v=tx]');c0=x.evaluate("S.txs.map(t=>t.cat).join()");u=x.locator('[data-a=undo]').first;ok('되돌리기 단추가 거래내역에 보임',u.is_visible());u.click();x.wait_for_timeout(80);ok('되돌리면 바뀜',x.evaluate("S.txs.map(t=>t.cat).join()")!=c0);r=x.locator('[data-a=redo]').first;ok('다시 하기가 나옴',r.count()==1);r.click();x.wait_for_timeout(80);ok('다시 하면 처음과 같음',x.evaluate("S.txs.map(t=>t.cat).join()")==c0)
    # 새로고침해도 그대로
    x.reload();ok('껐다 켜도 그대로',x.evaluate("JSON.stringify(month('2026-12'))")==a0)
    # ---------- 2 눌러 보기
    SCR=[('home',''),('biz',''),('prv',''),('crd',''),('tx',"TS='i'"),('tx',"ta=S.accs.at(-1)?.id||'';TS='o'"),('tx',"TS='o';pm=true;for(const t of S.txs.filter(t=>t.out>0&&t.acc===ta))pk.add(t.id)"),('an',''),('ti','S.set.tithe=1'),('set',"st='dsp'"),('set',"st='save'"),('my',"mt='use'"),('my',"mt='goal'"),('my',''),('set','')];tot=0
    KEY="()=>[...document.querySelectorAll('nav button,main button,#rt button,main tr[data-a],main summary')].map((e,i)=>{const r=e.getBoundingClientRect();return{i,a:e.dataset.a||'',v:e.dataset.v||e.dataset.c||'',t:(e.innerText||e.getAttribute('aria-label')||'').trim().replace(/\\s+/g,' ').slice(0,24),d:!!e.disabled,s:r.width>0&&r.height>0&&(e.checkVisibility()||!!e.closest('details')),cur:e.getAttribute('aria-current')==='page'||e.getAttribute('aria-pressed')==='true'||e.matches('tr.on')||!!e.closest('tr.on')&&e.dataset.a==='selM'}})"
    SNAP="()=>{const f=[...document.querySelectorAll('input,select,textarea,details')].map(e=>e.checked+'|'+e.value+'|'+e.open).join();return document.body.innerHTML+f+scrollY+(window.__p||'')+document.documentElement.outerHTML.length+document.documentElement.getAttribute('style')}"
    for st in([FULL] if 'a' in PART else [])+([BASE] if 'b' in PART else []):
        x=page(st)
        def go(k,js): put_(x,st);x.evaluate("([k,js])=>{tab=k;mon='2026-12';if(js)eval(js);render()}",[k,js]) if not js else x.evaluate("()=>{tab='"+k+"';mon='2026-12';"+js+";render()}")
        for k,js in SCR:
            x=page(st);go(k,js);B=x.evaluate(KEY);done=set()
            for q in B:
                g=(q['a'],q['v'] if len(q['v'])<9 else '',q['t'] if not q['a'] else '')
                if q['d'] or not q['s'] or q['cur'] or g in done or q['t']=='100%': continue # 100%일 때 [100%]는 바뀔 것이 없다
                done.add(g);go(k,js);e=x.locator('nav button,main button,#rt button,main tr[data-a],main summary').nth(q['i']);e.evaluate("e=>{const d=e.closest('details');if(d&&e.tagName!=='SUMMARY')d.open=true}");s0=x.evaluate(SNAP);d0=x.evaluate("JSON.stringify(S.txs)+JSON.stringify(S.accs)+JSON.stringify(S.mine)");ev=[];f1=lambda z:ev.append('파일');x.on('filechooser',f1);x.on('download',f1);w=f"{k} [{q['t'] or q['a']}]";tot+=1
                try: e.click(timeout=1500)
                except Exception as z: ok('누를 수 없음(가려짐)',False,w+' '+str(z).split('\n')[0][:60]);x.remove_listener('filechooser',f1);x.remove_listener('download',f1);continue
                x.wait_for_timeout(60)
                if x.evaluate(SNAP)==s0 and not ev: x.wait_for_timeout(500)
                ok('눌러도 반응이 없음',x.evaluate(SNAP)!=s0 or bool(ev),w)
                x.remove_listener('filechooser',f1);x.remove_listener('download',f1)
                if x.locator('dialog[open]').count():
                    t=x.locator('dialog h4').last.inner_text() if x.locator('dialog h4').count() else '제목 없음'
                    ok('창에 제목이 있음',t!='제목 없음',w)
                    r=x.evaluate("()=>{const d=[...document.querySelectorAll('dialog[open]')].pop(),r=d.getBoundingClientRect();return[r.top>=0&&r.bottom<=innerHeight&&r.right<=innerWidth,[...d.querySelectorAll('button')].some(b=>/취소|닫기|확인|그대로|나중/.test(b.innerText)||b.hasAttribute('data-x'))]}")
                    ok('창이 화면 안에 다 들어옴',r[0],w+' > '+t);ok('창에 닫는 단추가 있음',r[1],w+' > '+t)
                    for a in x.evaluate(LOOK): ok('창: '+a[0],False,t[:18]+' > '+a[1])
                    x.keyboard.press('Escape');x.wait_for_timeout(60);ok('Esc로 닫힘',x.locator('dialog[open]').count()==0,w+' > '+t)
                elif not x.evaluate('prac') and x.evaluate("JSON.stringify(S.txs)+JSON.stringify(S.accs)+JSON.stringify(S.mine)")!=d0: ok('자료가 바뀌었으면 되돌릴 수 있음',x.evaluate('UN.length')>0,w)
    # ---------- 3 보기, 4 말
    for w,h in((1366,768),(1024,768),(1920,1080)) if 'c' in PART else ():
        for st in(None,BASE,FULL):
            x=page(st,w,h)
            for k,js in SCR:
                x.evaluate("()=>{tab='"+k+"';mon='2026-12';"+js+";render()}");x.wait_for_timeout(30)
                for a in x.evaluate(LOOK): ok(f'{k}: '+a[0],False,a[1])
                t=x.inner_text('body')
                for z in WORDS: ok('쓰지 않기로 한 말',z not in t,k+' '+z)
                if st and w==1366: x.screenshot(path=str(SHOTS/f"use_{k}_{'다나눔' if st is FULL else '안나눔'}{'_출금' if 'o' in js[-3:] else ''}.png"))
    ok('화면 오류',not er,er[:3]);b.close()
if SMALL:
    print('작은 글씨(px별 가짓수)');G={}
    for (n,z),t in SMALL.items(): G.setdefault(n,[]).append(f'{z}px {len(t)}')
    for n in G: print('  ',n,', '.join(sorted(G[n])))
print(f'누른 단추 {tot}개');print('통과',R[0],'실패',R[1]);sys.exit(1 if R[1] else 0)
