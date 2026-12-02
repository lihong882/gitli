// ---------------- 按键动作层（后加的补丁，不属于原版） ----------------
// 每帧把「已激活的动作」以参数叠加的方式写进模型：
// Cubism 每帧会先把参数复位成默认值，所以这里逐帧叠加才稳定，可以多个道具同时开。
const activeActions = new Map();

function attachActionLayer() {
  const internal = model && model.internalModel;
  if (!internal) return;
  if (typeof internal.on === 'function') internal.on('beforeModelUpdate', applyActiveActions);
  applyActiveActions();
}

function applyActiveActions() {
  const core = model && model.internalModel && model.internalModel.coreModel;
  if (!core || !activeActions.size) return;
  const now = Date.now();
  for (const [id, action] of activeActions) {
    if (action.expires && now > action.expires) { activeActions.delete(id); continue; }
    const params = action.params || [];
    for (let i = 0; i < params.length; i += 1) {
      const [paramId, value, blend] = params[i];
      try {
        if (blend === 'Multiply') core.multiplyParameterValueById(paramId, value);
        else core.addParameterValueById(paramId, value);
      } catch (error) { /* 模型没有这个参数就跳过 */ }
    }
  }
}

function playAction(action) {
  if (!model || !action) return;
  const id = action.id;
  if (activeActions.has(id)) {
    if (action.toggle !== false) { activeActions.delete(id); return; }
  }
  if (action.duration > 0) action.expires = Date.now() + action.duration * 1000;
  activeActions.set(id, action);
  if (action.motion) {
    const groups = Object.keys((model.internalModel && model.internalModel.motionManager && model.internalModel.motionManager.definitions) || {});
    const group = groups.includes(action.motion)
      ? action.motion
      : groups.find(name => new RegExp(action.motion, 'i').test(name));
    if (group) Promise.resolve(model.motion(group)).catch(() => {});
  }
  applyActiveActions();
}

function resetActions() {
  activeActions.clear();
  try { model.internalModel.motionManager.expressionManager.resetExpression(); } catch (error) { /* ignore */ }
  try { model.internalModel.motionManager.stopAllMotions(); } catch (error) { /* ignore */ }
  playMotion('idle');
}
