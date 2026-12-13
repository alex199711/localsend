from __future__ import annotations

import json
import unittest
from pathlib import Path


class PluginManifestTests(unittest.TestCase):
    def setUp(self):
        self.repo = Path(__file__).resolve().parents[3]
        self.plugin = self.repo / "plugins" / "ez-local-send"

    def test_portable_plugin_manifest(self):
        manifest = json.loads((self.plugin / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "ez-local-send")
        openai = manifest["extensions"]["com.openai"]
        self.assertEqual(openai["onboardingSkill"], "./skills/transfer/SKILL.md")
        self.assertEqual(openai["interface"]["displayName"], "EZ LocalSend")

    def test_stdio_mcp_manifest(self):
        manifest = json.loads((self.plugin / "mcp.json").read_text(encoding="utf-8"))
        server = manifest["mcpServers"]["ez-local-bridge"]
        self.assertEqual(server["type"], "stdio")
        self.assertTrue(server["command"].lower().endswith("python.exe"))
        self.assertEqual(server["args"], ["${PLUGIN_ROOT}/plugin_server.py"])
        self.assertEqual(server["cwd"], "${PLUGIN_ROOT}")
        self.assertIn("EZLB_ROOT", server["env"])

    def test_marketplace_points_to_plugin(self):
        marketplace = json.loads(
            (self.repo / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8")
        )
        item = next(p for p in marketplace["plugins"] if p["name"] == "ez-local-send")
        self.assertEqual(item["source"]["path"], "./plugins/ez-local-send")
        self.assertTrue((self.repo / "plugins" / "ez-local-send" / "plugin.json").is_file())


if __name__ == "__main__":
    unittest.main()
