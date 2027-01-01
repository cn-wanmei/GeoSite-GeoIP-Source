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
        for token in ("1,987", "pending **45**" if "pending **45**" in readme else "pending 45",
                      "190,553", "public_export=false", "review"):
            self.assertIn(token, readme)
        self.assertNotIn("GEBSITE", readme)

    def test_license_mit_scope(self):
        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", lic)
        self.assertIn("cn-wanmei", lic)
        self.assertIn("does not relicense", lic)


if __name__ == "__main__":
    unittest.main()
