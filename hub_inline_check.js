
let CURRENT_CONFIG = null;
let CURRENT_STATUS = null;   // {socks5:{id:bool}, routers:{id:{web,ssh}}}
let CURRENT_FILTER = '__all__';   // 设备列表当前按哪个 socks5 id 筛选；__all__=全部
let statusTimer = null;
let resetToken = null;
let term = null, fitAddon = null, ws = null;

/* ---------- 通用 ---------- */
async function api(url, opts={}) {
  const r = await fetch(url, {headers:{'Content-Type':'application/json'}, ...opts});
  try { return await r.json(); } catch(e){ return {ok:false,error:'服务器返回异常'}; }
}
function showMsg(id, text, type='err'){
  const el = document.getElementById(id);
  el.textContent = text; el.className = 'msg ' + type;
}
function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }

/* ---------- 认证 ---------- */
function showLogin(){ document.getElementById('login-box').classList.remove('hidden'); document.getElementById('forgot-box').classList.add('hidden'); document.getElementById('reset-box').classList.add('hidden'); }
function showForgot(){ document.getElementById('login-box').classList.add('hidden'); document.getElementById('forgot-box').classList.remove('hidden'); document.getElementById('reset-box').classList.add('hidden'); }

async function doLogin(){
  const r = await api('/api/login', {method:'POST', body:JSON.stringify({
    username: document.getElementById('login-user').value.trim(),
    password: document.getElementById('login-pass').value
  })});
  if(r.ok){ enterApp(); } else { showMsg('login-msg', r.error||'登录失败'); }
}
document.getElementById('login-pass').addEventListener('keydown', e=>{ if(e.key==='Enter') doLogin(); });

async function getChallenge(){
  const r = await api('/api/reset/challenge', {method:'POST', body:'{}'});
  if(!r.ok){ showMsg('forgot-msg', r.error||'获取失败'); return; }
  resetToken = r.token;
  const box = document.getElementById('reset-questions');
  box.innerHTML = r.questions.map((q,i)=>`
    <div class="field"><label>${i+1}. ${esc(q.question)}</label>
      <input id="ra-${q.id}" placeholder="请输入答案"></div>`).join('');
  document.getElementById('forgot-box').classList.add('hidden');
  document.getElementById('reset-box').classList.remove('hidden');
}

async function doReset(){
  const answers = {};
  document.querySelectorAll('#reset-questions input').forEach(inp=>{
    answers[inp.id.replace('ra-','')] = inp.value.trim();
  });
  const r = await api('/api/reset/confirm', {method:'POST', body:JSON.stringify({token:resetToken, answers})});
  if(r.ok){ showMsg('reset-msg', r.message||'重置成功', 'ok'); setTimeout(showLogin, 1200); }
  else { showMsg('reset-msg', r.error||'重置失败'); }
}

async function doLogout(){
  await api('/api/logout', {method:'POST', body:'{}'});
  document.getElementById('app').classList.add('hidden');
  document.getElementById('auth-wrap').classList.remove('hidden');
  showLogin();
}

async function checkAuth(){
  const r = await api('/api/me');
  if(r.auth) enterApp();
  else { document.getElementById('auth-wrap').classList.remove('hidden'); }
}

async function enterApp(){
  document.getElementById('auth-wrap').classList.add('hidden');
  document.getElementById('app').classList.remove('hidden');
  const me = await api('/api/me');
  document.getElementById('header-user').textContent = '👤 ' + (me.username||'');
  await loadConfig();
  renderRouters();
  switchTab('routers');
  // 链路状态异步加载 + 每 30 秒刷新一次（不阻塞首屏）
  refreshStatus();
  if(statusTimer) clearInterval(statusTimer);
  statusTimer = setInterval(refreshStatus, 30000);
}

/* ---------- 链路状态 ---------- */
async function refreshStatus(){
  try {
    CURRENT_STATUS = await api('/api/status');
    applyStatusToCards();
    applyStatusToConfig();
  } catch(e){ /* 状态刷新失败不影响页面 */ }
}
// 单台路由器是否"链路正常"：启用 + 所属 socks5 启用 + web 可达
function routerUp(r){
  if(!CURRENT_STATUS) return null;                     // 尚未加载
  if(r.enabled === false) return false;                // 未启用 -> 灰
  const scEn = CURRENT_STATUS.socks5 && CURRENT_STATUS.socks5[r.socks5];
  if(scEn === false) return false;                     // 代理未启用 -> 灰
  const st = CURRENT_STATUS.routers && CURRENT_STATUS.routers[r.id];
  if(!st) return false;
  return !!(st.web);                                   // web 可达 -> 绿，否则红
}
function linkPillUp(isUp){
  return `<span class="link-pill ${isUp?'ok':'bad'}"><span class="mini-dot"></span>${isUp?'正常':'不可达'}</span>`;
}
function toggleHtml(enabled, attr, i){
  return `<label class="toggle"><input type="checkbox" data-${attr}="enabled" data-i="${i}" ${enabled?'checked':''}><span class="slider"></span></label>`;
}
function applyStatusToCards(){
  if(!CURRENT_CONFIG) return;
  (CURRENT_CONFIG.routers||[]).forEach(r=>{
    const d = document.getElementById('dot-'+r.id);
    if(!d) return;
    d.className = 'dot';
    const up = routerUp(r);
    if(r.enabled === false) d.classList.add('disabled');       // 灰
    else if(CURRENT_STATUS == null) { /* 加载中，保持灰 */ }
    else if(up === true) d.classList.add('on');                 // 绿
    else d.classList.add('off');                                // 红
  });
}
function applyStatusToConfig(){
  if(!CURRENT_CONFIG || !CURRENT_STATUS) return;
  (CURRENT_CONFIG.socks5||[]).forEach((s,i)=>{
    const el = document.getElementById('sock-link-'+i);
    if(!el) return;
    if(s.enabled===false){ el.className='link-pill na'; el.innerHTML='<span class="mini-dot"></span>未启用'; }
    else { const up=!!CURRENT_STATUS.socks5[s.id]; el.className='link-pill '+(up?'ok':'bad'); el.innerHTML='<span class="mini-dot"></span>'+(up?'正常':'不可达'); }
  });
  (CURRENT_CONFIG.routers||[]).forEach((r,i)=>{
    const el = document.getElementById('router-link-'+i);
    if(!el) return;
    const up = routerUp(r);
    if(r.enabled===false){ el.className='link-pill na'; el.innerHTML='<span class="mini-dot"></span>未启用'; }
    else { el.className='link-pill '+(up?'ok':'bad'); el.innerHTML='<span class="mini-dot"></span>'+(up?'正常':'不可达'); }
  });
}

/* ---------- 修改密码 ---------- */
function openChangePwd(){ document.getElementById('pwd-modal').classList.remove('hidden'); }
async function doChangePwd(){
  const oldp=document.getElementById('pwd-old').value, n=document.getElementById('pwd-new').value, n2=document.getElementById('pwd-new2').value;
  if(n!==n2){ showMsg('pwd-msg','两次输入的新密码不一致'); return; }
  const r=await api('/api/change-password',{method:'POST',body:JSON.stringify({old_password:oldp,new_password:n})});
  if(r.ok){ showMsg('pwd-msg','修改成功','ok'); setTimeout(()=>document.getElementById('pwd-modal').classList.add('hidden'),1000); }
  else showMsg('pwd-msg',r.error||'修改失败');
}

/* ---------- 标签页 ---------- */
function switchTab(tab){
  document.getElementById('tab-routers').classList.toggle('active', tab==='routers');
  document.getElementById('tab-config').classList.toggle('active', tab==='config');
  document.getElementById('view-routers').classList.toggle('hidden', tab!=='routers');
  document.getElementById('view-config').classList.toggle('hidden', tab!=='config');
}

/* ---------- 设备列表 ---------- */
// 渲染按 SOCKS5 服务器名称的快速筛选栏（按钮显示名称+设备数）
function renderFilter(){
  const bar = document.getElementById('router-filter');
  if(!bar || !CURRENT_CONFIG) return;
  const rs = CURRENT_CONFIG.routers || [];
  const socks = CURRENT_CONFIG.socks5 || [];
  // 统计每个 socks5 下的设备数；只显示确有设备使用的服务器
  const counts = {};
  rs.forEach(r=>{ const k=r.socks5||'__none__'; counts[k]=(counts[k]||0)+1; });
  // 若当前筛选值已失效（如配置里删掉了该 socks5），回退到“全部”
  if(CURRENT_FILTER!=='__all__' && !(CURRENT_FILTER in counts)) CURRENT_FILTER='__all__';

  let html = '<span class="filter-label">🔻 按代理筛选</span>';
  html += `<button class="filter-chip ${CURRENT_FILTER==='__all__'?'active':''}" onclick="setFilter('__all__')">全部<span class="cnt">${rs.length}</span></button>`;
  // 先按配置中 socks5 的顺序，再补上引用了但未在 socks5 列表里的悬空 id
  const used = [];
  socks.forEach(s=>{ if(counts[s.id]) used.push({id:s.id, name:s.name||s.id, cnt:counts[s.id]}); });
  Object.keys(counts).forEach(k=>{
    if(k==='__none__' || used.some(u=>u.id===k)) return;
    used.push({id:k, name:socksName(k), cnt:counts[k]});
  });
  used.forEach(u=>{
    html += `<button class="filter-chip ${CURRENT_FILTER===u.id?'active':''}" onclick="setFilter('${esc(u.id)}')">${esc(u.name)}<span class="cnt">${u.cnt}</span></button>`;
  });
  if(counts['__none__']){
    html += `<button class="filter-chip ${CURRENT_FILTER==='__none__'?'active':''}" onclick="setFilter('__none__')">未指定代理<span class="cnt">${counts['__none__']}</span></button>`;
  }
  bar.innerHTML = html;
}
function setFilter(id){
  CURRENT_FILTER = id;
  renderFilter();     // 更新按钮高亮
  renderRouters();    // 重绘卡片（内部会按 CURRENT_FILTER 过滤）
}
function renderRouters(){
  renderFilter();
  const grid = document.getElementById('router-grid');
  const all = CURRENT_CONFIG.routers || [];
  if(!all.length){ grid.innerHTML='<p style="color:var(--muted)">暂无路由器，请在“配置”中添加。</p>'; return; }
  // 按当前筛选条件过滤卡片
  const rs = CURRENT_FILTER==='__all__' ? all : all.filter(r=>(r.socks5||'__none__')===CURRENT_FILTER);
  if(!rs.length){ grid.innerHTML='<p class="filter-empty">该代理下暂无设备，请切换其他筛选条件。</p>'; return; }
  grid.innerHTML = rs.map(r=>`
    <div class="card">
      <div class="card-head">
        <div class="card-title"><span class="dot" id="dot-${r.id}"></span>${esc(r.name)}</div>
        <span class="badge">${esc(r.group||'未分组')}</span>
      </div>
      <div class="card-info">
        <span>Web</span><b>${esc(r.web_host)}:${r.web_port}</b>
        <span>SSH</span><b>${esc(r.ssh_host)}:${r.ssh_port} (${esc(r.ssh_user)})</b>
        <span>代理</span><b>${esc(socksName(r.socks5))}</b>
        <span>备注</span><b>${esc(r.note||'-')}</b>
      </div>
      <div class="card-actions">
        <button class="btn btn-sm btn-web" onclick="openWeb('${r.id}')" ${r.enabled===false?'disabled title="该路由器已禁用"':''}>🌐 Web 后台</button>
        <button class="btn btn-sm btn-ssh" onclick="openTerminal('${r.id}','${esc(r.name)}')" ${r.enabled===false?'disabled title="该路由器已禁用"':''}>⌨ SSH 终端</button>
        <button class="btn btn-sm btn-ping" onclick="pingRouter('${r.id}')">测试</button>
      </div>
    </div>`).join('');
  applyStatusToCards();
}
function socksName(id){ const s=(CURRENT_CONFIG.socks5||[]).find(x=>x.id===id); return s?s.name:(id==='__none__'?'未指定代理':id); }

function openWeb(id){ window.open('/r/'+id+'/', '_blank'); }
function openTerminal(id, name){
  document.getElementById('app').classList.add('hidden');
  document.getElementById('terminal-view').classList.remove('hidden');
  document.getElementById('term-title').textContent = 'SSH 终端 - ' + name;
  const st = document.getElementById('term-status'); st.textContent='连接中…'; st.classList.remove('on');
  if(term){ term.dispose(); term=null; }
  if(ws){ try{ws.close();}catch(e){} }
  term = new Terminal({cursorBlink:true, fontFamily:'Consolas,Monaco,monospace', fontSize:14, theme:{background:'#000000'}});
  fitAddon = new FitAddon.FitAddon();
  term.loadAddon(fitAddon);
  try { term.loadAddon(new WebLinksAddon.WebLinksAddon()); } catch(e){}
  term.open(document.getElementById('terminal'));
  fitAddon.fit();
  term.focus();
  const proto = location.protocol==='https:'?'wss:':'ws:';
  ws = new WebSocket(proto+'//'+location.host+'/ws/ssh/'+id);
  ws.binaryType = 'arraybuffer';
  ws.onopen = ()=>{ st.textContent='已连接'; st.classList.add('on'); sendSize(); };
  ws.onmessage = e=>{
    if(typeof e.data==='string') term.write(e.data);
    else term.write(new Uint8Array(e.data));
  };
  ws.onclose = ()=>{ st.textContent='已断开'; st.classList.remove('on'); term.write('\r\n\x1b[31m[连接已关闭]\x1b[0m\r\n'); };
  ws.onerror = ()=>{ st.textContent='连接错误'; st.classList.remove('on'); };
  term.onData(d=>{ if(ws && ws.readyState===1) ws.send(d); });
  window.addEventListener('resize', sendSize);
}
function sendSize(){ if(ws && ws.readyState===1 && term) ws.send(JSON.stringify({type:'resize',cols:term.cols,rows:term.rows})); }
function closeTerminal(){
  if(ws) try{ws.close();}catch(e){}
  window.removeEventListener('resize', sendSize);
  document.getElementById('terminal-view').classList.add('hidden');
  document.getElementById('app').classList.remove('hidden');
}
async function pingRouter(id){
  const r = await api('/api/ping/'+id, {method:'POST', body:'{}'});
  if(r.ok) alert('测试结果：\nWeb：'+(r.web?'可达':'不可达')+'\nSSH：'+(r.ssh?'可达':'不可达'));
  else alert('测试失败：'+(r.error||''));
}

/* ---------- 配置 ---------- */
async function loadConfig(){
  CURRENT_CONFIG = await api('/api/config');
  const sb = document.getElementById('socks-body');
  sb.innerHTML = (CURRENT_CONFIG.socks5||[]).map((s,i)=>`
    <tr>
      <td>${toggleHtml(s.enabled!==false,'s',i)}</td>
      <td><span class="link-pill na" id="sock-link-${i}"><span class="mini-dot"></span>检测中…</span></td>
      <td><input value="${esc(s.id)}" data-s="id" data-i="${i}"></td>
      <td><input value="${esc(s.name)}" data-s="name" data-i="${i}"></td>
      <td><input value="${esc(s.host)}" data-s="host" data-i="${i}"></td>
      <td><input type="number" value="${s.port}" data-s="port" data-i="${i}"></td>
      <td><input value="${esc(s.username)}" data-s="username" data-i="${i}"></td>
      <td><input type="text" placeholder="${s.password_set?'已设置(留空不变)':'未设置'}" data-s="password" data-i="${i}"></td>
      <td><button class="icon-btn del" onclick="delRow(this)" title="删除">✕</button></td>
    </tr>`).join('');
  const rb = document.getElementById('routers-body');
  const opts = (CURRENT_CONFIG.socks5||[]).map(s=>`<option value="${s.id}">${esc(s.name)}</option>`).join('');
  rb.innerHTML = (CURRENT_CONFIG.routers||[]).map((r,i)=>`
    <tr>
      <td>${toggleHtml(r.enabled!==false,'r',i)}</td>
      <td><span class="link-pill na" id="router-link-${i}"><span class="mini-dot"></span>检测中…</span></td>
      <td><input value="${esc(r.id)}" data-r="id" data-i="${i}"></td>
      <td><input value="${esc(r.name)}" data-r="name" data-i="${i}"></td>
      <td><input value="${esc(r.group)}" data-r="group" data-i="${i}"></td>
      <td><select data-r="socks5" data-i="${i}">${opts}</select></td>
      <td><input value="${esc(r.web_host)}" data-r="web_host" data-i="${i}" style="width:60%"><input type="number" value="${r.web_port}" data-r="web_port" data-i="${i}" style="width:35%"></td>
      <td><input value="${esc(r.ssh_host)}" data-r="ssh_host" data-i="${i}" style="width:60%"><input type="number" value="${r.ssh_port}" data-r="ssh_port" data-i="${i}" style="width:35%"></td>
      <td><input value="${esc(r.ssh_user)}" data-r="ssh_user" data-i="${i}" style="width:45%"><input type="text" placeholder="${r.ssh_password_set?'已设置':'未设置'}" data-r="ssh_password" data-i="${i}" style="width:52%"></td>
      <td><button class="icon-btn del" onclick="delRow(this)" title="删除">✕</button></td>
    </tr>`).join('');
  // 选中当前 socks5
  (CURRENT_CONFIG.routers||[]).forEach((r,i)=>{
    const sel=document.querySelector(`select[data-r="socks5"][data-i="${i}"]`);
    if(sel) sel.value=r.socks5;
  });
  applyStatusToConfig();
}
function delRow(btn){ btn.closest('tr').remove(); }
function addSocks(){
  const tb=document.getElementById('socks-body');
  const i=tb.rows.length;
  tb.insertAdjacentHTML('beforeend',`<tr>
    <td>${toggleHtml(true,'s',i)}</td>
    <td><span class="link-pill na" id="sock-link-${i}"><span class="mini-dot"></span>未检测</span></td>
    <td><input data-s="id" data-i="${i}" value="s${Date.now().toString().slice(-5)}"></td>
    <td><input data-s="name" data-i="${i}"></td>
    <td><input data-s="host" data-i="${i}"></td>
    <td><input type="number" value="1080" data-s="port" data-i="${i}"></td>
    <td><input data-s="username" data-i="${i}"></td>
    <td><input data-s="password" data-i="${i}"></td>
    <td><button class="icon-btn del" onclick="delRow(this)">✕</button></td></tr>`);
}
function addRouter(){
  const tb=document.getElementById('routers-body'); const i=tb.rows.length;
  const opts=(CURRENT_CONFIG.socks5||[]).map(s=>`<option value="${s.id}">${esc(s.name)}</option>`).join('');
  tb.insertAdjacentHTML('beforeend',`<tr>
    <td>${toggleHtml(true,'r',i)}</td>
    <td><span class="link-pill na" id="router-link-${i}"><span class="mini-dot"></span>未检测</span></td>
    <td><input data-r="id" data-i="${i}" value="r${Date.now().toString().slice(-5)}"></td>
    <td><input data-r="name" data-i="${i}"></td>
    <td><input data-r="group" data-i="${i}"></td>
    <td><select data-r="socks5" data-i="${i}">${opts}</select></td>
    <td><input data-r="web_host" data-i="${i}" style="width:60%"><input type="number" value="80" data-r="web_port" data-i="${i}" style="width:35%"></td>
    <td><input data-r="ssh_host" data-i="${i}" style="width:60%"><input type="number" value="22" data-r="ssh_port" data-i="${i}" style="width:35%"></td>
    <td><input value="root" data-r="ssh_user" data-i="${i}" style="width:45%"><input data-r="ssh_password" data-i="${i}" style="width:52%"></td>
    <td><button class="icon-btn del" onclick="delRow(this)">✕</button></td></tr>`);
}
async function saveConfig(){
  const socks5=[];
  document.querySelectorAll('#socks-body tr').forEach(tr=>{
    const g=k=>tr.querySelector(`[data-s="${k}"]`)?.value||'';
    const en=tr.querySelector(`[data-s="enabled"]`);
    socks5.push({id:g('id'),name:g('name'),host:g('host'),port:+g('port'),username:g('username'),password:g('password')||'__keep__',enabled:en?en.checked:true});
  });
  const routers=[];
  document.querySelectorAll('#routers-body tr').forEach(tr=>{
    const g=k=>tr.querySelector(`[data-r="${k}"]`)?.value||'';
    const en=tr.querySelector(`[data-r="enabled"]`);
    routers.push({id:g('id'),name:g('name'),group:g('group'),socks5:g('socks5'),web_host:g('web_host'),web_port:+g('web_port'),ssh_host:g('ssh_host'),ssh_port:+g('ssh_port'),ssh_user:g('ssh_user'),ssh_password:g('ssh_password')||'__keep__',enabled:en?en.checked:true});
  });
  const r=await api('/api/config',{method:'POST',body:JSON.stringify({socks5,routers})});
  if(r.ok){ await loadConfig(); renderRouters(); refreshStatus(); alert('配置已保存'); }
  else alert('保存失败');
}

checkAuth();
