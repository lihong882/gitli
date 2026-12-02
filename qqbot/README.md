# QQ 机器人部署（SnowLuma + AstrBot）

本机已部署完成：**SnowLuma** 负责把 QQ 客户端桥接成 OneBot v11 协议，**AstrBot** 负责接大模型与插件。

```
QQ 客户端 (NTQQ 9.9.31)
   │  hook 注入
SnowLuma (Node 24.22.1，端口 5099 / 3000 / 3001)
   │  反向 WebSocket  ws://127.0.0.1:6199/ws
AstrBot (Python 3.12.16，端口 6185 / 6199)
   │  OpenAI 兼容接口
DeepSeek  (deepseek-chat)
```

## 当前状态

| 项目 | 值 |
| --- | --- |
| 接入 QQ | **480367845**（昵称：青春少年） |
| SnowLuma WebUI | http://127.0.0.1:5099 ｜ 账号 `admin` ｜ 密码 `SnowLuma-480367845-Admin#7` |
| AstrBot 面板 | http://127.0.0.1:6185 ｜ 账号 `astrbot` ｜ 密码 `AstrBot-480367845-Admin#7` |
| 大模型 | DeepSeek `deepseek-chat`（Key 已写入 `AstrBot/data/cmd_config.json`） |
| OneBot 反向 WS | AstrBot 监听 `0.0.0.0:6199`，SnowLuma 主动连过去，Token `2a63576e919bdbe8ab011a3c080fb6ec` |
| OneBot HTTP / WS（SnowLuma 自身） | `127.0.0.1:3000` / `127.0.0.1:3001`（仅本机，Token 见 `SnowLuma/config/onebot_480367845.json`） |

## 目录结构

```
qqbot\
├─ SnowLuma\            协议端（内置 node.exe），config\ 下是账号与 OneBot 配置
├─ AstrBot\             机器人框架（源码 + .venv 虚拟环境）
│   └─ data\            cmd_config.json、数据库、插件、日志
├─ runtime\python\      Python 3.12.16（便携版，仅本部署使用）
├─ scripts\
│   ├─ start-bot.ps1    一键启动
│   ├─ stop-bot.ps1     一键停止
│   └─ patch_astrbot_config.py  重写 AstrBot 平台/模型配置
└─ logs\                两个程序的 stdout/stderr 日志
```

## 日常启停

```powershell
# 启动（先确保 QQ 已登录；脚本会自动拉起 SnowLuma 与 AstrBot）
powershell -ExecutionPolicy Bypass -File .\scripts\start-bot.ps1

# 停止
powershell -ExecutionPolicy Bypass -File .\scripts\stop-bot.ps1
```

启动后确认连接：

```powershell
# 看 AstrBot 是否已连上协议端，日志里应出现「aiocqhttp(OneBot v11) 适配器已连接」
Get-Content .\logs\astrbot.out.log -Encoding UTF8 -Tail 20
```

> 日志是 UTF-8 编码，用 `-Encoding UTF8` 读才不会出现乱码。

SnowLuma 端到端确认：打开 http://127.0.0.1:5099 → 「进程」页应显示 QQ 进程 `online`（injected / connected / loggedIn 全为 true），
「连接」页的 `astrbot` 适配器应显示 **已连接**。

实测：执行 `stop-bot.ps1` 再 `start-bot.ps1` 后，SnowLuma 会自动重新注入正在运行的 QQ（进程行 method 显示 `reconnect`），
AstrBot 5 秒内自动重连，无需手动操作。

## 聊天规则

- **私聊**：任何消息都会触发回复。
- **群聊**：默认需要 @机器人 或使用唤醒前缀（`wake_prefix`，当前为空，即仅 @ 生效）。
- 在 AstrBot 面板「配置」里可改 `provider_settings.wake_prefix`、人格、插件、群白名单等。

## 换 QQ 号 / 换账号

1. 在 QQ 客户端里退出当前账号，登录新账号（扫码）。
2. SnowLuma 会自动发现新登录的 UIN 并生成 `SnowLuma\config\onebot_<新UIN>.json`。
3. 打开该文件，在 `networks.wsClients` 里加入（或复制现有条目）：

   ```json
   {
     "name": "astrbot",
     "enabled": true,
     "url": "ws://127.0.0.1:6199/ws",
     "role": "Universal",
     "accessToken": "2a63576e919bdbe8ab011a3c080fb6ec",
     "messageFormat": "array",
     "reportSelfMessage": false,
     "reconnectIntervalMs": 5000
   }
   ```

   更省事的做法：在 SnowLuma WebUI 的「连接 / 反向 WebSocket」里添加同样的地址和 Token，保存后热重载。
4. AstrBot 侧无需修改（aiocqhttp 适配器不绑定 UIN）。

## 常见问题

**1. SnowLuma 里看不到 QQ 进程，或 load 报 `COMPONENT_LOAD_FAILED`**
- 确认 QQ 与 SnowLuma 由**同一个 Windows 用户**运行，且权限级别一致。
- 本机曾遇到被解压到工作区的 `node.exe` 带 Low 完整性标签，导致注入失败；已用
  `icacls <目录> /setintegritylevel Medium /T` 修复。若以后重新解压发行包，需要再执行一次。
- 手动兜底：SnowLuma WebUI「进程」页点 **Load** 手动注入。

**2. QQ 升级后 hook 失效**
SnowLuma 的 native hook 与 QQ 版本对齐。QQ 自动升级到新版本后若注入失败，去
[SnowLuma Releases](https://github.com/SnowLuma/SnowLuma/releases) 下新的 `win-x64` 包替换 `SnowLuma\` 目录（保留 `config\`），再执行一次上面的 `icacls` 命令。

**3. 新装的 Python 扩展首次导入被拦截（`应用程序控制策略已阻止此文件`）**
本机同时装了 McAfee、腾讯电脑管家、Windows Defender，新写入的 `.pyd`/`.dll` 首次加载会被临时拦截，重试一次即可通过。升级依赖后如果 AstrBot 起不来，先看 `logs\astrbot.err.log` 最后一行，把启动再跑一两次通常就能过。

**4. pip 卡住不动**
本机 pip 默认缓存（约 1 GB）会让安装卡死，装依赖时必须加 `--no-cache-dir`，并跳过构建隔离：

```powershell
.\AstrBot\.venv\Scripts\python.exe -m pip install -r .\AstrBot\requirements.txt `
  -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir --no-build-isolation
```

**5. 端口占用**
`5099` SnowLuma 面板、`3000/3001` OneBot HTTP/WS、`6185` AstrBot 面板、`6199` 反向 WS。
冲突时改 `SnowLuma\config\runtime.json` 的 `webuiPort` 或 `onebot_<uin>.json` 里的端口，AstrBot 侧改 `data\cmd_config.json` 的 `platform[].ws_reverse_port` 与 `dashboard.port`。

**6. 安全提醒**
两个面板默认只监听本机；AstrBot 面板当前监听 `0.0.0.0`（局域网可访问），如需收紧把
`data\cmd_config.json` 里 `dashboard.host` 改成 `127.0.0.1`。不要把 5099 / 3000 / 3001 / 6185 暴露到公网——它们能完全控制这个 QQ。

## 本次部署用到的镜像

- 依赖安装：清华 PyPI 镜像 `https://pypi.tuna.tsinghua.edu.cn/simple`（已写入 `%APPDATA%\pip\pip.ini`）
- GitHub 发行包 / Python 便携包：`https://gh-proxy.com/` 反代
- Python 3.12.16：python-build-standalone（GitHub Release，经 gh-proxy 下载）
- 预编译 WebUI：`AstrBot-v4.29.3-dashboard.zip`（Release 资源，经 gh-proxy 下载）
