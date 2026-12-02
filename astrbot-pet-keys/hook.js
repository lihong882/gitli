/* ------------------------------------------------------------------
 * 桌宠动作层（运行时注入，不改程序文件）
 *
 * 关键点：这个 Live2D 运行时不回滚参数（值会一直留着），所以不能"每帧累加"，
 * 改成：
 *   - 第一次用到某个参数时，记下它当时的默认值
 *   - 每帧按「默认值 + 所有激活动作的偏移」写入绝对值（幂等，可叠加多个道具）
 *   - 动作收回时，把参数写回默认值
 * ------------------------------------------------------------------ */
(() => {
  if (window.__whaleHookInstalled) return;
  window.__whaleHookInstalled = true;

  const acts = new Map();        // 动作名 -> { params, expires }
  const defaults = new Map();    // 参数 id -> 默认值
  const written = new Set();     // 本层写过的参数

  window.__whaleActs = acts;
  window.__whaleModel = null;

  const core = () => {
    const m = window.__whaleModel;
    return (m && m.internalModel && m.internalModel.coreModel) || null;
  };

  const apply = () => {
    const c = core();
    if (!c) return;
    const now = Date.now();
    const want = new Map();      // 参数 id -> { add, mul }
    for (const [id, a] of acts) {
      if (a.expires && now > a.expires) { acts.delete(id); continue; }
      for (const p of a.params || []) {
        const cur = want.get(p[0]) || { add: 0, mul: 1 };
        if (p[2] === 'Multiply') cur.mul *= p[1];
        else cur.add += p[1];
        want.set(p[0], cur);
      }
    }
    for (const [pid, v] of want) {
      if (!defaults.has(pid)) {
        try { defaults.set(pid, c.getParameterValueById(pid)); } catch (e) { defaults.set(pid, 0); }
      }
      try { c.setParameterValueById(pid, defaults.get(pid) * v.mul + v.add); } catch (e) { /* 没这个参数 */ }
      written.add(pid);
    }
    for (const pid of Array.from(written)) {
      if (want.has(pid)) continue;
      try { c.setParameterValueById(pid, defaults.get(pid)); } catch (e) { /* ignore */ }
      written.delete(pid);
    }
  };

  const attach = (model) => {
    if (!model || !model.internalModel) return;
    window.__whaleModel = model;
    try {
      if (!model.__whaleHooked) {
        model.__whaleHooked = true;
        model.internalModel.on('beforeModelUpdate', apply);
      }
    } catch (e) { /* ignore */ }
    apply();
  };

  const wrapFrom = () => {
    const L = window.PIXI && window.PIXI.live2d && window.PIXI.live2d.Live2DModel;
    if (!L) return false;
    if (!L.__whaleWrapped) {
      L.__whaleWrapped = true;
      const orig = L.from;
      L.from = async function (...args) {
        const model = await orig.apply(this, args);
        try { attach(model); } catch (e) { /* ignore */ }
        return model;
      };
    }
    return true;
  };
  const timer = setInterval(() => { if (wrapFrom()) clearInterval(timer); }, 25);

  window.__whaleMotion = (group) => {
    const m = window.__whaleModel;
    if (!m) return false;
    let groups = [];
    try { groups = Object.keys(m.internalModel.motionManager.definitions || {}); } catch (e) { return false; }
    const g = groups.includes(group) ? group : groups.find(name => new RegExp(group, 'i').test(name));
    if (!g) return false;
    Promise.resolve(m.motion(g)).catch(() => {});
    return true;
  };

  window.__whaleAction = (name, params, toggle, motion, duration) => {
    if (acts.has(name) && toggle) {
      acts.delete(name);
      apply();
      return 'off';
    }
    const a = { params: params || [] };
    if (duration > 0) a.expires = Date.now() + duration * 1000;
    acts.set(name, a);
    if (motion) window.__whaleMotion(motion);
    apply();
    return 'on';
  };

  window.__whaleReset = () => {
    acts.clear();
    apply();
    const m = window.__whaleModel;
    try { m.internalModel.motionManager.expressionManager.resetExpression(); } catch (e) { /* ignore */ }
    try { m.internalModel.motionManager.stopAllMotions(); } catch (e) { /* ignore */ }
    try { window.__whaleMotion('idle'); } catch (e) { /* ignore */ }
    return true;
  };

  window.__whaleStatus = () => {
    const m = window.__whaleModel;
    let groups = [];
    try { groups = Object.keys(m.internalModel.motionManager.definitions || {}); } catch (e) { /* ignore */ }
    return { ready: Boolean(m), active: Array.from(acts.keys()), groups,
             written: Array.from(written) };
  };
})();
