import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from catalog import PRODUCTS, CATEGORIES
from rules import RULES
from recommender import recommend, all_scores
from explain import render_report, to_json
from user_profile import UserProfile


def ids(recs, cat):
    return [s.product["id"] for s in recs[cat]]


def every_id(recs):
    return {s.product["id"] for items in recs.values() for s in items}


class TestCatalogAndRules(unittest.TestCase):
    def test_catalog_valid(self):
        self.assertEqual(len({p["id"] for p in PRODUCTS}), len(PRODUCTS))
        for p in PRODUCTS:
            self.assertIn(p["category"], CATEGORIES)

    def test_every_rule_feature_exists(self):
        features = set().union(*(p["features"] for p in PRODUCTS))
        for r in RULES:
            self.assertIn(r.feature, features, r.key)

    def test_rule_keys_unique(self):
        self.assertEqual(len({r.key for r in RULES}), len(RULES))


class TestRecommendations(unittest.TestCase):
    def test_default_adult_gets_essentials(self):
        recs = recommend(UserProfile())
        self.assertTrue(recs["toothpaste"])
        self.assertTrue(recs["toothbrush"])
        self.assertNotIn("tp_kids", ids(recs, "toothpaste"))

    def test_sensitivity(self):
        recs = recommend(UserProfile(sensitivity=True, whitening_wish=True))
        self.assertEqual(ids(recs, "toothpaste")[0], "tp_sensitive")
        self.assertNotIn("tp_white", ids(recs, "toothpaste"))
        self.assertNotIn("tb_medium", ids(recs, "toothbrush"))

    def test_whitening_without_sensitivity(self):
        recs = recommend(UserProfile(whitening_wish=True))
        self.assertIn("tp_white", ids(recs, "toothpaste"))

    def test_under6_safety(self):
        recs = recommend(UserProfile(age_group="under6", caries_risk="high"))
        self.assertEqual(ids(recs, "toothpaste"), ["tp_kids"])
        chosen = every_id(recs)
        for unsafe in ["tp_high_f", "mw_alcohol", "mw_chx", "mw_f", "ex_xylitol"]:
            self.assertNotIn(unsafe, chosen)

    def test_orthodontic(self):
        recs = recommend(UserProfile(orthodontic=True))
        self.assertEqual(ids(recs, "toothbrush")[0], "tb_ortho")
        self.assertIn("ex_wax", ids(recs, "extra"))
        self.assertIn("id_superfloss", ids(recs, "interdental"))

    def test_dry_mouth_avoids_alcohol(self):
        recs = recommend(UserProfile(dry_mouth=True, bad_breath=True))
        self.assertNotIn("mw_alcohol", ids(recs, "mouthwash"))
        self.assertEqual(ids(recs, "toothpaste")[0], "tp_dry")

    def test_chlorhexidine_only_for_periodontitis(self):
        self.assertNotIn("mw_chx", every_id(recommend(UserProfile(gum_issue="bleeding"))))
        scores = {s.product["id"]: s.score for s in all_scores(UserProfile(gum_issue="periodontitis"))}
        self.assertGreater(scores["mw_chx"], 0)

    def test_denture_and_wax_only_when_needed(self):
        chosen = every_id(recommend(UserProfile()))
        self.assertNotIn("ex_denture", chosen)
        self.assertNotIn("ex_wax", chosen)
        self.assertIn("ex_denture", every_id(recommend(UserProfile(age_group="senior", denture=True))))

    def test_wide_vs_tight_gaps(self):
        self.assertEqual(ids(recommend(UserProfile(interdental_gap="wide")), "interdental")[0], "id_brush")
        tight = ids(recommend(UserProfile(interdental_gap="tight")), "interdental")
        self.assertNotIn("id_brush", tight)
        self.assertTrue(tight[0].startswith("id_floss"))

    def test_score_equals_sum_of_contributions(self):
        for s in all_scores(UserProfile(sensitivity=True, gum_issue="periodontitis", orthodontic=True)):
            self.assertAlmostEqual(s.score, sum(c.weight for c in s.contributions))

    def test_invalid_profile(self):
        with self.assertRaises(ValueError):
            UserProfile(age_group="baby")


class TestExplain(unittest.TestCase):
    def test_report_and_json(self):
        p = UserProfile(sensitivity=True, gum_issue="bleeding")
        recs = recommend(p)
        text = render_report(p, recs)
        self.assertIn("시린이", text)
        self.assertIn("참고용", text)
        data = to_json(p, recs)
        self.assertTrue(data["recommendations"]["toothpaste"][0]["reasons"])


if __name__ == "__main__":
    unittest.main()
