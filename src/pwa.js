/* 설치와 업데이트 (주소로 열었을 때만) */
const WEB=location.protocol==='https:'||location.hostname==='localhost',UA=navigator.userAgent,SEEN=APP+'-seen',NOTE=__NOTE__;
const INAPP=/KAKAOTALK|NAVER\(inapp|Instagram|FBAN|FBAV|Line\/|BAND\//i.test(UA),AND=/Android/i.test(UA),IOS=/iPhone|iPad/i.test(UA),EDGE=/Chrome\/.*Edg\//.test(UA)&&!AND,CHROME=/Chrome\//.test(UA)&&(EDGE||!/Edg/.test(UA))&&!/OPR|SamsungBrowser|Whale|; wv\)/.test(UA)&&!INAPP;
const isApp=()=>matchMedia('(display-mode:standalone)').matches||navigator.standalone===true;
let insE=null,insDone=false,newV='',waited=false;
const toChrome=()=>{location.href=`intent://${location.host}${location.pathname}#Intent;scheme=https;package=com.android.chrome;end`};
const copyUrl=async()=>{const u=location.origin+location.pathname;try{await navigator.clipboard.writeText(u);toast('주소를 복사했습니다. 크롬이나 엣지 주소창에 붙여넣으세요')}catch(e){ask('이 주소를 크롬이나 엣지에서 여세요',u,'확인',1)}};
async function install(){if(!insE)return ask('브라우저 메뉴에서 설치하세요',AND?'크롬 오른쪽 위 점 세 개를 누르고 [홈 화면에 추가] 또는 [앱 설치]를 누르세요.':EDGE?'엣지 오른쪽 위 점 세 개 → [앱] → [이 사이트를 앱으로 설치]를 누르세요. [앱]이 안 보이면 [기타 도구] 안에 있을 수 있습니다. 이미 설치했다면 바탕화면이나 시작 메뉴의 심플장부로 여세요.':'크롬 오른쪽 위 점 세 개 → [전송, 저장, 공유] → [페이지를 앱으로 설치]를 누르세요. 이미 설치했다면 주소창 오른쪽에 [앱에서 열기]가 보입니다.','확인',1);const e=insE;insE=null;e.prompt();await e.userChoice.catch(()=>{});render()}
function appBar(){if(!WEB)return'';if(newV)return`<div class="ibd upd" role="status"><img src="icon-192.png" alt=""><span><b>새 판(${h(newV)})이 나왔습니다</b><i>누르면 바로 바뀝니다. 적어 둔 자료는 그대로입니다</i></span><em><button class="go" data-a="update">지금 바꾸기</button></em></div>`;if(isApp())return'';
  if(insDone)return'<div class="nt">설치했습니다. 이 창은 닫고 바탕화면의 심플장부 아이콘으로 열어 주세요</div>';
  if(AND&&!CHROME)return'<div class="nt">크롬에서 열어야 설치할 수 있습니다<button class="lk" data-a="chrome">크롬으로 열기</button></div>';
  if(IOS)return`<div class="nt">${INAPP?'Safari로 열어 주세요. 이 창에서는 설치할 수 없습니다':'공유 버튼(네모에 위 화살표)을 누르고 [홈 화면에 추가]를 고르세요'}</div>`;
  if(!CHROME)return'<div class="nt">크롬이나 엣지에서 열어 설치해 주세요. 자료는 브라우저마다 따로 저장됩니다<button class="lk" data-a="copyUrl">주소 복사</button></div>';
  return noBand()||!insE&&!waited?'':`<div class="ibd"><img src="icon-192.png" alt=""><span><b>심플장부 설치하기</b><i>${AND?'홈 화면':'바탕화면'} 아이콘으로 바로 열고, 인터넷이 없어도 됩니다</i></span><em><button class="go" data-a="install">설치</button><button class="no" data-a="insX" aria-label="설치 안내 닫기"><svg aria-hidden="true" width="14" height="14" viewBox="0 0 14 14"><path d="M2 2l10 10M12 2L2 12" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg></button></em></div>`}
/* 설치 띠의 X를 누르면 다시 안 나오고, 설치 단추는 설정에 남는다 */
let bandX=false;try{bandX=localStorage.getItem(APP+'-noband')==='1'}catch(e){}
const noBand=()=>bandX;
const insX=()=>{bandX=true;try{localStorage.setItem(APP+'-noband','1')}catch(e){}render();toast('설치 안내를 닫았습니다. 설정에서 언제든 설치할 수 있습니다')};
const insSet=()=>WEB&&CHROME&&!prac&&!isApp()&&!insDone&&noBand()?'<h3>앱으로 설치</h3><div class="pn pad">아이콘으로 바로 열고, 인터넷이 없어도 쓸 수 있습니다. <button data-a="install" style="margin-left:.5rem">설치하기</button></div>':'';
const okIndex=t=>t.slice(0,600).includes(`<meta name="app-id" content="${APP}">`);
const mine=async()=>(await navigator.serviceWorker?.getRegistrations?.()||[]).filter(r=>r.scope===new URL('./',location.href).href);
async function checkNew(){if(!WEB||!navigator.onLine)return;try{const v=await(await fetch('version.json?t='+Date.now(),{cache:'no-store'})).json();if(v.app===APP&&+v.version>+APP_V&&newV!==v.version){newV=v.version;render()}}catch(e){}}
async function update(){if($('dialog[open]'))return;try{const r=await fetch('index.html?t='+Date.now(),{cache:'no-store'}),t=await r.text();if(!r.ok||!okIndex(t))throw 0}catch(e){return ask('지금은 바꿀 수 없습니다','인터넷 연결을 확인하고 잠시 뒤 다시 눌러 주세요. 자료는 그대로입니다.','확인',1)}
  try{const d=localStorage.getItem(KEY);if(d)localStorage.setItem(KEY+'-before-update',d)}catch(e){}
  for(const r of await mine())await r.unregister();for(const k of await caches.keys())if(k.startsWith(APP+'-'))await caches.delete(k);
  await Promise.all(['./','index.html','sw-job-ledger.js','manifest.webmanifest'].map(f=>fetch(f,{cache:'reload'}).catch(()=>{})));location.replace(location.pathname+'?v='+Date.now())}
A.install=install;A.insX=insX;A.update=update;A.chrome=toChrome;A.copyUrl=copyUrl;
if(WEB){if(AND&&INAPP&&!sessionStorage.getItem(APP+'-went')){try{sessionStorage.setItem(APP+'-went','1')}catch(e){}addEventListener('load',()=>setTimeout(toChrome,300))}
  addEventListener('beforeinstallprompt',e=>{e.preventDefault();insE=e;render()});addEventListener('appinstalled',()=>{insE=null;insDone=true;render()});setTimeout(()=>{waited=true;if(!insE)render()},8000);
  navigator.serviceWorker?.register('sw-job-ledger.js',{scope:'./',updateViaCache:'none'}).catch(()=>{});
  let at=Date.now();checkNew();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&Date.now()-at>6e5){at=Date.now();checkNew()}});
  if(location.search)history.replaceState(null,'',location.pathname);
  let seen='';try{seen=localStorage.getItem(SEEN)||''}catch(e){}const mark=()=>{try{localStorage.setItem(SEEN,APP_V)}catch(e){}};
  if(!seen&&!S.jobs.length&&!S.txs.length)mark();else if(seen!==APP_V)ask(`새 판(${APP_V})으로 바뀌었습니다`,NOTE,'확인',1).then(mark)}
