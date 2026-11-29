import json
from pathlib import Path
import unittest
from urllib.parse import parse_qs, urlsplit
import re

ROOT = Path(__file__).resolve().parents[1]


class ExtensionTests(unittest.TestCase):
    def test_scoped_pinned_service(self):
        manifest = json.loads((ROOT / "qwen-extension.json").read_text())
        self.assertEqual(manifest["name"], "wan")
        self.assertEqual(manifest["version"], "0.1.0")
        self.assertEqual(set(manifest["mcpServers"]), {"wan"})
        mcp = manifest["mcpServers"]["wan"]
        self.assertEqual(mcp["command"], "uvx")
        self.assertEqual(mcp["args"], ["mcp-wan==2026.11.28.0"])
        self.assertEqual(mcp["env"], {"ACEDATACLOUD_API_TOKEN": "${ACEDATACLOUD_WAN_TOKEN}"})
        self.assertEqual(len(set(mcp["includeTools"])), 7)
        self.assertIn("wan_get_task", mcp["includeTools"])
        self.assertTrue(all(tool.startswith("wan_") for tool in mcp["includeTools"]))

    def test_guides_and_referral_sources(self):
        self.assertTrue((ROOT / "assets/icon.png").read_bytes().startswith(b"\x89PNG"))
        documents = ("README.md", "readme/README_zh_Hans.md", "QWEN.md", "commands/first-use.md")
        for path in documents:
            text = (ROOT / path).read_text()
            source = "github" if "README" in path else "qwen-code"
            urls = re.findall(r"\]\((https://platform[.]acedata[.]cloud/[^)]+)\)", text)
            self.assertTrue(urls)
            for url in urls:
                self.assertEqual(parse_qs(urlsplit(url).query), {
                    "utm_source": [source], "utm_medium": ["referral"], "utm_campaign": ["evergreen"],
                })
