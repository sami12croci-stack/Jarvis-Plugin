"""Build a ChatGPT plugin ZIP only after the MCP service has a real HTTPS URL."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "plugin_template"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server-url", required=True, help="Real HTTPS URL ending in /mcp")
    parser.add_argument(
        "--output",
        default=str(ROOT / "dist" / "jarvis-ai-chatgpt.zip"),
    )
    args = parser.parse_args()
    server_url = args.server_url.strip().rstrip("/")
    if not re.fullmatch(r"https://[^\s]+/mcp", server_url):
        parser.error("--server-url must be a real HTTPS endpoint ending in /mcp")

    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="jarvis-plugin-") as temp_dir:
        staging = Path(temp_dir) / "jarvis-ai"
        staging.mkdir()
        shutil.copy2(TEMPLATE / "plugin.json", staging / "plugin.json")
        agents = staging / "agents"
        agents.mkdir()
        shutil.copy2(TEMPLATE / "agents-openai.yaml", agents / "openai.yaml")
        shutil.copytree(TEMPLATE / "skills", staging / "skills")
        shutil.copytree(TEMPLATE / "assets", staging / "assets")
        mcp_config = {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
            "mcpServers": {
                "jarvis-ai": {
                    "type": "streamable-http",
                    "url": server_url,
                    "extensions": {
                        "com.openai": {
                            "auth": {"type": "api_key", "headerScheme": "bearer"}
                        }
                    },
                }
            },
        }
        (staging / "mcp.json").write_text(
            json.dumps(mcp_config, indent=2) + "\n", encoding="utf-8"
        )
        if output.exists():
            output.unlink()
        with zipfile.ZipFile(
            output, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for path in sorted(staging.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(staging).as_posix())

    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        assert "plugin.json" in names and "mcp.json" in names
        manifest = json.loads(archive.read("plugin.json"))
        mcp_manifest = json.loads(archive.read("mcp.json"))
        assert manifest["name"] == "jarvis-ai"
        assert mcp_manifest["mcpServers"]["jarvis-ai"]["url"] == server_url
        assert "skills/jarvis-assistant/SKILL.md" in names
    print(f"Created and verified: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
