"""守卫 workflow action 钉版方案与 Source 实际清单一致。

方案文档 docs/WORKFLOW_ACTION_PINNING_PLAN.md 是三仓库 74 处 uses 的钉版依据。
Source 已于 2027-01-02 落地 29 处 commit SHA 钉版（collect-dbip-country-lite 改采集后 2 处；collect-loyalsoldier-geoip-service 新增 2 处）；本测试在 Source CI 中做
全量 SHA 断言：Source 每处 uses 必须钉到目标 SHA 并带版本注释、方案清单
登记该文件与行号、五 action 目标版本/SHA 齐全。新增 workflow 或回退到
可变标签会使本测试失败，提示同步更新方案。上游检查报告只报告不升级
pin，同样做关键 pin 登记断言。
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs" / "WORKFLOW_ACTION_PINNING_PLAN.md"
UPSTREAM = ROOT / "docs" / "UPSTREAM_UPDATE_CHECK_20270102.md"

TARGETS = {
    "actions/checkout": ("v7.0.1", "3d3c42e5aac5ba805825da76410c181273ba90b1"),
    "actions/setup-python": ("v7.1.0", "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"),
    "actions/setup-go": ("v7.1.0", "d8cbb8045d7f43706b9177cceb36c1f91a6644d5"),
    "actions/upload-artifact": ("v7.0.2", "cf430e030ddbb5b0abf93d22962f4752f3646cd9"),
    "actions/download-artifact": ("v8.0.2", "9000827ccba6bdab643e8b6fd33ac0654aef8333"),
}

USES_RE = re.compile(r"uses:\s*([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@([^\s#]+)")


class WorkflowActionPinningPlanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = PLAN.read_text(encoding="utf-8")

    def test_targets_documented(self):
        for action, (version, sha) in TARGETS.items():
            self.assertIn(action, self.plan)
            self.assertIn(version, self.plan)
            self.assertIn(sha, self.plan)
            self.assertRegex(sha, r"^[0-9a-f]{40}$")

    def test_total_count_documented(self):
        self.assertIn("75 处", self.plan)
        self.assertIn("Source 已落地", self.plan)
        self.assertIn("29 处", self.plan)

    def test_source_uses_all_pinned_to_target_sha(self):
        workflows = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
        self.assertTrue(workflows)
        found = 0
        for workflow in workflows:
            for lineno, line in enumerate(
                workflow.read_text(encoding="utf-8").splitlines(), 1
            ):
                match = USES_RE.search(line)
                if not match:
                    continue
                found += 1
                action, ref = match.groups()
                self.assertIn(action, TARGETS, f"未登记 action: {action}")
                version, sha = TARGETS[action]
                self.assertEqual(
                    ref, sha, f"{workflow.name}:{lineno} 未钉目标 SHA: {action}@{ref}"
                )
                self.assertIn(
                    f"# {version}", line, f"{workflow.name}:{lineno} 缺版本注释"
                )
                row = f"| GeoSite-GeoIP-Source | `{workflow.name}` | {lineno} |"
                self.assertIn(row, self.plan, f"方案清单缺行: {row}")
        self.assertEqual(found, 29)  # + loyalsoldier collect workflow 2 uses

    def test_upstream_report_keeps_pins(self):
        report = UPSTREAM.read_text(encoding="utf-8")
        self.assertIn("只报告、不升级 pin", report)
        for pin in (
            "a54b319844636541ebe75d7b0d35cf390cd631a6",  # v2fly
            "5e04faf85910a460da324ac2fae514f890fc7d22",  # ipverse as-ip-blocks
            "5bc9041258ec02e28d4a92d26524bdb3cbb3097f",  # sing rule-set
            "8faf00604aab4e74f42767c5d8a221d75e1c47c6",  # sing rule-set-unstable
        ):
            self.assertIn(pin, report)


if __name__ == "__main__":
    unittest.main()

