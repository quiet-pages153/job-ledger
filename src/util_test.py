"""시험 공용: 날짜를 2026-12-22로 고정(달이 바뀌어도 시험이 같은 결과를 내게)"""
import pathlib,re,sys,tempfile
sys.path.append(str(pathlib.Path(__file__).resolve().parent/'시험자료'/'pylib')) # 엑셀을 만드는 부품(openpyxl)
SRC=pathlib.Path(__file__).resolve().parent;ROOT=SRC.parent;FIX=SRC/'시험자료';TMP=pathlib.Path(tempfile.gettempdir())/'job-ledger-test'/str(__import__('os').getpid());TMP.mkdir(parents=True,exist_ok=True)
SHOTS=SRC/'shots';SHOTS.mkdir(exist_ok=True)
def html():
    """만든 파일을 그대로 쓰되, 예전 시험이 '안 나눈 것만' 볼 수 있게 줄을 고르는 자리 하나에만 문을 낸 사본. window.tR가 없으면 앱과 똑같다"""
    f=max((ROOT/'자료').glob('심플장부_v*.html'),key=lambda f:int(f.stem.split('_v')[1]));t=f.read_text(encoding='utf-8');a='txRows=()=>{const hit=';assert t.count(a)==1;g=TMP/f.name;g.write_text(t.replace(a,'txRows=()=>{const Z=window.tR?.();if(Z)return Z;const hit='),encoding='utf-8',newline='\n');return g.as_uri()
# 예전 시험은 입금과 출금을 함께 보는 상태(TS='')로 돌린다. 탭 자체는 test_side.py와 test_prac.py(tabs=True)가 본다
# 36판부터는 한 통장씩 보고, 짐작해서 채우고, [여러 건 고르기]를 눌러야 네모가 나온다. 예전 시험은 모든 통장을 함께, 짐작 없이, 고르는 상태로 돌린다(그 셋은 test_new36.py가 본다)
ALL="addEventListener('DOMContentLoaded',()=>{try{const r=render;fillG=()=>0;window.tf='all';window.tR=()=>tf==='todo'?S.txs.filter(t=>!t.cat).sort((a,b)=>a.date<b.date?1:-1):null;A.tf=d=>{tf=d.v;render()};const t0=A.tab;A.tab=d=>{t0(d)};render=()=>{TS=window.sd||'';ta='*';if(tab==='tx')pm=true;return r()};if(S.txs.length)render()}catch(e){console.log('시험 준비 '+e)}})"
# 31판에서 업무일지·달력보기는 작업이 있을 때만, 한 해·십일조는 이번 달 화면에서 들어간다. 그 화면들의 옛 시험은 들어가는 단추만 시험이 만들어 준다
OLD="addEventListener('DOMContentLoaded',()=>{try{const r=render;render=()=>{const v=r(),n=document.querySelector('nav');for(const k of['tab','cal','an','ti'])if(!n.querySelector(`[data-v=${k}]`))n.insertAdjacentHTML('beforeend',`<button data-a=tab data-v=${k}>${k}</button>`);if(!document.querySelector('#total'))n.insertAdjacentHTML('beforebegin','<b id=total>'+won(sum(S.jobs,owe))+'</b>');return v};if(!S.jobs.length)tab='tab';mon=today().slice(0,7);render()}catch(e){}})"
def fix(b,tabs=False,old=False):
    a,g=b.new_context,b.new_page
    def nc(**k): c=a(**k);c.clock.set_fixed_time('2026-12-22T10:00:00+09:00');tabs or c.add_init_script(ALL);old and c.add_init_script(OLD);return c
    def np(**k): x=nc(**k).new_page();return x
    b.new_context,b.new_page=nc,np;return b
# 29판 거래내역: 줄 왼쪽 네모로 고르고 목록 위 고정 줄의 단추로 나눈다
def row(x,n,i=0): return x.locator(f'#main .rows tbody tr[data-v]:has(.who:text-is("{n}"))').nth(i)
def pick(x,n,i=0):
    if not x.locator('#main .rows .pk').count(): x.click('#main [data-a=pm]')
    row(x,n,i).locator('.pk input').click()
def bar(x,c): x.select_option('[data-s=pkC]',c);x.wait_for_timeout(60)
def put(x,n,c,i=0): pick(x,n,i);bar(x,c)
def puts(x,n,c): # 이름이 같은 것까지
    pick(x,n)
    if x.locator('[data-a=pkN]').count(): x.click('[data-a=pkN]')
    bar(x,c)
def why(x,n,k,i=0): pick(x,n,i);x.click('.pkb [data-a=why]');x.click(f'dialog [data-i="{k}"]');x.wait_for_timeout(60)
def more(x,a): x.click('.mo summary');x.click(f'.mo [data-a={a}]')
def only(x,v): x.evaluate("v=>A.tf({v})",v);x.wait_for_timeout(60)
# 36판: 왼쪽의 통장·카드는 접혀 있어 묶음을 먼저 펼친다
def acc(x,i):
    if not x.locator(f'.acc [data-v="{i}"]').count(): x.click(f'.acc .og[aria-expanded=false][data-v="'+x.evaluate("i=>AG().find(g=>g[1].some(a=>a.id===i))[0]",i)+'"]')
    x.click(f'.acc [data-v="{i}"]')
# 고른 것에 정할 수 있는 구분(앞의 숫자는 글쇠라 뺀다)
def cats(x): return [re.sub(r'^\d ','',q) for q in x.locator('[data-s=pkC] option:not([value=""])').all_text_contents()]
# 섞어 골랐을 때 한쪽만 남긴다
def side(x,v): x.evaluate("v=>A.pkI({v})",v);x.wait_for_timeout(40)
# 보이는 것 모두 고르기(표 제목의 네모)
def every(x):
    if not x.locator('#main .rows .pk').count(): x.click('#main [data-a=pm]')
    x.click('.rows thead .pk input');x.wait_for_timeout(40)
# 줄에 적힌 구분
def lab(x,n,i=0): return row(x,n,i).locator('[data-s=rc]').evaluate("e=>e.selectedOptions[0].text")
