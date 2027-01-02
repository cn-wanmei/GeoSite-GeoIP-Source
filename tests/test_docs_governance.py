"""文档治理一致性守卫（2027-01-02）：README 当前状态与实测真值一致。

只断言公开摘要口径（计数/状态/底线），不含任何 mapping 明细。
真值变更时须同步更新 README 当前状态段与本测试。
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class DocsGovernanceTest(unittest.TestCase):
    def test_readme_current_status(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("当前状态（2027-01-02，单一事实源）", readme)
        for token in ("2,005", "pending **30**" if "pending **30**" in readme else "pending 30",
                      "185,655", "public_export=false", "review"):
            self.assertIn(token, readme)
        self.assertNotIn("GEBSITE", readme)

    def test_license_mit_scope(self):
        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", lic)
        self.assertIn("cn-wanmei", lic)
        self.assertIn("does not relicense", lic)

    def test_readme_modern_skeleton(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for token in ("actions/workflows/validate-manifest.yml/badge.svg",
                      "## 特性", "## 快速开始", "## 目录结构",
                      "## 数据来源与许可证", "## License",
                      "docs/archive/CI_FAILURE_AUDIT.md"):
            self.assertIn(token, readme)

    def test_log_archive_and_audit_location(self):
        log = (ROOT / "DEVELOPMENT_LOG.md").read_text(encoding="utf-8")
        self.assertIn("docs/archive/development-log/2026-12-31.md", log)
        self.assertIn("docs/archive/development-log/2027-01-01.md", log)
        for rel in ("docs/archive/development-log/2026-12-31.md",
                    "docs/archive/development-log/2027-01-01.md",
                    "docs/archive/CI_FAILURE_AUDIT.md"):
            self.assertTrue((ROOT / rel).is_file(), rel)
        self.assertFalse((ROOT / "CI_FAILURE_AUDIT.md").exists())

    def test_public_review_stock_register(self):
        # Claude review fix A (2027-01-02): sing SRS legacy stock in the
        # public tree is registered (count/location/license), not deleted
        # and not silently drifting. Count changes must update the register.
        reg = (ROOT / "docs/PUBLIC_REVIEW_STOCK_REGISTER.md").read_text(
            encoding="utf-8")
        for token in ("4,064", "license_status=review",
                      "public_distribution_allowed=false",
                      "sources/geosite/sagernet/sing-geosite/rule-set/",
                      "sources/geosite/sagernet/sing-geosite/rule-set-unstable/"):
            self.assertIn(token, reg)
        for branch in ("rule-set", "rule-set-unstable"):
            srs = list((ROOT / "sources/geosite/sagernet/sing-geosite"
                        / branch).glob("*.srs"))
            self.assertEqual(len(srs), 2032, branch)


if __name__ == "__main__":
    unittest.main()
