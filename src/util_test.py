"""시험 공용: 날짜를 2026-12-22로 고정(달이 바뀌어도 시험이 같은 결과를 내게)"""
import pathlib,tempfile
SRC=pathlib.Path(__file__).resolve().parent;ROOT=SRC.parent;FIX=SRC/'시험자료';TMP=pathlib.Path(tempfile.gettempdir())/'job-ledger-test'/str(__import__('os').getpid());TMP.mkdir(parents=True,exist_ok=True)
SHOTS=SRC/'shots';SHOTS.mkdir(exist_ok=True)
def html(): return max((ROOT/'자료').glob('심플장부_v*.html'),key=lambda f:int(f.stem.split('_v')[1])).as_uri()
# 예전 시험은 입금과 출금을 함께 보는 상태(TS='')로 돌린다. 탭 자체는 test_side.py와 test_prac.py(tabs=True)가 본다
ALL="addEventListener('DOMContentLoaded',()=>{try{const r=render;render=()=>{TS='';return r()};if(S.txs.length)render()}catch(e){}})"
def fix(b,tabs=False):
    a,g=b.new_context,b.new_page
    def nc(**k): c=a(**k);c.clock.set_fixed_time('2026-12-22T10:00:00+09:00');tabs or c.add_init_script(ALL);return c
    def np(**k): x=nc(**k).new_page();return x
    b.new_context,b.new_page=nc,np;return b
