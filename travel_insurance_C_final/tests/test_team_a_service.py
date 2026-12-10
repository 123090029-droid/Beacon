"""[A 模块] team_a_service.py 独立单元测试（不依赖 C 的 Streamlit 代码）。

运行方式（在仓库根目录）：
    python3 tests/test_team_a_service.py
    或 python3 -m unittest discover -s tests
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from team_a_service import analyze_trip, chat  # noqa: E402


def make_trip(**overrides):
    """C 表单的演示场景：深圳 → 哈尔滨，飞机，滑雪，预算 100。"""
    trip = {
        "departure": "深圳", "destination": "哈尔滨",
        "start_date": "2027-01-01", "end_date": "2027-01-05",
        "duration": 5, "nights": 4,
        "transport": ["飞机"], "activities": ["滑雪", "城市观光"],
        "budget": 100.0, "description": "",
    }
    trip.update(overrides)
    return trip


class TestAnalyzeTrip(unittest.TestCase):
    def test_demo_trip_full_analysis(self):
        result = analyze_trip(make_trip())
        # 飞机 4 条 + 基础保障 2 条 + 滑雪 1 条 = 7 项风险
        self.assertEqual(len(result["risks"]), 7)
        for key in ("scene", "risk", "insurance_type", "level", "reason"):
            self.assertTrue(all(key in r and r[key] for r in result["risks"]))
        for t in ("航班延误险", "航空意外险", "综合意外险", "旅行医疗险", "滑雪专项险"):
            self.assertIn(t, result["needs"])
        self.assertEqual(result["risk_level"], "需重点关注")  # 滑雪为高风险
        self.assertIn("深圳 → 哈尔滨（5 天）", result["summary"])
        self.assertIn("预算", result["summary"])

    def test_needs_deduped_and_consistent(self):
        """综合意外险由多条规则推出，needs 不得重复。"""
        result = analyze_trip(make_trip())
        self.assertEqual(len(result["needs"]), len(set(result["needs"])))
        self.assertEqual(
            {r["insurance_type"] for r in result["risks"]}, set(result["needs"])
        )

    def test_no_activity_no_sport_policies(self):
        """无活动：只保留基础保障，不推任何运动专项险（不过度推销）。"""
        result = analyze_trip(make_trip(activities=[], budget=0))
        self.assertFalse(
            {"滑雪专项险", "水上运动险", "户外运动险"} & set(result["needs"])
        )
        self.assertIn("综合意外险", result["needs"])
        self.assertNotIn("预算", result["summary"])  # 预算 0 时不提预算
        self.assertEqual(result["risk_level"], "中等")

    def test_water_scene(self):
        result = analyze_trip(
            make_trip(destination="三亚", transport=["飞机"],
                      activities=["潜水", "游泳"], budget=150)
        )
        self.assertIn("水上运动险", result["needs"])
        self.assertNotIn("滑雪专项险", result["needs"])
        self.assertEqual(result["risk_level"], "需重点关注")  # 潜水为高风险

    def test_outdoor_scene_without_flight(self):
        """高铁 + 户外：识别出行方式（不推航班险），户外活动推户外运动险。"""
        result = analyze_trip(
            make_trip(destination="成都", transport=["高铁"],
                      activities=["登山", "徒步", "城市观光"], budget=80)
        )
        self.assertIn("户外运动险", result["needs"])
        self.assertNotIn("航班延误险", result["needs"])
        self.assertNotIn("水上运动险", result["needs"])

    def test_camping_rule(self):
        """C 表单新增的露营活动 → 户外运动险。"""
        result = analyze_trip(make_trip(activities=["露营", "城市观光"]))
        self.assertIn("户外运动险", result["needs"])

    def test_description_hints_merge(self):
        """自然语言补充：描述里写了滑雪、忘了勾选，AI 仍应识别（只增不减）。"""
        result = analyze_trip(
            make_trip(activities=["城市观光"], description="主要去亚布力滑雪，往返乘飞机。")
        )
        self.assertIn("滑雪专项险", result["needs"])

    def test_ts_contract_field_names(self):
        """兼容 React/TS 契约的字段名（departure_date / return_date）。"""
        result = analyze_trip({
            "departure": "深圳", "destination": "哈尔滨",
            "departure_date": "2027-01-01", "return_date": "2027-01-05",
            "duration": 5, "transport": ["飞机"], "activities": ["滑雪"], "budget": 100,
        })
        self.assertEqual(len(result["risks"]), 7)
        reply = chat("保单什么时候生效？", {
            "departure": "深圳", "destination": "哈尔滨",
            "start_date": "2027-01-01", "end_date": "2027-01-05",
        })
        self.assertIn("2027-01-01", reply)

    def test_transport_as_string(self):
        """transport 传字符串（非列表）也不崩溃。"""
        result = analyze_trip(make_trip(transport="飞机"))
        self.assertIn("航班延误险", result["needs"])

    def test_same_city_round_trip(self):
        """往返同城（出发地=目的地）：不崩溃，基础保障仍在。"""
        result = analyze_trip(make_trip(
            departure="深圳", destination="深圳",
            transport=["自驾"], activities=["城市观光"],
        ))
        # 自驾 1 条 + 基础保障 2 条；只推综合意外险和旅行医疗险，无误推
        self.assertEqual(len(result["risks"]), 3)
        self.assertEqual(set(result["needs"]), {"综合意外险", "旅行医疗险"})
        self.assertTrue(result["summary"])

    def test_minimal_day_trip(self):
        """极简行程：1 天、无交通、无活动、无预算 → 仅基础保障，不崩溃。"""
        result = analyze_trip(make_trip(
            departure="深圳", destination="深圳", duration=1,
            transport=[], activities=[], budget=0,
        ))
        self.assertEqual(len(result["risks"]), 2)
        self.assertEqual(result["risk_level"], "中等")
        self.assertNotIn("预算", result["summary"])


class TestChat(unittest.TestCase):
    def test_ski_clause_question(self):
        reply = chat("如果我在滑雪时摔伤，普通意外险能赔吗？")
        self.assertIn("滑雪专项险", reply)
        self.assertIn("保险合同", reply)  # 不承诺赔付

    def test_delay_claim_highlights_automation(self):
        reply = chat("延误了怎么理赔？")
        self.assertIn("自动", reply)

    def test_claims_process_steps(self):
        reply = chat("怎么申请理赔？")
        self.assertIn("理赔中心", reply)
        self.assertIn("发票", reply)

    def test_recommend_with_trip_context(self):
        reply = chat("我需要买什么保险？", make_trip())
        self.assertIn("航班延误险", reply)
        self.assertIn("深圳", reply)

    def test_recommend_without_trip_guides_user(self):
        reply = chat("推荐一下保险")
        self.assertTrue("旅行计划" in reply or "行程" in reply)

    def test_greeting(self):
        self.assertIn("Beacon", chat("你好"))

    def test_fallback_for_irrelevant_question(self):
        reply = chat("今天天气怎么样")
        self.assertIn("还在学习", reply)

    def test_chat_never_crashes_on_empty(self):
        self.assertTrue(chat(""))


if __name__ == "__main__":
    unittest.main(verbosity=2)
