"""한 번에 점검. 앱을 고치면 늘 이것 하나만 돌린다.
py -3 src/check_all.py          전부 (돈, 엑셀, 단추, 사용성)
py -3 src/check_all.py 사용성    사용성만
py -3 src/check_all.py test_xls  그 시험만
6개씩 함께 돌리고, 마지막에 표로 알려 준다. 자세한 결과는 임시 폴더의 job-ledger-test/결과"""
import os,re,subprocess,sys,tempfile,time,pathlib
from concurrent.futures import ThreadPoolExecutor
SRC=pathlib.Path(__file__).resolve().parent;OUT=pathlib.Path(tempfile.gettempdir())/'job-ledger-test'/'결과';OUT.mkdir(parents=True,exist_ok=True)
# 화면 점검은 PC만(390은 휴대폰이라 뺌)
USE=['test_use a','test_use b','test_use c']
ALL=['test_mix 0 15','test_mix 15 30','test_mix 30 45','test_app','test_money 0 2','test_money 3 5','test_money 6 8','test_money 9 10','test_my 0 30','test_my 30 60','test_xls 1','test_xls 2','test_side','test_grid','test_new38','test_new37','test_new36','test_new35','test_new34','test_new33','test_new32','test_new31','test_new30','test_new29','test_stay 1366','test_stay 1024','test_prac','test_pay','test_month','test_pwa']
def run(t):
    a=t.split();s=time.time();f=OUT/(t.replace(' ','_')+'.txt');e=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONPATH=str(SRC/'시험자료'/'pylib'))
    try: r=subprocess.run([sys.executable,str(SRC/(a[0]+'.py')),*a[1:]],cwd=SRC.parent,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=420);o,c=r.stdout.decode('utf-8','replace'),r.returncode
    except subprocess.TimeoutExpired as z: o,c=(z.stdout or b'').decode('utf-8','replace')+'\n시간 넘김',9
    f.write_text(o,encoding='utf-8');bad=[l for l in o.splitlines() if l.startswith(('실패','시간 넘김','Traceback')) or re.match(r'\w*(Error|Exception)',l)]
    return t,c,bad,time.time()-s,o
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    w=[a for a in sys.argv[1:] if a!='사용성'];L=USE if '사용성' in sys.argv else [t for t in USE+ALL if t.split()[0] in w] or USE+ALL;s=time.time();n=0
    with ThreadPoolExecutor(6) as x:
        for t,c,bad,d,o in x.map(run,L):
            good=not c and not bad;n+=not good;print('좋음' if good else '문제',t,f'{d:.0f}초',flush=True)
            for l in bad[:12]: print('     ',l[:200])
            if '작은 글씨(' in o: print('      작은 글씨 목록은',OUT/(t.replace(' ','_')+'.txt'))
    print(f'\n{len(L)}묶음 중 문제 {n}묶음, {time.time()-s:.0f}초');print('이 점검이 못 보는 것: 실제 은행 엑셀의 새 모양, 말이 헷갈리는지, 처음 보는 사람이 알아보는지. 화면 사진(src/shots/use_*.png)을 눈으로 본다.');sys.exit(1 if n else 0)
