"""시험 공용: 날짜를 2026-12-22로 고정(달이 바뀌어도 시험이 같은 결과를 내게)"""
import pathlib,sys,tempfile
sys.path.append(str(pathlib.Path(__file__).resolve().parent/'시험자료'/'pylib')) # 엑셀을 만드는 부품(openpyxl)
SRC=pathlib.Path(__file__).resolve().parent;ROOT=SRC.parent;FIX=SRC/'시험자료';TMP=pathlib.Path(tempfile.gettempdir())/'job-ledger-test'/str(__import__('os').getpid());TMP.mkdir(parents=True,exist_ok=True)
SHOTS=SRC/'shots';SHOTS.mkdir(exist_ok=True)
def html(): return max((ROOT/'자료').glob('심플장부_v*.html'),key=lambda f:int(f.stem.split('_v')[1])).as_uri()
# 예전 시험은 입금과 출금을 함께 보는 상태(TS='')로 돌린다. 탭 자체는 test_side.py와 test_prac.py(tabs=True)가 본다
ALL="addEventListener('DOMContentLoaded',()=>{try{const r=render;render=()=>{TS='';return r()};if(S.txs.length)render()}catch(e){}})"
# 31판에서 업무일지·달력보기는 작업이 있을 때만, 한 해·십일조는 이번 달 화면에서 들어간다. 그 화면들의 옛 시험은 들어가는 단추만 시험이 만들어 준다
OLD="addEventListener('DOMContentLoaded',()=>{try{const r=render;render=()=>{const v=r(),n=document.querySelector('nav');for(const k of['tab','cal','an','ti'])if(!n.querySelector(`[data-v=${k}]`))n.insertAdjacentHTML('beforeend',`<button data-a=tab data-v=${k}>${k}</button>`);if(!document.querySelector('#total'))n.insertAdjacentHTML('beforebegin','<b id=total>'+won(sum(S.jobs,owe))+'</b>');return v};if(!S.jobs.length)tab='tab';mon=today().slice(0,7);render()}catch(e){}})"
def fix(b,tabs=False,old=False):
    a,g=b.new_context,b.new_page
    def nc(**k): c=a(**k);c.clock.set_fixed_time('2026-12-22T10:00:00+09:00');tabs or c.add_init_script(ALL);old and c.add_init_script(OLD);return c
    def np(**k): x=nc(**k).new_page();return x
    b.new_context,b.new_page=nc,np;return b
# 29판 거래내역: 줄 왼쪽 네모로 고르고 목록 위 고정 줄의 단추로 나눈다
def row(x,n,i=0): return x.locator(f'#main .rows tbody tr[data-a=pkR]:has(.who:text-is("{n}"))').nth(i)
def pick(x,n,i=0): row(x,n,i).locator('.pk input').click()
def bar(x,c): x.locator(f'.pkm [data-c={c}]').click();x.wait_for_timeout(60)
def put(x,n,c,i=0): pick(x,n,i);bar(x,c)
def puts(x,n,c): # 이름이 같은 것까지
    pick(x,n)
    if x.locator('[data-a=pkN]').count(): x.click('[data-a=pkN]')
    bar(x,c)
def why(x,n,k,i=0): pick(x,n,i);x.click('.pkb [data-a=why]');x.click(f'dialog [data-i="{k}"]');x.wait_for_timeout(60)
def more(x,a): x.click('.mo summary');x.click(f'.mo [data-a={a}]')
def only(x,v): x.evaluate("v=>A.tf({v})",v);x.wait_for_timeout(60)
