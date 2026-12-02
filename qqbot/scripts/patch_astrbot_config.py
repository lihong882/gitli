"""Patch AstrBot's generated config with the OneBot v11 platform and a DeepSeek provider.

Run this after AstrBot has generated data/cmd_config.json once.

Usage:
    python patch_astrbot_config.py <path-to-cmd_config.json> <onebot-token> <deepseek-key>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

PLATFORM_ID = "snowluma"
SOURCE_ID = "deepseek_src"
PROVIDER_ID = "deepseek-chat"


def main() -> int:
    """Apply the platform and provider entries to the given config file.

    Args:
        argv[1]: Path to data/cmd_config.json.
        argv[2]: Access token shared with SnowLuma's reverse WebSocket client.
        argv[3]: DeepSeek API key.

    Returns:
        Process exit code.
    """
    if len(sys.argv) < 4:
        print(__doc__)
        return 2

    config_path = Path(sys.argv[1])
    token = sys.argv[2]
    api_key = sys.argv[3]

    cfg = json.loads(config_path.read_text(encoding="utf-8-sig"))

    # --- OneBot v11 (aiocqhttp) reverse WebSocket server ---
    platforms = [p for p in cfg.get("platform") or [] if p.get("type") != "aiocqhttp"]
    platforms.append(
        {
            "id": PLATFORM_ID,
            "type": "aiocqhttp",
            "enable": True,
            "ws_reverse_host": "0.0.0.0",
            "ws_reverse_port": 6199,
            "ws_reverse_token": token,
        }
    )
    cfg["platform"] = platforms

    # --- DeepSeek provider source + model entry ---
    sources = [s for s in cfg.get("provider_sources") or [] if s.get("id") != SOURCE_ID]
    sources.append(
        {
            "id": SOURCE_ID,
            "provider": "deepseek",
            "type": "openai_chat_completion",
            "provider_type": "chat_completion",
            "enable": True,
            "key": [api_key],
            "api_base": "https://api.deepseek.com/v1",
            "timeout": 120,
            "proxy": "",
            "custom_headers": {},
        }
    )
    cfg["provider_sources"] = sources

    providers = [p for p in cfg.get("provider") or [] if p.get("id") != PROVIDER_ID]
    providers.append(
        {
            "id": PROVIDER_ID,
            "provider_source_id": SOURCE_ID,
            "model": "deepseek-chat",
            "modalities": [],
            "custom_extra_body": {},
            "enable": True,
        }
    )
    cfg["provider"] = providers

    # Answer every private message; in groups only on @mention or wake prefix.
    settings = cfg.setdefault("provider_settings", {})
    settings.setdefault("provider_pool", ["*"])
    settings.setdefault("wake_prefix", "")

    config_path.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"patched {config_path}")
    print(f"platforms={[p.get('id') for p in cfg['platform']]}")
    print(f"providers={[p.get('id') for p in cfg['provider']]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
