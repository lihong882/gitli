/* ==================================================================
 * 按键动作桥（后加的补丁，不属于原版）
 *   本机接口：http://127.0.0.1:9899/action?name=悲伤
 *   把鲸鱼娘 exp3 里的表情参数、motion3 里的动作推给桌宠窗口
 *   actions.json 里是「动作名 → 表情文件 / 动作组」和「键位 → 动作名」
 * ================================================================== */
const ACTION_PORT = 9899;
let actionConfig = null, actionServer = null, keyDaemon = null;
const actionExprCache = new Map();

function loadActionConfig() {
  if (actionConfig) return actionConfig;
  let config = { actions: {}, keys: [] };
  try {
    config = JSON.parse(fs.readFileSync(path.join(__dirname, 'actions.json'), 'utf8'));
  } catch (error) {
    console.warn('[actions] 读取 actions.json 失败：', error.message);
  }
  actionConfig = config;
  return config;
}

function exprParams(file) {
  if (actionExprCache.has(file)) return actionExprCache.get(file);
  const data = JSON.parse(fs.readFileSync(file, 'utf8'));
  const params = (data.Parameters || []).map(p => [p.Id, Number(p.Value) || 0, p.Blend || 'Add']);
  actionExprCache.set(file, params);
  return params;
}

function resolveAction(name) {
  const config = loadActionConfig();
  const def = config.actions && config.actions[name];
  if (!def) return null;
  const modelDir = modelRoot || (settings.modelPath ? path.dirname(settings.modelPath) : '');
  const action = { id: name, toggle: def.toggle !== false, motion: def.motion || '', duration: Number(def.duration) || 0, params: [] };
  if (def.expr) {
    try { action.params = action.params.concat(exprParams(path.join(modelDir, def.expr))); }
    catch (error) { console.warn('[actions] 表情文件读取失败：', def.expr, error.message); }
  }
  if (Array.isArray(def.params)) {
    action.params = action.params.concat(def.params.map(p => [p[0], Number(p[1]) || 0, p[2] || 'Add']));
  }
  return action;
}

function startActionBridge() {
  if (actionServer) return;
  try {
    const http = require('node:http');
    actionServer = http.createServer((req, res) => {
      res.setHeader('Access-Control-Allow-Origin', '*');
      try {
        const url = new URL(req.url || '/', 'http://127.0.0.1');
        if (url.pathname === '/reset') { broadcast({ type: 'resetActions' }); res.end('ok'); return; }
        if (url.pathname === '/list') {
          res.setHeader('Content-Type', 'application/json; charset=utf-8');
          res.end(JSON.stringify(Object.keys(loadActionConfig().actions || {})));
          return;
        }
        const name = url.searchParams.get('name') || url.searchParams.get('action') || '';
        const action = resolveAction(name);
        if (!action) { res.statusCode = 404; res.end('unknown action: ' + name); return; }
        broadcast({ type: 'playAction', data: action });
        res.end('ok ' + name);
      } catch (error) { res.statusCode = 500; res.end(String((error && error.message) || error)); }
    });
    actionServer.on('error', error => console.warn('[actions] 本地接口启动失败：', error.message));
    actionServer.listen(ACTION_PORT, '127.0.0.1', () => console.log('[actions] 按键接口已开：http://127.0.0.1:' + ACTION_PORT));
  } catch (error) { console.warn('[actions] 本地接口异常：', error.message); }
  startKeyDaemon();
}

function startKeyDaemon() {
  const config = loadActionConfig();
  if (!config.keyDaemon || keyDaemon) return;
  const script = path.join(__dirname, 'keys-daemon.py');
  if (!fs.existsSync(config.keyDaemon) || !fs.existsSync(script)) { console.warn('[actions] 按键助手缺少文件，跳过'); return; }
  try {
    const { spawn } = require('node:child_process');
    keyDaemon = spawn(config.keyDaemon, [script], { cwd: __dirname, stdio: 'ignore', windowsHide: true });
    keyDaemon.on('error', error => { keyDaemon = null; console.warn('[actions] 按键助手启动失败：', error.message); });
    keyDaemon.on('exit', () => { keyDaemon = null; });
  } catch (error) { keyDaemon = null; }
}

function stopKeyDaemon() {
  try { if (keyDaemon) { keyDaemon.kill(); keyDaemon = null; } } catch {}
}
