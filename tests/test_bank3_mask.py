"""Case bank 3, family 1: generated personal details placed in many different sentences, in four languages (backend/mask.py).

Each row plants one detail (an IC number, a phone number, a card, an email, a passport, an account, a name, an address) inside
a different sentence and checks it is hidden. Each benign row plants a number-like token that is NOT private (an amount, a date,
a percentage, a time) and checks it is left alone. Rows are generated from a fixed seed, are all different, and the correct result
is known by construction.

Known gap, recorded as a class: a phone number or a titled name written straight after a Chinese character is not masked, because
Chinese has no spaces and the mask does not match after a "word" character. Those rows are checked as a class; when the mask is
fixed that check fails and the class entry should be removed.
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402
import mask  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")
GAP_KINDS = {"phone", "landline", "title"}  # not masked straight after a Chinese character


def secret_rows(n):
    rows = []
    for i, (kind, secret, must_not) in enumerate(g.secrets(g.rng("mask-secrets"), n)):
        lang = g.LANGS[i % 4]
        template = g.rng(f"ctx{i}").choice(g.CONTEXT[lang])
        text = template.replace("{S}", secret)
        before = text[: text.index(secret) - 0][-1:] if secret in text else ""
        rows.append((f"{kind}/{lang}/{i}", kind, lang, text, must_not, bool(CJK.search(before)), template))
    seen, out = set(), []
    for row in rows:
        if row[3] not in seen:
            seen.add(row[3])
            out.append(row)
    return out


def benign_rows(n):
    rows = []
    for i, (kind, token) in enumerate(g.benign(g.rng("mask-benign"), n)):
        lang = g.LANGS[i % 4]
        template = g.rng(f"bctx{i}").choice(g.BENIGN_CONTEXT[lang])
        rows.append((f"{kind}/{lang}/{i}", kind, lang, template.replace("{B}", token), token))
    seen, out = set(), []
    for row in rows:
        if row[3] not in seen:
            seen.add(row[3])
            out.append(row)
    return out


SECRETS = secret_rows(430)
BENIGN = benign_rows(210)


class TestPlantedDetailsAreHidden(unittest.TestCase):
    def test_every_row_is_different(self):
        self.assertEqual(len({r[3] for r in SECRETS}), len(SECRETS))
        self.assertGreaterEqual(len(SECRETS), 420)

    def test_all_kinds_and_languages_are_present(self):
        self.assertEqual({r[2] for r in SECRETS}, set(g.LANGS))
        self.assertGreaterEqual(len({r[1] for r in SECRETS}), 13)

    def test_the_detail_does_not_survive(self):
        for cid, kind, lang, text, must_not, adjacent_cjk, _template in SECRETS:
            if kind in GAP_KINDS and adjacent_cjk:
                continue  # the class below
            with self.subTest(cid):
                out = mask.mask(text)
                for piece in must_not:
                    self.assertNotIn(piece, out, f"{text!r} -> {out!r}")

    def test_masking_twice_changes_nothing(self):
        for cid, kind, lang, text, must_not, adjacent_cjk, _template in SECRETS[::3]:
            with self.subTest(cid):
                once = mask.mask(text)
                self.assertEqual(mask.mask(once), once)

    def test_the_sentence_around_the_detail_stays(self):
        """Only the detail is replaced: the template's own text, split at the detail, is still in the output, in order."""
        for i, (cid, kind, lang, text, must_not, adjacent_cjk, template) in enumerate(SECRETS):
            if i % 4 or (kind in GAP_KINDS and adjacent_cjk):
                continue
            head, _, tail = template.partition("{S}")
            with self.subTest(cid):
                out = mask.mask(text)
                if len(head.strip()) >= 6:
                    self.assertTrue(out.startswith(head[:6]), (head, out))
                if len(tail.strip()) >= 6:
                    self.assertTrue(out.endswith(tail.strip()[-6:]), (tail, out))

    def test_known_gap_a_number_or_name_straight_after_a_chinese_character_is_not_masked(self):
        rows = [r for r in SECRETS if r[1] in GAP_KINDS and r[5]]
        self.assertGreaterEqual(len(rows), 25)
        leaked = [r for r in rows if any(p in mask.mask(r[3]) for p in r[4])]
        # measured when written: 43 of 44 leak (the one that did not was caught by the long-digit-run rule by chance)
        self.assertGreaterEqual(len(leaked) / len(rows), 0.9, "the gap is closed or mostly closed: remove GAP_KINDS and test every row")
        self.assertTrue(all(r[2] == "zh" for r in rows))


class TestBenignNumbersAreLeftAlone(unittest.TestCase):
    def test_every_row_is_different(self):
        self.assertEqual(len({r[3] for r in BENIGN}), len(BENIGN))
        self.assertGreaterEqual(len(BENIGN), 200)

    def test_nothing_is_replaced(self):
        for cid, kind, lang, text, token in BENIGN:
            with self.subTest(cid):
                self.assertEqual(mask.mask(text), text)

    def test_every_kind_of_benign_token_is_present(self):
        self.assertGreaterEqual(len({r[1] for r in BENIGN}), 14)


if __name__ == "__main__":
    unittest.main()
