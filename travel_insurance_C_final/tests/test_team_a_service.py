"""[A Module] Unit tests for team_a_service.py (English UI edition).

Run from the app directory:
    python -m unittest tests.test_team_a_service -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# The rule engine and its scripts are what this suite verifies; the LLM path
# has its own live verification. Force rules-only for deterministic tests.
os.environ["BEACON_DISABLE_LLM"] = "1"

from team_a_service import analyze_trip, chat  # noqa: E402


def make_trip(**overrides):
    """The demo scenario: Shenzhen -> Harbin, by air, skiing, budget 100."""
    trip = {
        "departure": "Shenzhen", "destination": "Harbin",
        "start_date": "2027-01-01", "end_date": "2027-01-05",
        "duration": 5, "nights": 4,
        "transport": ["Flight"], "activities": ["Skiing", "City Sightseeing"],
        "budget": 100.0, "description": "",
    }
    trip.update(overrides)
    return trip


class TestAnalyzeTrip(unittest.TestCase):
    def test_demo_trip_full_analysis(self):
        result = analyze_trip(make_trip())
        # Flight 4 + base 2 + skiing 1 = 7 risks
        self.assertEqual(len(result["risks"]), 7)
        for key in ("scene", "risk", "insurance_type", "level", "reason"):
            self.assertTrue(all(key in r and r[key] for r in result["risks"]))
        for t in ("Flight Delay Insurance", "Aviation Accident Insurance",
                  "General Accident Insurance", "Travel Medical Insurance", "Ski Insurance"):
            self.assertIn(t, result["needs"])
        self.assertEqual(result["risk_level"], "Attention required")  # skiing is High
        self.assertIn("Shenzhen to Harbin, 5 days", result["summary"])
        self.assertIn("budget", result["summary"])

    def test_needs_deduped_and_consistent(self):
        """General Accident Insurance is produced by several rules; needs must be unique."""
        result = analyze_trip(make_trip())
        self.assertEqual(len(result["needs"]), len(set(result["needs"])))
        self.assertEqual(
            {r["insurance_type"] for r in result["risks"]}, set(result["needs"])
        )

    def test_no_activity_no_sport_policies(self):
        """No activities: base protection only — never oversell specialty products."""
        result = analyze_trip(make_trip(activities=[], budget=0))
        self.assertFalse(
            {"Ski Insurance", "Water Sports Insurance", "Outdoor Sports Insurance"}
            & set(result["needs"])
        )
        self.assertIn("General Accident Insurance", result["needs"])
        self.assertNotIn("budget", result["summary"])  # no budget talk when budget is 0
        self.assertEqual(result["risk_level"], "Moderate")

    def test_water_scene(self):
        result = analyze_trip(
            make_trip(destination="Sanya", transport=["Flight"],
                      activities=["Diving", "Swimming"], budget=150)
        )
        self.assertIn("Water Sports Insurance", result["needs"])
        self.assertNotIn("Ski Insurance", result["needs"])
        self.assertEqual(result["risk_level"], "Attention required")  # diving is High

    def test_outdoor_scene_without_flight(self):
        """Rail + outdoor: transport-aware (no flight products), outdoor sports covered."""
        result = analyze_trip(
            make_trip(destination="Chengdu", transport=["High-Speed Rail"],
                      activities=["Mountain Climbing", "Hiking", "City Sightseeing"], budget=80)
        )
        self.assertIn("Outdoor Sports Insurance", result["needs"])
        self.assertNotIn("Flight Delay Insurance", result["needs"])
        self.assertNotIn("Water Sports Insurance", result["needs"])

    def test_camping_rule(self):
        result = analyze_trip(make_trip(activities=["Camping", "City Sightseeing"]))
        self.assertIn("Outdoor Sports Insurance", result["needs"])

    def test_description_hints_merge(self):
        """Free-text hints: 'skiing at Yabuli' in notes catches a missed checkbox."""
        result = analyze_trip(
            make_trip(activities=["City Sightseeing"],
                      description="Mainly skiing at Yabuli; round trip by air.")
        )
        self.assertIn("Ski Insurance", result["needs"])

    def test_description_hints_chinese(self):
        """Chinese free-text hints still work (bilingual matching)."""
        result = analyze_trip(make_trip(activities=["City Sightseeing"],
                                        description="主要去亚布力滑雪，往返乘飞机。"))
        self.assertIn("Ski Insurance", result["needs"])

    def test_ts_contract_field_names(self):
        """Accepts React-era field names (departure_date / return_date)."""
        result = analyze_trip({
            "departure": "Shenzhen", "destination": "Harbin",
            "departure_date": "2027-01-01", "return_date": "2027-01-05",
            "duration": 5, "transport": ["Flight"], "activities": ["Skiing"], "budget": 100,
        })
        self.assertEqual(len(result["risks"]), 7)
        reply = chat("When does my policy start?", {
            "departure": "Shenzhen", "destination": "Harbin",
            "start_date": "2027-01-01", "end_date": "2027-01-05",
        })
        self.assertIn("2027-01-01", reply)

    def test_transport_as_string(self):
        """A bare string transport value must not crash."""
        result = analyze_trip(make_trip(transport="Flight"))
        self.assertIn("Flight Delay Insurance", result["needs"])

    def test_same_city_round_trip(self):
        """Same-city round trip: no crash, base protection present."""
        result = analyze_trip(make_trip(
            departure="Shenzhen", destination="Shenzhen",
            transport=["Self-Drive"], activities=["City Sightseeing"],
        ))
        # Self-drive 1 + base 2
        self.assertEqual(len(result["risks"]), 3)
        self.assertEqual(set(result["needs"]), {"General Accident Insurance", "Travel Medical Insurance"})
        self.assertTrue(result["summary"])

    def test_minimal_day_trip(self):
        """Minimal trip: 1 day, no transport, no activity, no budget -> base only."""
        result = analyze_trip(make_trip(
            departure="Shenzhen", destination="Shenzhen", duration=1,
            transport=[], activities=[], budget=0,
        ))
        self.assertEqual(len(result["risks"]), 2)
        self.assertEqual(result["risk_level"], "Moderate")
        self.assertNotIn("budget", result["summary"])


class TestChat(unittest.TestCase):
    def test_ski_clause_question(self):
        reply = chat("If I get hurt skiing, does general accident insurance pay?")
        self.assertIn("Ski Insurance", reply)
        self.assertIn("policy wording", reply)  # never promises payout

    def test_delay_claim_highlights_automation(self):
        reply = chat("How do I claim a flight delay?")
        self.assertIn("automatic", reply)

    def test_claims_process_steps(self):
        reply = chat("How do I file a claim?")
        self.assertIn("Claims Center", reply)
        self.assertIn("invoices", reply)

    def test_recommend_with_trip_context(self):
        reply = chat("What insurance do I need?", make_trip())
        self.assertIn("Flight Delay Insurance", reply)
        self.assertIn("Shenzhen", reply)

    def test_recommend_without_trip_guides_user(self):
        reply = chat("Recommend some insurance")
        self.assertTrue("trip plan" in reply or "trip" in reply)

    def test_greeting(self):
        self.assertIn("Beacon", chat("hello"))

    def test_fallback_for_irrelevant_question(self):
        reply = chat("What's the weather today")
        self.assertIn("still learning", reply)

    def test_compare_uses_b_catalog(self):
        reply = chat("Compare ski insurance products")
        self.assertIn("Ski Accident Basic", reply)  # live data from B's catalog

    def test_chat_never_crashes_on_empty(self):
        self.assertTrue(chat(""))


class TestLLMFallback(unittest.TestCase):
    """Hybrid architecture: the demo must never break because of the LLM."""

    def test_no_api_key_uses_rules(self):
        # No key in the environment -> chat() must answer via the rule base.
        import os
        saved = {k: os.environ.pop(k, None) for k in
                 ("ZHIPUAI_API_KEY", "GLM_API_KEY", "OPENAI_COMPATIBLE_API_KEY")}
        try:
            reply = chat("If I get hurt skiing, does general accident insurance pay?")
            self.assertIn("Ski Insurance", reply)  # deterministic rule-based answer
        finally:
            for k, v in saved.items():
                if v is not None:
                    os.environ[k] = v

    def test_broken_api_key_degrades_to_rules(self):
        # A key that can't authenticate / unreachable endpoint -> instant fallback,
        # no exception escapes chat() and the answer is still the rule-based one.
        import os
        saved = {k: os.environ.pop(k, None) for k in
                 ("ZHIPUAI_API_KEY", "GLM_API_KEY", "OPENAI_COMPATIBLE_API_KEY")}
        os.environ["ZHIPUAI_API_KEY"] = "invalid-key-for-fallback-test"
        os.environ["GLM_TIMEOUT_SEC"] = "2"
        os.environ["GLM_BASE_URL"] = "http://127.0.0.1:9"  # unroutable port
        try:
            reply = chat("How do I claim a flight delay?")
            self.assertIn("automatic", reply)  # still the rule-based answer
        finally:
            for k, v in saved.items():
                if v is not None:
                    os.environ[k] = v
                else:
                    os.environ.pop(k, None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
