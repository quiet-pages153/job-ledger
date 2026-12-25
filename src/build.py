"""python src/build.py -> 맨 위 폴더(깃허브에 올릴 파일), 자료/심플장부_vN.html(더블클릭용). 버전은 V 한 곳만 고친다."""
import base64,pathlib,json,re
V='36';APP='job-ledger'
R=pathlib.Path(__file__).resolve().parent;D=R.parent;L=R/'lib';Z=D/'자료';Z.mkdir(exist_ok=True)
put=lambda f,t:f.write_text(t,encoding='utf-8',newline='\n')
rd=lambda f:(R/f).read_text(encoding='utf-8')
font=base64.b64encode((L/'SUIT-Variable.woff2').read_bytes()).decode()
lib=(L/'xlsx.full.min.js').read_text(encoding='utf-8').replace('</script','<\\/script')
# 새 모양(ui.css)의 10px 이상 치수에 글씨 크기 설정을 곱한다. 화면 폭 조건(@media)은 그대로 둔다
kpx=lambda t:'\n'.join((m.group(1)+re.sub(r'(?<![\w.#])(\d{2,3})px',r'calc(\1px*var(--k))',m.group(2))) for l in t.split('\n') for m in[re.match(r'((?:@media\([^)]*\)\{)?)(.*)',l,re.S)])
note=rd('notes.txt').strip()
def page(web):
    csp="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:"+(" 'self'" if web else '')+"; font-src data:; connect-src "+("'self'; manifest-src 'self'; worker-src 'self'" if web else "'none'")+"; form-action 'none'"
    link='<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png"><meta name="theme-color" content="#12305c"><meta name="robots" content="noindex">' if web else ''
    js=rd('app.js').replace('__TX__',rd('tx.js')+rd('home.js')+rd('see.js')).replace('__MY__',rd('my.js')).replace('__OUT__',rd('out.js')+rd('grid.js')).replace('__PWA__',rd('pwa.js').replace('__NOTE__',json.dumps(note,ensure_ascii=False))).replace('__V__',V).replace('__LOGO__',base64.b64encode((R/'logo.png').read_bytes()).decode())
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="app-id" content="{APP}"><title>심플장부</title><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}">{link}
<!-- 글꼴 SUIT (SIL Open Font License 1.1), 엑셀 읽기 SheetJS (Apache License 2.0) -->
<style>@font-face{{font-family:S;src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:100 900}}
{rd('style.css')}{kpx(rd('ui.css'))}</style></head><body><div class="x"><aside id="side"></aside><main id="main"></main><section id="rt" class="rt" aria-label="정산과 고른 내용"></section></div><div id="toast" role="status" hidden></div>
<script>{lib}</script><script>
{js}</script></body></html>'''
put(Z/f'심플장부_v{V}.html',page(0));put(D/'index.html',page(1))
put(D/'sw-job-ledger.js',rd('sw.src.js').replace('__V__',V))
put(D/'version.json',json.dumps(dict(app=APP,name='심플장부',version=V,note=note),ensure_ascii=False))
put(D/'manifest.webmanifest',json.dumps(dict(id=f'/{APP}/',name='심플장부',short_name='심플장부',description='들어온 돈과 나간 돈, 사업 순수익',lang='ko',start_url='./',scope='./',display='standalone',background_color='#eff0f2',theme_color='#12305c',icons=[dict(src='icon-192.png',sizes='192x192',type='image/png',purpose='any'),dict(src='icon-512.png',sizes='512x512',type='image/png',purpose='any'),dict(src='icon-maskable-512.png',sizes='512x512',type='image/png',purpose='maskable')]),ensure_ascii=False,indent=1))
put(D/'.nojekyll','')
print('심플장부',V,'만들었습니다')
