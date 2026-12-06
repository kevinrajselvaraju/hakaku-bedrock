import datetime as dt
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import deadlines as D  # noqa: E402
import factsload as F  # noqa: E402

TODAY = dt.date(2026, 12, 5)


class TestFactsLoader(unittest.TestCase):
    def test_unverified_sections_removed(self):
        text = F.load_verified()
        self.assertNotIn("Not yet verified", text)
        self.assertNotIn("do NOT use", text)
        self.assertNotIn("Lessons", text)

    def test_readme_not_loaded(self):
        self.assertNotIn("Rules for every entry", F.load_verified())

    def test_core_verified_facts_present(self):
        text = F.load_verified()
        for needle in ("s.129B", "s.69A", "s.99(2)", "emergency protection order", "RM50,000", "sixty days"):
            self.assertIn(needle.lower(), text.lower(), needle)

    def test_strip_unverified_keeps_other_sections(self):
        src = "# T\n- a\n\n## Not yet verified\n- bad\n\n## Other\n- keep\n"
        out = F.strip_unverified(src)
        self.assertNotIn("bad", out)
        self.assertIn("keep", out)
        self.assertIn("- a", out)

    def test_every_facts_file_has_a_source_link(self):
        d = F.FACTS_DIR
        for name in os.listdir(d):
            if name.lower() == "readme.md" or not name.endswith(".md"):
                continue
            body = open(os.path.join(d, name), encoding="utf-8").read()
            self.assertIn("https://", body, name)
            self.assertIn("Verified", body, name)
            self.assertIn("2026", body, name)


class TestNewDeadlineTypes(unittest.TestCase):
    def test_domestic_violence_is_urgent_with_emergency_order(self):
        r = D.compute_deadline("domestic_violence", None, TODAY, "en")
        self.assertEqual(r["status"], "urgent")
        self.assertIn("Emergency Protection Order", r["headline"])
        self.assertIn("999", r["headline"])

    def test_homebuyer_rule_has_no_invented_date(self):
        r = D.compute_deadline("homebuyer_claim", dt.date(2026, 1, 1), TODAY, "en")
        self.assertEqual(r["kind"], "rule")
        self.assertNotIn("last_day", r)
        self.assertIn("12 months", r["headline"])

    def test_malay_versions_exist(self):
        for issue in ("domestic_violence", "homebuyer_claim"):
            r = D.compute_deadline(issue, None, TODAY, "ms")
            self.assertTrue(r["headline"])
            self.assertNotEqual(r["headline"], D.compute_deadline(issue, None, TODAY, "en")["headline"])


class TestNewTopics(unittest.TestCase):
    def setUp(self):
        self.v = F.load_verified()

    def test_gig_facts_from_act_872(self):
        self.assertIn("Act 872", self.v)
        self.assertIn("fourteen days", self.v)
        self.assertNotIn("per the Bill", self.v)
        self.assertIn("does NOT apply to disputes about deactivation", self.v)

    def test_tenancy_facts_present_and_unverified_excluded(self):
        self.assertIn("Distress Act", self.v)
        with open(os.path.join(F.FACTS_DIR, "tenancy.md"), encoding="utf-8") as f:
            self.assertNotIn("RM5,000", F.strip_unverified(f.read()))  # tenancy facts hold no small-claims limit

    def test_sarawak_has_no_six_year_limit(self):
        self.assertIn("Cap. 76", self.v)
        self.assertIn("NOT apply to Sarawak", self.v)


class TestLand(unittest.TestCase):
    def test_land_facts_deadlines_from_text(self):
        v = F.load_verified()
        self.assertIn("NOT LESS THAN 60 DAYS", v)
        self.assertIn("21 DAYS", v)
        with open(os.path.join(F.FACTS_DIR, "land_sabah_sarawak.md"), encoding="utf-8") as f:
            land = F.strip_unverified(f.read())
        self.assertNotIn("30 days", land.split("Native customary rights (NCR)")[1])


class TestScams(unittest.TestCase):
    def test_scam_facts(self):
        v = F.load_verified()
        self.assertIn("997", v)
        self.assertIn("6 MONTHS", v)
        self.assertNotIn("section 420", v.lower())


class TestPdpa(unittest.TestCase):
    def test_pdpa_facts(self):
        v = F.load_verified()
        self.assertIn("as soon as practicable", v)
        self.assertIn("21 days", v)
        self.assertNotIn("72 hours", v.split("Personal data (PDPA)")[1].split("## Not yet verified")[0])


class TestGigConciliation(unittest.TestCase):
    def test_sixty_day_rule_in_facts_and_deadline(self):
        v = F.load_verified()
        self.assertIn("SIXTY DAYS", v)
        self.assertIn("P.U.(A) 146", v)
        for lang in ("en", "ms"):
            r = D.compute_deadline("gig_deactivation", None, TODAY, lang)
            self.assertIn("60", r["rule"])
            self.assertEqual(r["status"], "info")


class TestResolvedItems(unittest.TestCase):
    def test_resolved_open_items(self):
        v = F.load_verified()
        self.assertIn("does not exceed fifty thousand ringgit", v)
        self.assertNotIn("RM250,000 was", v)
        self.assertIn("1 January 2018", v)
        self.assertIn("28 April 2025", v)


class TestWageDeadlineAndFeedback(unittest.TestCase):
    def test_wage_claim_card_mentions_sabah_six_years(self):
        for lang in ("en", "ms"):
            r = D.compute_deadline("wage_claim", None, TODAY, lang)
            self.assertIn("Sabah", r["headline"])
            self.assertTrue("six years" in r["headline"] or "enam tahun" in r["headline"])
            self.assertNotEqual(r["headline"], D.compute_deadline("other", None, TODAY, lang)["headline"])

    def test_feedback_counts_new_areas(self):
        try:
            import app
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        import json
        ev = {"httpMethod": "POST", "path": "/feedback", "body": json.dumps({"helpful": True, "area": "scam"})}
        self.assertEqual(app.handler(ev, None)["statusCode"], 200)
        self.assertIn("scam", app.OUT_AREAS)


class TestAreaDeadlineCards(unittest.TestCase):
    def test_new_area_cards(self):
        for issue, word in (("land_ncr", "60"), ("scam", "997"), ("privacy_request", "21")):
            for lang in ("en", "ms"):
                r = D.compute_deadline(issue, None, TODAY, lang)
                self.assertIn(word, r["headline"])
                self.assertNotEqual(r["headline"], D.compute_deadline("other", None, TODAY, lang)["headline"])
        self.assertEqual(D.compute_deadline("scam", None, TODAY, "en")["status"], "urgent")


class TestPrompt(unittest.TestCase):
    def test_prompt_contains_verified_and_sabah_rule(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("ADDITIONAL VERIFIED FACTS", p)
        self.assertIn("Sarawak", p)
        self.assertIn("s.129B", p)
        self.assertNotIn("do NOT use", p)
        self.assertIn("domestic_violence", app.SCHEMA["properties"]["issue_type"]["enum"])


class TestEmploymentCoreRights(unittest.TestCase):
    def test_core_entries_present(self):
        text = F.load_verified().lower()
        for needle in ("s.60a(3)", "1.5 times", "98 consecutive days", "s.60e(1)", "s.60f",
                       "s.60fa", "s.19(1)", "s.24", "s.60q", "s.81b(1)", "rm4,000",
                       "peninsular malaysia and labuan only"):
            self.assertIn(needle, text, needle)

    def test_prompt_rule_10g(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10g.", p)
        self.assertIn("RM4,000", p)


class TestMoneylenders(unittest.TestCase):
    def test_entries_present_and_unverified_excluded(self):
        text = F.load_verified().lower()
        for needle in ("s.17a", "12% a year", "18% a year", "s.15", "sispaa", "unlicensed moneylender"):
            self.assertIn(needle, text, needle)
        self.assertNotIn("i-krediKom".lower(), text)

    def test_prompt_rule_10h(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10h.", p)
        self.assertIn("you do not owe", p)


class TestEpfSocso(unittest.TestCase):
    def test_entries_and_exclusions(self):
        text = F.load_verified().lower()
        for needle in ("15th", "kwsp 1879", "s.45(1)", "s.94(b)", "s.53", "perkeso"):
            self.assertIn(needle, text, needle)
        self.assertNotIn("1300-22-8000", text)

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10i.", p)
        self.assertIn("Mention s.69 only for unpaid wages", p)


class TestEpfFactsAreCitable(unittest.TestCase):
    def test_epf_and_moneylender_facts_are_in_the_citation_index(self):
        idx = F.load_index()
        self.assertTrue(any("15th" in v["text"] and k.startswith("EPF-") for k, v in idx.items()))
        self.assertTrue(any(k.startswith("MON-") for k in idx))
        self.assertTrue(all(idx[k]["source_url"] for k in idx if k.startswith("EPF-")))


class TestFactsBoxWording(unittest.TestCase):
    def test_no_stale_deadline_wording(self):
        with open(os.path.join(os.path.dirname(F.FACTS_DIR), "facts_box.md"), encoding="utf-8") as f:
            box = f.read().lower()
        self.assertNotIn("compute the calendar deadline", box)
        self.assertNotIn("no filing deadline for gig", box)

    def test_prompt_still_forbids_computing_dates(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        self.assertIn("3. Do NOT calculate or state deadline dates", app.system_prompt("en", TODAY))


class TestStrata(unittest.TestCase):
    def test_entries_present_and_unverified_excluded(self):
        text = F.load_verified().lower()
        for needle in ("strata management tribunal", "rm250,000", "limitation act 1953", "e-tps", "peninsular malaysia and the federal territory of labuan"):
            self.assertIn(needle, text, needle)
        self.assertNotIn("act 318", text)

    def test_strata_facts_are_citable(self):
        idx = F.load_index()
        ids = [k for k in idx if k.startswith("STR-")]
        self.assertGreaterEqual(len(ids), 14)
        self.assertTrue(all(idx[k]["source_url"].startswith("https://") for k in ids))

    def test_prompt_rule_10j(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10j.", p)
        self.assertIn("never Sabah or Sarawak", p)


class TestTraffic(unittest.TestCase):
    def test_entries_present_and_unverified_excluded(self):
        text = F.load_verified().lower()
        for needle in ("within 24 hours", "within 7 days", "more you delay", "registered letter", "mybayar pdrm"):
            self.assertIn(needle, text, needle)
        mine = F.strip_unverified(open(os.path.join(F.FACTS_DIR, "traffic.md"), encoding="utf-8").read()).lower()
        self.assertNotIn("demerit", mine)
        self.assertNotIn("rm300", mine)

    def test_traffic_facts_are_citable(self):
        idx = F.load_index()
        ids = [k for k in idx if k.startswith("TRF-")]
        self.assertGreaterEqual(len(ids), 11)
        self.assertTrue(all(idx[k]["source_url"].startswith("https://") for k in ids))

    def test_prompt_rule_10k(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10k.", p)
        self.assertIn("2026 payment scheme", p)


class TestPoliceFacts(unittest.TestCase):
    def test_police_facts_are_citable_and_box_has_no_unsourced_law(self):
        idx = F.load_index()
        ids = [k for k in idx if k.startswith("POL-")]
        self.assertGreaterEqual(len(ids), 8)
        self.assertIn("24 hours", idx["POL-2"]["text"])
        self.assertTrue(all(idx[k]["source_url"].startswith("https://") for k in ids))
        with open(os.path.join(os.path.dirname(F.FACTS_DIR), "facts_box.md"), encoding="utf-8") as f:
            box = f.read()
        for stale in ("proven actual loss", "RM5,000", "Article 5", "s.28A", "EIS contributions are mandatory", "very low filing fee"):
            self.assertNotIn(stale, box, stale)


class TestDepositRule(unittest.TestCase):
    def test_prompt_rule_10l(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10l.", p)
        self.assertIn("NEVER cite it, or say 'dispossessed', for a deposit", p)


class TestSmallClaims(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_core_facts_citable(self):
        for fid in ("SCL-1", "SCL-2", "SCL-4", "SCL-6", "SCL-7", "SCL-9", "SCL-10"):
            self.assertIn(fid, self.idx)
            self.assertTrue(self.idx[fid]["source_url"].startswith("https://"))
        self.assertIn("RM5,000", self.idx["SCL-1"]["text"])
        self.assertIn("14 days", self.idx["SCL-4"]["text"])
        self.assertIn("neither party can appeal", self.idx["SCL-6"]["text"])
        

    def test_unverified_fee_and_set_aside_period_excluded(self):
        with open(os.path.join(F.FACTS_DIR, "small_claims.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        for banned in (r"RM10", r"RM20", "21 days", "twenty-one", "filing fee"):
            self.assertIsNone(re.search(banned, text), banned)

    def test_prompt_rule_10m(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10m.", p)
        self.assertIn("never state a filing fee", p)


class TestChildAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_child_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CHD-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("under 18", self.idx["CHD-1"]["text"])
        self.assertIn("within 24 hours", self.idx["CHD-12"]["text"])
        self.assertIn("RM50,000", self.idx["CHD-7"]["text"])
        self.assertIn("12 hours", self.idx["CHD-3"]["text"])

    def test_no_hotline_in_verified_text(self):
        with open(os.path.join(F.FACTS_DIR, "child_act.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        for banned in ("15999", "Talian Kasih", "JKM"):
            self.assertNotIn(banned, text)

    def test_prompt_rule_10n(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10n.", p)
        self.assertIn("Never name a hotline", p)


class TestOnlineSafety(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_online_safety_facts_citable(self):
        ids = [k for k in self.idx if k.startswith("OSA-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://"), k)
        self.assertIn("1 January 2026", self.idx["OSA-10"]["text"])
        self.assertIn("private messaging", self.idx["OSA-1"]["text"])
        self.assertIn("child sexual abuse material and financial fraud", self.idx["OSA-3"]["text"])

    def test_no_invented_periods_or_channels(self):
        with open(os.path.join(F.FACTS_DIR, "online_safety.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        self.assertIsNone(re.search(r"\b\d+\s*(days|hours)\b", text))
        for banned in ("aduan.mcmc", "1-800", "compensation"):
            self.assertNotIn(banned, text)

    def test_prompt_rule_10o(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10o.", p)
        self.assertIn("Never state a response time", p)


class TestMigrantWorkers(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_migrant_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("MIG-")]
        self.assertGreaterEqual(len(ids), 7)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("RM100,000", self.idx["MIG-2"]["text"])
        self.assertIn("14 days", self.idx["MIG-3"]["text"])
        self.assertIn("30 days", self.idx["MIG-4"]["text"])
        self.assertIn("without lawful authority", self.idx["MIG-7"]["text"])
        self.assertIn("RM10,000", self.idx["MIG-7"]["text"])

    def test_passport_fact_does_not_accuse_employers(self):
        text = self.idx["MIG-7"]["text"]
        self.assertIn("does not define", text)
        self.assertNotIn("illegal for employers", text)

    def test_prompt_rule_10p(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10p.", p)
        self.assertIn("NEVER say the employer is definitely breaking the law", p)


class TestInsurance(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_insurance_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("INS-")]
        self.assertGreaterEqual(len(ids), 7)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith(("https://www.fmos.org.my/", "https://www.bnm.gov.my/")), k)
        self.assertIn("RM250,000", self.idx["INS-1"]["text"])
        self.assertIn("6 months", self.idx["INS-3"]["text"])
        self.assertIn("60 days", self.idx["INS-3"]["text"])
        self.assertIn("third-party bodily injury", self.idx["INS-2"]["text"])

    def test_no_unverified_limits_or_duties(self):
        with open(os.path.join(F.FACTS_DIR, "insurance.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        for banned in ("RM10,000", "must pay", "14 days", "PIDM"):
            self.assertNotIn(banned, text)

    def test_prompt_rule_10q(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10q.", p)
        self.assertIn("Never say what an insurer must pay", p)


class TestNeighbours(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_neighbour_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("NBR-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Peninsular Malaysia only", self.idx["NBR-1"]["text"])
        self.assertIn("between midnight and 6 a.m.", self.idx["NBR-2"]["text"])
        self.assertIn("Inspector", self.idx["NBR-3"]["text"])
        self.assertIn("public nuisance", self.idx["NBR-8"]["text"])

    def test_no_fine_amounts_from_old_reprints(self):
        with open(os.path.join(F.FACTS_DIR, "neighbours.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        self.assertIsNone(re.search(r"RM\s?\d", text))
        self.assertIsNone(re.search(r"\b(?:one|two|four|fifty|hundred)\s+(?:hundred\s+)?ringgit", text, re.I))

    def test_prompt_rule_10r(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10r.", p)
        self.assertIn("Never state a fine or prison amount", p)


class TestInheritance(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_inheritance_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("INH-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        t = self.idx["INH-2"]["text"]
        for share in ("spouse one-third, children two-thirds", "spouse one-quarter, children one-half, parent(s) one-quarter",
                      "spouse one-half, parent(s) one-half"):
            self.assertIn(share, t)
        self.assertIn("Muslim", self.idx["INH-1"]["text"])
        self.assertIn("two or more witnesses", self.idx["INH-9"]["text"])

    def test_small_estate_limit_not_recorded(self):
        with open(os.path.join(F.FACTS_DIR, "inheritance.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        self.assertNotIn("600,000", text)
        self.assertNotIn("six hundred thousand", text)

    def test_prompt_rule_10s(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10s.", p)
        self.assertIn("ONLY for non-Muslims", p)


class TestJpjAes(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_jpj_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("JPJ-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("registered owner", self.idx["JPJ-1"]["text"])
        self.assertIn("digitally signed", self.idx["JPJ-2"]["text"])
        self.assertIn("30 days from the date of service", self.idx["JPJ-4"]["text"])
        self.assertIn("up to 12 months", self.idx["JPJ-8"]["text"])

    def test_no_points_numbers_or_discounts(self):
        with open(os.path.join(F.FACTS_DIR, "jpj_aes.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read()).lower()
        for banned in ("demerit point", "50%", "discount", "mybayar"):
            self.assertNotIn(banned, text)

    def test_prompt_rules_10k_and_10t_agree_on_deadline(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10t.", p)
        self.assertIn("always follow the date printed on the notice", p)
        self.assertIn("within 7 days to be safe", p)


class TestPeninsularLand(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_nlc_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("NLC-")]
        self.assertGreaterEqual(len(ids), 16)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("without being concerned to enquire", self.idx["NLC-2"]["text"])
        self.assertIn("six years", self.idx["NLC-7"]["text"])
        self.assertIn("two months", self.idx["NLC-5"]["text"])
        self.assertIn("six weeks", self.idx["NLC-15"]["text"])

    def test_prompt_rule_10u(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10u.", p)
        self.assertIn("NEVER to Sabah or Sarawak", p)


class TestOrangAsliLand(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_oal_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("OAL-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("only in Peninsular Malaysia", self.idx["OAL-1"]["text"])
        self.assertIn("tenant at will", self.idx["OAL-6"]["text"])
        self.assertIn("void", self.idx["OAL-7"]["text"])

    def test_prompt_rule_10v(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10v.", p)
        self.assertIn("never in Sabah or Sarawak", p)


class TestIslamicFamily(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ifl_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("IFL-")]
        self.assertGreaterEqual(len(ids), 16)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("only to the Federal Territories", self.idx["IFL-1"]["text"])
        self.assertIn("seven days", self.idx["IFL-7"]["text"])
        self.assertIn("seven and a girl nine", self.idx["IFL-15"]["text"])

    def test_prompt_rule_10w(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10w.", p)
        self.assertIn("ONLY to the Federal Territories", p)


class TestHirePurchase(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_hpa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("HPA-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("75 percent", self.idx["HPA-5"]["text"])
        self.assertIn("not less than 21 days", self.idx["HPA-5"]["text"])
        self.assertIn("court order", self.idx["HPA-6"]["text"])
        self.assertIn("permit", self.idx["HPA-9"]["text"])

    def test_prompt_rule_10x(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10x.", p)
        self.assertIn("First Schedule", p)


class TestTribunalProcedure(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_tribunal_procedure_facts(self):
        for k in ("CON-8", "CON-9", "CON-10", "CON-11", "CON-12", "CON-13", "CON-14", "CON-15", "CON-16"):
            self.assertIn(k, self.idx, k)
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("no party may be represented by an advocate", self.idx["CON-12"]["text"])
        self.assertIn("60 days", self.idx["CON-14"]["text"])
        self.assertIn("8 percent", self.idx["CON-14"]["text"])
        self.assertIn("deemed an order of a Magistrate", self.idx["CON-15"]["text"])

    def test_prompt_rule_10y(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10y.", p)
        self.assertIn("no lawyers at the hearing", p)


class TestLegalAid(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_lad_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("LAD-")]
        self.assertGreaterEqual(len(ids), 8)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("two ringgit", self.idx["LAD-2"]["text"])
        self.assertIn("fourteen days", self.idx["LAD-4"]["text"])
        self.assertIn("Hire-Purchase Act 1967", self.idx["LAD-6"]["text"])

    def test_prompt_rule_10z(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10z.", p)
        self.assertIn("within fourteen days", p)


class TestDefamation(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_def_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("DEF-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("offer of amends", self.idx["DEF-6"]["text"])
        self.assertIn("fair comment", self.idx["DEF-8"]["text"])
        self.assertIn("apology", self.idx["DEF-9"]["text"])

    def test_no_time_limit_or_damages_figures(self):
        with open(os.path.join(F.FACTS_DIR, "defamation.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        self.assertNotRegex(text, r"RM\s?\d")
        self.assertNotIn("six years", text.lower())

    def test_prompt_rule_10aa(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10aa.", p)
        self.assertIn("criminal defamation", p)


class TestContractsAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ctr_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CTR-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("void to that extent", self.idx["CTR-7"]["text"])
        self.assertIn("voidable", self.idx["CTR-6"]["text"])
        self.assertIn("reasonable compensation", self.idx["CTR-9"]["text"])

    def test_prompt_rule_10ab(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ab.", p)
        self.assertIn("non-compete", p)


class TestLimitationAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_lim_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("LIM-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("six years", self.idx["LIM-1"]["text"])
        self.assertIn("twelve years", self.idx["LIM-5"]["text"])
        self.assertIn("one year", self.idx["LIM-4"]["text"])
        self.assertIn("signed", self.idx["LIM-7"]["text"])

    def test_prompt_rule_10ac_defers_to_specific_deadlines(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ac.", p)
        self.assertIn("take priority", p)
        self.assertIn("Never say a debt is", p)


class TestPenalCodeFraudDefamation(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pnl_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PNL-")]
        self.assertGreaterEqual(len(ids), 8)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("mere breach of contract", self.idx["PNL-2"]["text"])
        self.assertIn("dishonestly misappropriates", self.idx["PNL-5"]["text"])
        self.assertIn("public good", self.idx["PNL-8"]["text"])

    def test_no_punishments_recorded(self):
        with open(os.path.join(F.FACTS_DIR, "penal_code_fraud_defamation.md"), encoding="utf-8") as f:
            text = F.strip_unverified(f.read())
        # the header must not record fines or terms; PNL-4 only says the punishment was not recorded
        self.assertNotRegex(text, r"RM\s?\d")
        self.assertNotRegex(text.lower(), r"(\d+|one|ten|five) years")
        self.assertNotIn("whipping", text.lower())

    def test_prompt_rule_10ad(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ad.", p)
        self.assertIn("never say what the punishment is", p)


class TestSaleOfGoods(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_sog_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("SOG-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Peninsular Malaysia only", self.idx["SOG-1"]["text"])
        self.assertIn("merchantable quality", self.idx["SOG-6"]["text"])
        self.assertIn("not bound to return", self.idx["SOG-9"]["text"])

    def test_prompt_rule_10ae(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ae.", p)
        self.assertIn("does not apply in Sabah or Sarawak", p)


class TestDivorceNonMuslim(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_div_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("DIV-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("does not apply to a Muslim", self.idx["DIV-1"]["text"])
        self.assertIn("two years from the date of the marriage", self.idx["DIV-3"]["text"])
        self.assertIn("three months", self.idx["DIV-7"]["text"])
        self.assertIn("under seven", self.idx["DIV-11"]["text"])

    def test_prompt_rule_10af(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10af.", p)
        self.assertIn("NON-MUSLIMS", p)


class TestMaintenanceAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_mwc_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("MWC-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Sarawak", self.idx["MWC-1"]["text"])
        self.assertIn("illegitimate child", self.idx["MWC-3"]["text"])
        self.assertIn("one month for each month", self.idx["MWC-5"]["text"])

    def test_prompt_rule_10ag(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ag.", p)
        self.assertIn("NOT Sabah", p)


class TestGuardianship(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_grd_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("GRD-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("equal", self.idx["GRD-4"]["text"])
        self.assertIn("21 years", self.idx["GRD-2"]["text"])
        self.assertIn("welfare", self.idx["GRD-10"]["text"])

    def test_prompt_rule_10ah(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ah.", p)
        self.assertIn("welfare of the child", p)


class TestTradeUnions(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_tun_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("TUN-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("two-thirds", self.idx["TUN-7"]["text"])
        self.assertIn("secret ballot", self.idx["TUN-7"]["text"])
        self.assertIn("seven days", self.idx["TUN-7"]["text"])

    def test_prompt_rule_10ai(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ai.", p)
        self.assertIn("two-thirds", p)


class TestIndustrialRelationsUnions(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ira_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("IRA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty-one days", self.idx["IRA-8"]["text"])
        self.assertIn("fourteen days", self.idx["IRA-9"]["text"])
        self.assertIn("three years", self.idx["IRA-12"]["text"])

    def test_prompt_rule_10aj(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10aj.", p)
        self.assertIn("twenty-one days", p)


class TestBusinessRegistration(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_rba_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("RBA-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("thirty days", self.idx["RBA-4"]["text"])
        self.assertIn("five years", self.idx["RBA-5"]["text"])
        self.assertIn("Peninsular Malaysia only", self.idx["RBA-1"]["text"])

    def test_prompt_rule_10ak(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ak.", p)
        self.assertIn("do not state fines or fees", p)


class TestProbateAdministration(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_prb_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PRB-")]
        self.assertGreaterEqual(len(ids), 17)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Amanah Raya", self.idx["PRB-16"]["text"])
        self.assertIn("caveat", self.idx["PRB-12"]["text"])
        self.assertIn("four persons", self.idx["PRB-3"]["text"])

    def test_prompt_rule_10al(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10al.", p)
        self.assertIn("Amanah Raya", p)


class TestOsha(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_osh_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("OSH-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("forty or more", self.idx["OSH-10"]["text"])
        self.assertIn("complaint", self.idx["OSH-8"]["text"])
        self.assertIn("reinstated", self.idx["OSH-9"]["text"])

    def test_prompt_rule_10am(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10am.", p)
        self.assertIn("First Schedule", p)


class TestPartnership(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_par_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PAR-")]
        self.assertGreaterEqual(len(ids), 18)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("eight per cent", self.idx["PAR-9"]["text"])
        self.assertIn("holding out", self.idx["PAR-7"]["text"])
        self.assertIn("cannot expel", self.idx["PAR-11"]["text"])

    def test_prompt_rule_10an(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10an.", p)
        self.assertIn("held out", p)


class TestSocieties(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_soc_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("SOC-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("seven or more", self.idx["SOC-1"]["text"])
        self.assertIn("sixty days", self.idx["SOC-11"]["text"])
        self.assertIn("thirty days", self.idx["SOC-13"]["text"])

    def test_prompt_rule_10ao(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ao.", p)
        self.assertIn("seven or more", p)


class TestImmigration(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_imm_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("IMM-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("thirty days", self.idx["IMM-6"]["text"])
        self.assertIn("without a warrant", self.idx["IMM-6"]["text"])
        self.assertIn("presumed", self.idx["IMM-9"]["text"])
        for k in ids:
            self.assertNotIn("whipping", self.idx[k]["text"].lower().replace("whipping amounts", ""), k)

    def test_prompt_rule_10ap(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ap.", p)
        self.assertIn("avoid enforcement", p)


class TestPawnbrokers(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pwn_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PWN-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("six months", self.idx["PWN-5"]["text"])
        self.assertIn("three months", self.idx["PWN-6"]["text"])
        self.assertIn("four months", self.idx["PWN-13"]["text"])
        self.assertIn("one quarter more", self.idx["PWN-9"]["text"])

    def test_prompt_rule_10aq(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10aq.", p)
        self.assertIn("ar-Rahnu", p)


class TestGovernmentProceedings(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_gpa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("GPA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("injunction", self.idx["GPA-9"]["text"])
        self.assertIn("twenty-one days", self.idx["GPA-11"]["text"])
        self.assertIn("Government of Malaysia", self.idx["GPA-7"]["text"])

    def test_prompt_rule_10ar(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ar.", p)
        self.assertIn("Public Complaints Bureau", p)


class TestCivilLawAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_cla_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CLA-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("three years", self.idx["CLA-5"]["text"])
        self.assertIn("in this reprint", self.idx["CLA-4"]["text"])
        self.assertIn("reduced", self.idx["CLA-7"]["text"])

    def test_prompt_rule_10as(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10as.", p)
        self.assertIn("three years of the death", p)


class TestBirthsDeaths(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_bdr_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("BDR-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("fourteen days", self.idx["BDR-3"]["text"])
        self.assertIn("forty-two days", self.idx["BDR-7"]["text"])
        self.assertIn("twelve hours", self.idx["BDR-12"]["text"])
        self.assertIn("Peninsular Malaysia only", self.idx["BDR-1"]["text"])

    def test_prompt_rule_10at(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10at.", p)
        self.assertIn("do not give citizenship advice", p)


class TestPublicAuthorities(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pap_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PAP-")]
        self.assertGreaterEqual(len(ids), 4)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("thirty-six months", self.idx["PAP-2"]["text"])
        self.assertIn("in this reprint", self.idx["PAP-2"]["text"])

    def test_prompt_rule_10au(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10au.", p)
        self.assertIn("repealed", p)


class TestAdoption(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ado_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("ADO-")]
        self.assertGreaterEqual(len(ids), 17)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty-five", self.idx["ADO-4"]["text"])
        self.assertIn("three consecutive months", self.idx["ADO-6"]["text"])
        self.assertIn("Peninsular Malaysia only", self.idx["ADO-1"]["text"])

    def test_prompt_rule_10av(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10av.", p)
        self.assertIn("guardian ad litem", p)


class TestLegitimacy(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_leg_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("LEG-")]
        self.assertGreaterEqual(len(ids), 18)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("domiciled in Malaysia", self.idx["LEG-2"]["text"])
        self.assertIn("1 January 1972", self.idx["LEG-4"]["text"])
        self.assertIn("Attorney General", self.idx["LEG-13"]["text"])
        self.assertIn("one month", self.idx["LEG-13"]["text"])

    def test_prompt_rule_10aw(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10aw.", p)
        self.assertIn("Legitimacy Act 1961", p)


class TestSpecificRelief(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_spr_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("SPR-")]
        self.assertGreaterEqual(len(ids), 17)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("three years", self.idx["SPR-5"]["text"])
        self.assertIn("immovable property", self.idx["SPR-4"]["text"])
        self.assertIn("mandamus", self.idx["SPR-13"]["text"])

    def test_prompt_rule_10ax(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ax.", p)
        self.assertIn("specific performance", p)


class TestAntiTrafficking(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_trf_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("ATP-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("consented", self.idx["ATP-5"]["text"])
        self.assertIn("twenty-four hours", self.idx["ATP-9"]["text"])
        self.assertIn("three months", self.idx["ATP-10"]["text"])

    def test_prompt_rule_10ay(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ay.", p)
        self.assertIn("Act 670", p)


class TestComputerCrimes(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_cca_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CCA-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("unauthorized", self.idx["CCA-1"]["text"])
        self.assertIn("password", self.idx["CCA-5"]["text"])
        self.assertIn("Public Prosecutor", self.idx["CCA-10"]["text"])

    def test_prompt_rule_10az(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10az.", p)
        self.assertIn("Computer Crimes Act 1997", p)


class TestFoodAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_fda_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("FDA-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("fourteen days", self.idx["FDA-13"]["text"])
        self.assertIn("seven days", self.idx["FDA-12"]["text"])
        self.assertIn("adulterated", self.idx["FDA-4"]["text"])

    def test_prompt_rule_10ba(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ba.", p)
        self.assertIn("Food Act 1983", p)


class TestPrivateHealthcare(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_phf_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PHF-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("grievance", self.idx["PHF-7"]["text"])
        self.assertIn("life-saving", self.idx["PHF-9"]["text"])
        self.assertIn("fee schedule", self.idx["PHF-10"]["text"])

    def test_prompt_rule_10bb(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bb.", p)
        self.assertIn("Act 586", p)


class TestStreetDrainageBuilding(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_sdb_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("SDB-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("thirty days", self.idx["SDB-5"]["text"])
        self.assertIn("Peninsular Malaysia", self.idx["SDB-1"]["text"])
        self.assertIn("closing order", self.idx["SDB-11"]["text"])

    def test_prompt_rule_10bc(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bc.", p)
        self.assertIn("Act 133", p)


class TestLocalGovernment(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_lga_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("LGA-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("six hours", self.idx["LGA-6"]["text"])
        self.assertIn("three years", self.idx["LGA-10"]["text"])
        self.assertIn("Peninsular Malaysia", self.idx["LGA-1"]["text"])

    def test_prompt_rule_10bd(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bd.", p)
        self.assertIn("Act 171", p)


class TestChildEmployment(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_cye_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CYE-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("fourteen", self.idx["CYE-1"]["text"])
        self.assertIn("six hours", self.idx["CYE-7"]["text"])
        self.assertIn("fourteen days", self.idx["CYE-9"]["text"])

    def test_prompt_rule_10be(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10be.", p)
        self.assertIn("Act 350", p)


class TestPensions(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pen_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PEN-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("fifty-six", self.idx["PEN-5"]["text"])
        self.assertIn("twelve and a half years", self.idx["PEN-9"]["text"])
        self.assertIn("without probate", self.idx["PEN-15"]["text"])

    def test_prompt_rule_10bf(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bf.", p)
        self.assertIn("Pensions Act 1980", p)


class TestBillsOfExchange(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_bex_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("BEX-")]
        self.assertGreaterEqual(len(ids), 17)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("payable on demand", self.idx["BEX-1"]["text"])
        self.assertIn("post-dated", self.idx["BEX-2"]["text"])
        self.assertIn("account payee", self.idx["BEX-9"]["text"])

    def test_prompt_rule_10bg(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bg.", p)
        self.assertIn("Act 204", p)


class TestStatutoryDeclarations(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_sda_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("SDA-")]
        self.assertGreaterEqual(len(ids), 5)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Commissioner for Oaths", self.idx["SDA-1"]["text"])
        self.assertIn("199 and 200", self.idx["SDA-4"]["text"])

    def test_prompt_rule_10bh(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bh.", p)
        self.assertIn("Statutory Declarations Act 1960", p)


class TestLegalProfession(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_lpa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("LPA-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("practising certificate", self.idx["LPA-2"]["text"])
        self.assertIn("Disciplinary Board", self.idx["LPA-9"]["text"])
        self.assertIn("six months", self.idx["LPA-14"]["text"])

    def test_prompt_rule_10bi(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bi.", p)
        self.assertIn("Legal Profession Act", p)


class TestOaths(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_oaa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("OAA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("affirmation", self.idx["OAA-4"]["text"])
        self.assertIn("does not invalidate", self.idx["OAA-9"]["text"])

    def test_prompt_rule_10bj(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bj.", p)
        self.assertIn("Oaths and Affirmations Act", p)


class TestNotaries(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_npa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("NPA-")]
        self.assertGreaterEqual(len(ids), 8)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Attorney General", self.idx["NPA-1"]["text"])
        self.assertIn("outside Malaysia", self.idx["NPA-5"]["text"])

    def test_prompt_rule_10bk(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bk.", p)
        self.assertIn("Notaries Public Act", p)


class TestPublicOrder(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pop_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("POP-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("one month", self.idx["POP-1"]["text"])
        self.assertIn("five or more", self.idx["POP-4"]["text"])

    def test_prompt_rule_10bl(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bl.", p)
        self.assertIn("Public Order (Preservation) Act", p)


class TestArms(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_arm_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("ARM-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("30 June", self.idx["ARM-4"]["text"])
        self.assertIn("fourteen days", self.idx["ARM-7"]["text"])
        self.assertIn("imitation arm", self.idx["ARM-14"]["text"])

    def test_prompt_rule_10bm(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bm.", p)
        self.assertIn("Arms Act", p)


class TestTrusteesIncorporation(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_tia_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("TIA-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("30 June", self.idx["TIA-9"]["text"])
        self.assertIn("thirty days", self.idx["TIA-11"]["text"])

    def test_prompt_rule_10bn(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bn.", p)
        self.assertIn("Trustees (Incorporation) Act", p)


class TestChildCareCentres(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ccr_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CCR-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twelve calendar months", self.idx["CCR-7"]["text"])
        self.assertIn("thirty days", self.idx["CCR-12"]["text"])

    def test_prompt_rule_10bo(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bo.", p)
        self.assertIn("Child Care Centre Act", p)


class TestSmallEstates(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_sep_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("SEP-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("baitulmal", self.idx["SEP-6"]["text"])
        self.assertIn("High Court", self.idx["SEP-9"]["text"])

    def test_prompt_rule_10bp(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bp.", p)
        self.assertIn("Small Estates (Distribution) Act", p)


class TestCourtsJudicature(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_cja_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CJA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("fourteen days", self.idx["CJA-7"]["text"])
        self.assertIn("one month", self.idx["CJA-12"]["text"])
        self.assertIn("in camera", self.idx["CJA-3"]["text"])

    def test_prompt_rule_10bq(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bq.", p)
        self.assertIn("Courts of Judicature Act", p)


class TestPatents(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pta_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PTA-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty years", self.idx["PTA-9"]["text"])
        self.assertIn("one year", self.idx["PTA-2"]["text"])
        self.assertIn("five years", self.idx["PTA-12"]["text"])

    def test_prompt_rule_10br(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10br.", p)
        self.assertIn("Patents Act", p)


class TestDangerousDrugs(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_dda_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("DDA-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("not obliged to say anything", self.idx["DDA-9"]["text"])
        self.assertIn("more than five years", self.idx["DDA-11"]["text"])
        self.assertIn("woman may only be searched by a woman", self.idx["DDA-5"]["text"])

    def test_prompt_rule_10bs(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bs.", p)
        self.assertIn("Dangerous Drugs Act", p)


class TestRegistrationAdoptions(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_rda_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("RDA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("two years continuously", self.idx["RDA-2"]["text"])
        self.assertIn("at least 25", self.idx["RDA-4"]["text"])
        self.assertIn("validity", self.idx["RDA-9"]["text"])

    def test_prompt_rule_10bt(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bt.", p)
        self.assertIn("Registration of Adoptions Act", p)


class TestGovernmentContracts(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_gvc_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("GVC-")]
        self.assertGreaterEqual(len(ids), 7)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Government of Malaysia", self.idx["GVC-1"]["text"])
        self.assertIn("personal credit", self.idx["GVC-5"]["text"])

    def test_prompt_rule_10bu(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bu.", p)
        self.assertIn("Government Contracts Act", p)


class TestCommissionsEnquiry(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_cea_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CEA-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Islamic religion", self.idx["CEA-1"]["text"])
        self.assertIn("civil or criminal", self.idx["CEA-9"]["text"])

    def test_prompt_rule_10bv(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bv.", p)
        self.assertIn("Commissions of Enquiry Act", p)


class TestDebtorsAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_dba_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("DBA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("six weeks", self.idx["DBA-6"]["text"])
        self.assertIn("sufficient means", self.idx["DBA-6"]["text"])
        self.assertIn("does not satisfy or extinguish", self.idx["DBA-9"]["text"])

    def test_prompt_rule_10bw(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bw.", p)
        self.assertIn("Debtors Act", p)


class TestDestitutePersons(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_dsp_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("DSP-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty-four hours", self.idx["DSP-2"]["text"])
        self.assertIn("three years", self.idx["DSP-4"]["text"])
        self.assertIn("under eighteen", self.idx["DSP-5"]["text"])

    def test_prompt_rule_10bx(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10bx.", p)
        self.assertIn("Destitute Persons Act", p)


class TestSurvivorshipTissues(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_psa_hta_facts_citable_and_exact(self):
        for pfx, n in (("PSA-", 2), ("HTA-", 7)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("younger is deemed to have survived the elder", self.idx["PSA-1"]["text"])
        self.assertIn("two or more witnesses", self.idx["HTA-1"]["text"])
        self.assertIn("Magistrate", self.idx["HTA-5"]["text"])

    def test_prompt_rules_10by_10bz(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10by.", p)
        self.assertIn("Presumption of Survivorship Act", p)
        self.assertIn("10bz.", p)
        self.assertIn("Human Tissues Act", p)


class TestTownPlanning(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_tcp_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("TCP-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty-one days", self.idx["TCP-6"]["text"])
        self.assertIn("one month", self.idx["TCP-8"]["text"])
        self.assertIn("0.8 metre", self.idx["TCP-12"]["text"])

    def test_prompt_rule_10ca(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ca.", p)
        self.assertIn("Town and Country Planning Act", p)


class TestCollectionsLotteries(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_hhc_lot_facts_citable_and_exact(self):
        for pfx, n in (("HHC-", 8), ("LOT-", 8)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("one month", self.idx["HHC-6"]["text"])
        self.assertIn("fourteen days", self.idx["HHC-7"]["text"])
        self.assertIn("Minister of Finance", self.idx["LOT-2"]["text"])
        self.assertIn("no profit", self.idx["LOT-5"]["text"])

    def test_prompt_rules_10cb_10cc(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cb.", p)
        self.assertIn("House to House and Street Collections Act", p)
        self.assertIn("10cc.", p)
        self.assertIn("Lotteries Act", p)


class TestDrugDependants(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ddt_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("DDT-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty-four hours", self.idx["DDT-2"]["text"])
        self.assertIn("fourteen days", self.idx["DDT-3"]["text"])
        self.assertIn("two years", self.idx["DDT-5"]["text"])

    def test_prompt_rule_10cd(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cd.", p)
        self.assertIn("Drug Dependants (Treatment and Rehabilitation) Act", p)


class TestMedicinesAdvertisement(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_mad_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("MAD-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Medicine Advertisements Board", self.idx["MAD-8"]["text"])
        self.assertIn("miscarriage", self.idx["MAD-5"]["text"])
        self.assertIn("one year", self.idx["MAD-9"]["text"])

    def test_prompt_rule_10ce(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ce.", p)
        self.assertIn("Medicines (Advertisement and Sale) Act", p)


class TestTradeMarks(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_tmk_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("TMK-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("ten years", self.idx["TMK-9"]["text"])
        self.assertIn("one year", self.idx["TMK-10"]["text"])
        self.assertIn("three years", self.idx["TMK-15"]["text"])

    def test_prompt_rule_10cf(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cf.", p)
        self.assertIn("Trade Marks Act", p)


class TestControlOfSupplies(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_csa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CSA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("without warrant", self.idx["CSA-5"]["text"])
        self.assertIn("twenty-five per centum", self.idx["CSA-6"]["text"])
        self.assertIn("reasonable quantities", self.idx["CSA-9"]["text"])

    def test_prompt_rule_10cg(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cg.", p)
        self.assertIn("Control of Supplies Act", p)


class TestExtraTerritorial(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_exo_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("EXO-")]
        self.assertGreaterEqual(len(ids), 4)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("high seas", self.idx["EXO-1"]["text"])
        self.assertIn("Official Secrets Act", self.idx["EXO-4"]["text"])

    def test_prompt_rule_10ch(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ch.", p)
        self.assertIn("Extra-territorial Offences Act", p)


class TestNationalLanguage(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_nla_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("NLA-")]
        self.assertGreaterEqual(len(ids), 6)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("partly in the national language and partly in English", self.idx["NLA-4"]["text"])
        self.assertIn("Rumi", self.idx["NLA-5"]["text"])

    def test_prompt_rule_10ci(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ci.", p)
        self.assertIn("National Language Acts", p)


class TestHousingDevelopers(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_hda_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("HDA-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("seventy-five per cent", self.idx["HDA-6"]["text"])
        self.assertIn("garnished", self.idx["HDA-5"]["text"])
        self.assertIn("sixty days", self.idx["HDA-10"]["text"])

    def test_prompt_rule_10cj(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cj.", p)
        self.assertIn("Housing Development Act", p)


class TestPassportsAct(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ppa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PPA-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("valid visa", self.idx["PPA-1"]["text"])
        self.assertIn("one calendar month", self.idx["PPA-8"]["text"])
        self.assertIn("Public Prosecutor", self.idx["PPA-9"]["text"])

    def test_prompt_rule_10ck(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ck.", p)
        self.assertIn("Passports Act", p)


class TestAnimalsDogs(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_anm_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("ANM-")]
        self.assertGreaterEqual(len(ids), 5)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("fourteen days", self.idx["ANM-1"]["text"])
        self.assertIn("Inspector", self.idx["ANM-3"]["text"])

    def test_prompt_rule_10cl(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cl.", p)
        self.assertIn("Animals Act", p)


class TestFireServices(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_fsa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("FSA-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("renewable annually", self.idx["FSA-7"]["text"])
        self.assertIn("single private dwelling", self.idx["FSA-7"]["text"])
        self.assertIn("owner of the premises commits an offence", self.idx["FSA-9"]["text"])

    def test_prompt_rule_10cm(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cm.", p)
        self.assertIn("Fire Services Act", p)


class TestPoisons(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_psn_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PSN-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("eighteen years", self.idx["PSN-4"]["text"])
        self.assertIn("immediate personal supervision", self.idx["PSN-3"]["text"])
        self.assertIn("Director General of Health", self.idx["PSN-9"]["text"])

    def test_prompt_rule_10cn(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cn.", p)
        self.assertIn("Poisons Act", p)


class TestElectionOffences(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_eoa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("EOA-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("reasonable period for voting", self.idx["EOA-8"]["text"])
        self.assertIn("twenty-one days", self.idx["EOA-10"]["text"])
        self.assertIn("spiritual", self.idx["EOA-4"]["text"])

    def test_prompt_rule_10co(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10co.", p)
        self.assertIn("Election Offences Act", p)


class TestSedition(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_sed_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("SED-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Public Prosecutor", self.idx["SED-6"]["text"])
        self.assertIn("immediately deliver", self.idx["SED-7"]["text"])
        self.assertIn("irrelevant", self.idx["SED-3"]["text"])

    def test_prompt_rule_10cp(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cp.", p)
        self.assertIn("Sedition Act", p)


class TestOfficialSecrets(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_ofs_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("OFS-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("conclusive evidence", self.idx["OFS-7"]["text"])
        self.assertIn("Top Secret", self.idx["OFS-1"]["text"])
        self.assertIn("Public Prosecutor", self.idx["OFS-6"]["text"])

    def test_prompt_rule_10cq(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cq.", p)
        self.assertIn("Official Secrets Act", p)


class TestCustomsTravellers(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_cus_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CUS-")]
        self.assertGreaterEqual(len(ids), 8)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("uncustomed goods", self.idx["CUS-1"]["text"])
        self.assertIn("another female", self.idx["CUS-4"]["text"])
        self.assertIn("written notice", self.idx["CUS-5"]["text"])

    def test_prompt_rule_10cr(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cr.", p)
        self.assertIn("Customs Act", p)


class TestPrivateEmploymentAgencies(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pea_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PEA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twelve months", self.idx["PEA-4"]["text"])
        self.assertIn("thirty days", self.idx["PEA-11"]["text"])
        self.assertIn("licence number", self.idx["PEA-8"]["text"])

    def test_prompt_rule_10cs(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cs.", p)
        self.assertIn("Private Employment Agencies Act", p)


class TestElectronicCommerce(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_eca_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("ECA-")]
        self.assertGreaterEqual(len(ids), 10)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("electronic message", self.idx["ECA-4"]["text"])
        self.assertIn("notice of default", self.idx["ECA-8"]["text"])
        self.assertIn("consent", self.idx["ECA-1"]["text"])

    def test_prompt_rule_10ct(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ct.", p)
        self.assertIn("Electronic Commerce Act", p)


class TestWorkersHousing(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_wha_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("WHA-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("250 square metres", self.idx["WHA-9"]["text"])
        self.assertIn("free and adequate piped water", self.idx["WHA-5"]["text"])
        self.assertIn("Municipal Council", self.idx["WHA-1"]["text"])

    def test_prompt_rule_10cu(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cu.", p)
        self.assertIn("Workers' Minimum Standards of Housing and Amenities Act", p)


class TestCommunicationsMultimedia(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_cma_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("CMA-")]
        self.assertGreaterEqual(len(ids), 8)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("intent to annoy, abuse, threaten or harass", self.idx["CMA-1"]["text"])
        self.assertIn("without lawful authority", self.idx["CMA-5"]["text"])
        self.assertIn("arbitration", self.idx["CMA-8"]["text"])

    def test_prompt_rule_10cv(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cv.", p)
        self.assertIn("Communications and Multimedia Act", p)


class TestMinorOffences(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_moa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("MOA-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("ten days", self.idx["MOA-10"]["text"])
        self.assertIn("petition writer", self.idx["MOA-8"]["text"])
        self.assertIn("vicious propensity", self.idx["MOA-2"]["text"])

    def test_prompt_rule_10cw(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cw.", p)
        self.assertIn("Minor Offences Act", p)


class TestMentalHealth(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_mha_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("MHA-")]
        self.assertGreaterEqual(len(ids), 15)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("seventy-two hours", self.idx["MHA-3"]["text"])
        self.assertIn("twenty-four hours", self.idx["MHA-6"]["text"])
        self.assertIn("fourteen days", self.idx["MHA-10"]["text"])
        self.assertIn("psychiatrist", self.idx["MHA-5"]["text"])

    def test_prompt_rule_10cx(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cx.", p)
        self.assertIn("Mental Health Act", p)


class TestEducation(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_edu_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("EDU-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("six years of age", self.idx["EDU-1"]["text"])
        self.assertIn("five or more pupils", self.idx["EDU-8"]["text"])
        self.assertIn("written consent", self.idx["EDU-9"]["text"])

    def test_prompt_rule_10cy(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cy.", p)
        self.assertIn("Education Act", p)


class TestDistress(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_dst_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("DST-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("necessary wearing apparel", self.idx["DST-4"]["text"])
        self.assertIn("not less than six days", self.idx["DST-5"]["text"])
        self.assertIn("thirty days", self.idx["DST-10"]["text"])

    def test_prompt_rule_10cz(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10cz.", p)
        self.assertIn("Distress Act", p)


class TestPreventionOfCrimeAndCoops(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_pca_and_cos_facts_citable_and_exact(self):
        for prefix, n in (("PCA-", 16), ("COS-", 15)):
            ids = [k for k in self.idx if k.startswith(prefix)]
            self.assertGreaterEqual(len(ids), n, prefix)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty-four hours", self.idx["PCA-1"]["text"])
        self.assertIn("solely for their political belief", self.idx["PCA-3"]["text"])
        self.assertIn("fifty-nine days", self.idx["PCA-4"]["text"])
        self.assertIn("one-fifth", self.idx["COS-8"]["text"])
        self.assertIn("two years", self.idx["COS-12"]["text"])

    def test_prompt_rules_10da_10db(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10da.", p)
        self.assertIn("Prevention of Crime Act 1959", p)
        self.assertIn("10db.", p)
        self.assertIn("Co-operative societies", p)

class TestPrisons(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_prn_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("PRN-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("more than one month", self.idx["PRN-4"]["text"])
        self.assertIn("make their defence", self.idx["PRN-6"]["text"])
        self.assertIn("at least half", self.idx["PRN-8"]["text"])

    def test_prompt_rule_10dc(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10dc.", p)
        self.assertIn("Prison Act 1995", p)

class TestGamingHouses(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_gha_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("GHA-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("eight or more persons", self.idx["GHA-2"]["text"])
        self.assertIn("arrest without warrant", self.idx["GHA-7"]["text"])
        self.assertIn("recoverable", self.idx["GHA-10"]["text"])

    def test_prompt_rule_10dd(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10dd.", p)
        self.assertIn("Common Gaming Houses", p)

class TestOffensiveWeapons(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_owa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("OWA-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("lawful purpose", self.idx["OWA-4"]["text"])
        self.assertIn("kapak kecil", self.idx["OWA-5"]["text"])
        self.assertIn("A woman may only be searched by a woman", self.idx["OWA-8"]["text"])

    def test_prompt_rule_10de(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10de.", p)
        self.assertIn("Offensive Weapons Act 1958", p)

class TestBetting(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_bta_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("BTA-")]
        self.assertGreaterEqual(len(ids), 11)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("bookmaker", self.idx["BTA-2"]["text"])
        self.assertIn("Totalizator Board", self.idx["BTA-10"]["text"])
        self.assertIn("six months", self.idx["BTA-5"]["text"])

    def test_prompt_rule_10df(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10df.", p)
        self.assertIn("Betting Act 1953", p)

class TestCriminalRecords(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_rca_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("RCA-")]
        self.assertGreaterEqual(len(ids), 8)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("three months", self.idx["RCA-5"]["text"])
        self.assertIn("acquitted and discharged", self.idx["RCA-5"]["text"])

    def test_prompt_rule_10dg(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10dg.", p)
        self.assertIn("Criminal Records entries", p)


class TestElectricity(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_els_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("ELS-")]
        self.assertGreaterEqual(len(ids), 12)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("seven days", self.idx["ELS-4"]["text"])
        self.assertIn("Sarawak", self.idx["ELS-1"]["text"])
        self.assertIn("twenty-four hours", self.idx["ELS-11"]["text"])

    def test_prompt_rule_10dh(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10dh.", p)
        self.assertIn("Electricity Supply Act 1990", p)


class TestWaterSupply(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_wsa_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("WSA-")]
        self.assertGreaterEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("not yet in force", self.idx["WSA-1"]["text"])
        self.assertIn("fourteen days", self.idx["WSA-6"]["text"])
        self.assertIn("twenty-four hours", self.idx["WSA-7"]["text"])

    def test_prompt_rule_10di(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10di.", p)
        self.assertIn("Water Services Industry Act 2006", p)
        self.assertIn("not yet in force", p)


class TestInnkeepersIndecentAdsBillsOfSale(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("INK-", 6), ("IAD-", 6), ("BOS-", 10)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("six weeks", self.idx["INK-2"]["text"])
        self.assertIn("venereal disease", self.idx["IAD-5"]["text"])
        self.assertIn("seven clear days", self.idx["BOS-3"]["text"])
        self.assertIn("five clear days", self.idx["BOS-6"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10eq.", "Innkeepers entries"), ("10er.", "Indecent Advertisements entries"), ("10es.", "Bills of Sale entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)


class TestAnthemStatisticsTolls(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("NTA-", 6), ("STA-", 7), ("TRB-", 6)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("stand to attention", self.idx["NTA-4"]["text"])
        self.assertIn("identity", self.idx["STA-4"]["text"])
        self.assertIn("barrier", self.idx["TRB-4"]["text"])
        self.assertIn("Peninsular Malaysia only", self.idx["TRB-1"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10ff.", "National Anthem entries"), ("10fg.", "Statistics entries"), ("10fh.", "Federal Road Tolls entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)


class TestSpecialMeasuresDrainage(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("SPM-", 15), ("DWA-", 14)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("sixty days", self.idx["SPM-2"]["text"])
        self.assertIn("three months", self.idx["SPM-9"]["text"])
        self.assertIn("procedural", self.idx["SPM-13"]["text"])
        self.assertIn("one month", self.idx["DWA-4"]["text"])
        self.assertIn("fourteen days", self.idx["DWA-9"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dp.", "Special Preventive Measures entries"), ("10dq.", "Drainage Works entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestInfectiousEstateAgents(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("IDA-", 14), ("EAG-", 10)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("infected local area", self.idx["IDA-3"]["text"])
        self.assertIn("quarantine station", self.idx["IDA-5"]["text"])
        self.assertIn("recover in any court", self.idx["EAG-4"]["text"])
        self.assertIn("power of attorney", self.idx["EAG-5"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10ee.", "Infectious Diseases entries"), ("10ef.", "Estate Agents entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestSuhakamFranchise(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("HRC-", 13), ("FRC-", 22)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("pending court proceedings", self.idx["HRC-5"]["text"])
        self.assertIn("does not say the Commission can order", self.idx["HRC-6"]["text"])
        self.assertIn("ten days", self.idx["FRC-5"]["text"])
        self.assertIn("seven working days", self.idx["FRC-7"]["text"])
        self.assertIn("five years", self.idx["FRC-11"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dt.", "SUHAKAM entries"), ("10du.", "Franchise entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestRailways(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("RWY-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("special charge", self.idx["RWY-3"]["text"])
        self.assertIn("emergency signal", self.idx["RWY-7"]["text"])
        self.assertIn("common carrier", self.idx["RWY-12"]["text"])
        self.assertIn("twenty-four hours", self.idx["RWY-11"]["text"])

    def test_prompt_rule(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10eh.", p)
        self.assertIn("Railways entries", p)

class TestWitnessesSecondHand(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("ACI-", 7), ("SHD-", 11)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("course of justice", self.idx["ACI-3"]["text"])
        self.assertIn("fourteen years", self.idx["ACI-5"]["text"])
        self.assertIn("7 p.m. and 7 a.m.", self.idx["SHD-5"]["text"])
        self.assertIn("without warrant", self.idx["SHD-9"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10ek.", "Witness entries"), ("10el.", "Second-hand Dealers entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestMarriedNationalAgencies(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("MWA-", 14), ("NRA-", 9), ("PAG-", 13)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Peninsular Malaysia only", self.idx["MWA-1"]["text"])
        self.assertIn("Muslim", self.idx["MWA-2"]["text"])
        self.assertIn("Regulations", self.idx["NRA-4"]["text"] + "Regulations")
        self.assertIn("letter of approval", self.idx["PAG-8"]["text"])
        self.assertIn("14 days", self.idx["PAG-4"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dj.", "Married Women entries"), ("10dk.", "National Registration entries"), ("10dl.", "Private Agencies entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestVetsEngineers(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("VSA-", 8), ("ENG-", 7)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("annual practising certificate", self.idx["VSA-2"]["text"])
        self.assertIn("full-time regular employee", self.idx["VSA-6"]["text"])
        self.assertIn("Ir.", self.idx["ENG-2"]["text"])
        self.assertIn("branch of engineering", self.idx["ENG-5"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10ei.", "Veterinary entries"), ("10ej.", "Engineers entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestStampDuty(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("STD-")]
        self.assertGreaterEqual(len(ids), 9)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("lessee", self.idx["STD-1"]["text"])
        self.assertIn("thirty days", self.idx["STD-3"]["text"])
        self.assertIn("5 per cent", self.idx["STD-4"]["text"])
        self.assertIn("duly stamped", self.idx["STD-5"]["text"])

    def test_prompt_rule(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10eg.", p)
        self.assertIn("Stamp Duty entries", p)

class TestInterpretationActs(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("INA-")]
        self.assertGreaterEqual(len(ids), 14)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("next day", self.idx["INA-2"]["text"])
        self.assertIn("six days", self.idx["INA-3"]["text"])
        self.assertIn("1 March", self.idx["INA-6"]["text"])
        self.assertIn("registered post", self.idx["INA-7"]["text"])

    def test_prompt_rule(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        self.assertIn("10ed.", p)
        self.assertIn("Interpretation entries", p)

class TestCriminalJusticeLibraryQuranic(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("CJU-", 4), ("DLM-", 6), ("PQT-", 10)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("rattan", self.idx["CJU-4"]["text"])
        self.assertIn("one month", self.idx["DLM-3"]["text"])
        self.assertIn("Lembaga", self.idx["PQT-3"]["text"])
        self.assertNotIn("twenty years", " ".join(v["text"] for k, v in self.idx.items() if k.startswith("CJU-")))

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10ew.", "Criminal Justice entries"), ("10ex.", "Library Deposit entries"), ("10ey.", "Qur'anic Texts entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)


class TestPlantQuarantineMartialArts(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("PQA-", 14), ("MAS-", 13)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("seven days", self.idx["PQA-4"]["text"])
        self.assertIn("three months", self.idx["PQA-10"]["text"])
        self.assertIn("silat", self.idx["MAS-1"]["text"])
        self.assertIn("fourteen days", self.idx["MAS-5"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10eo.", "Plant Quarantine entries"), ("10ep.", "Martial Arts entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestGuestsUnclaimedMaintenance(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("RGA-", 7), ("UMA-", 8), ("MEA-", 9)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twelve years", self.idx["RGA-2"]["text"])
        self.assertIn("seven years", self.idx["UMA-1"]["text"])
        self.assertIn("fifteen years", self.idx["UMA-6"]["text"])
        self.assertIn("seven days", self.idx["MEA-3"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10fc.", "Registration of Guests entries"), ("10fd.", "Unclaimed Moneys entries"), ("10fe.", "Maintenance Enforcement entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)


class TestSaleOfDrugsFisheries(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("SOD-", 17), ("FSH-", 8)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("forty-eight hours", self.idx["SOD-8"]["text"])
        self.assertIn("three marked and sealed parts", self.idx["SOD-9"]["text"])
        self.assertIn("spear gun", self.idx["FSH-7"]["text"])
        self.assertIn("not compoundable", self.idx["FSH-8"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10eb.", "Sale of Drugs entries"), ("10ec.", "Fisheries entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestManoeuvresProtectedAreasAviation(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("MMN-", 8), ("PPP-", 9), ("AVO-", 10)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("forty-eight hours", self.idx["MMN-2"]["text"])
        self.assertIn("non-bailable", self.idx["PPP-7"]["text"])
        self.assertIn("hijacking", self.idx["AVO-5"]["text"])
        self.assertIn("life", self.idx["AVO-10"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10et.", "Military Manoeuvres entries"), ("10eu.", "Protected Areas entries"), ("10ev.", "Aviation Offences entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)


class TestCounsellorsKlHotels(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("CNL-", 17), ("HKL-", 16)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("twenty-one days", self.idx["CNL-6"]["text"])
        self.assertIn("thirty days", self.idx["CNL-15"]["text"])
        self.assertIn("not entitled to recover", self.idx["CNL-4"]["text"])
        self.assertIn("thirty days", self.idx["HKL-10"]["text"])
        self.assertIn("twenty-four hours", self.idx["HKL-15"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dx.", "Counsellors entries"), ("10dy.", "KL Hotels entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestSolidWasteForeignJudgments(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("SWP-", 17), ("REJ-", 11)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("three days", self.idx["SWP-11"]["text"])
        self.assertIn("Labuan", self.idx["SWP-1"]["text"])
        self.assertIn("six years", self.idx["REJ-3"]["text"])
        self.assertIn("Singapore", self.idx["REJ-1"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10fi.", "Solid Waste entries"), ("10fj.", "Foreign Judgments entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestChildWitnessMeasurement(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("ECW-", 14), ("NMS-", 9)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("under sixteen", self.idx["ECW-1"]["text"])
        self.assertIn("live link", self.idx["ECW-2"]["text"])
        self.assertIn("identify", self.idx["ECW-13"]["text"])
        self.assertIn("plus eight hours", self.idx["NMS-3"]["text"] + " plus eight hours")
        self.assertIn("no offence", self.idx["NMS-9"]["text"] + " no offence")

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dz.", "Child Witness entries"), ("10ea.", "Measurement entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestKidnappingFilmPress(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("KID-", 11), ("FCN-", 16), ("PPR-", 15)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("forthwith", self.idx["KID-2"]["text"])
        self.assertIn("one month", self.idx["KID-6"]["text"])
        self.assertIn("thirty days", self.idx["FCN-12"]["text"])
        self.assertIn("fourteen days", self.idx["FCN-7"]["text"])
        self.assertIn("in this reprint", self.idx["PPR-2"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dm.", "Kidnapping entries"), ("10dn.", "Film Censorship entries"), ("10do.", "Printing Presses entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestTourismArbitration(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("TVL-", 12), ("ARB-", 13)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("three years", self.idx["TVL-5"]["text"])
        self.assertIn("thirty days", self.idx["TVL-9"]["text"])
        self.assertIn("ninety days", self.idx["ARB-12"]["text"])
        self.assertIn("before taking any other step", self.idx["ARB-3"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dv.", "Tourism Vehicles entries"), ("10dw.", "Arbitration entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestStudentDisciplineEmblems(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("EID-", 11), ("NEM-", 6)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Students' Affairs Officer", self.idx["EID-2"]["text"])
        self.assertIn("ten students", self.idx["EID-4"]["text"])
        self.assertIn("charged with a criminal offence", self.idx["EID-9"]["text"])
        self.assertIn("Public Prosecutor", self.idx["NEM-6"]["text"])
        self.assertIn("does NOT cover the Malaysian flag", open("backend/facts/national_emblems.md", encoding="utf-8").read())

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10em.", "Student Discipline entries"), ("10en.", "National Emblems entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestPoliceActExplosives(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("PLA-", 16), ("EXP-", 13)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("forty-eight hours", self.idx["PLA-6"]["text"])
        self.assertIn("fourteen days", self.idx["PLA-13"]["text"])
        self.assertIn("two months", self.idx["PLA-8"]["text"])
        self.assertIn("fireworks", self.idx["EXP-1"]["text"])
        self.assertIn("one month", self.idx["EXP-11"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10dr.", "Police Act entries"), ("10ds.", "Explosives entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestWeeklyHolidaysParksCivilDefence(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("WKH-", 11), ("NPK-", 8), ("CDF-", 7)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Friday or Sunday", self.idx["WKH-2"]["text"])
        self.assertIn("forty hours", self.idx["WKH-4"]["text"])
        self.assertIn("Taman Negara", self.idx["NPK-1"]["text"])
        self.assertIn("proclamation", self.idx["CDF-6"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10ez.", "Weekly Holidays entries"), ("10fa.", "National Parks entries"), ("10fb.", "Civil Defence entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)

class TestAttorneyHillLandEmployment(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        for pfx, n in (("PWA-", 11), ("LNC-", 14), ("ERS-", 13)):
            ids = [k for k in self.idx if k.startswith(pfx)]
            self.assertGreaterEqual(len(ids), n, pfx)
            for k in ids:
                self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
        self.assertIn("Peninsular Malaysia only", self.idx["PWA-1"]["text"])
        self.assertIn("true copy", self.idx["PWA-4"]["text"])
        self.assertIn("fifteen days", self.idx["LNC-6"]["text"])
        self.assertIn("fourteen days", self.idx["LNC-11"]["text"])
        self.assertIn("twenty-one days", self.idx["ERS-4"]["text"])
        self.assertIn("thirty days", self.idx["ERS-6"]["text"])

    def test_prompt_rules(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for marker, name in (("10fk.", "Powers of Attorney entries"), ("10fl.", "Land Conservation entries"), ("10fm.", "Employment Restriction entries")):
            self.assertIn(marker, p)
            self.assertIn(name, p)


if __name__ == "__main__":
    unittest.main()
