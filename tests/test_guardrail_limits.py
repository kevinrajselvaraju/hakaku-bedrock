import os
import re
import unittest

TEMPLATE = os.path.join(os.path.dirname(__file__), "..", "infra", "template.yaml")


class GuardrailLimits(unittest.TestCase):
    def test_topic_definitions_fit_bedrock(self):
        # Bedrock rejects a topic definition over 200 characters, and the whole deploy rolls back.
        with open(TEMPLATE, encoding="utf-8") as f:
            found = re.findall(r"^ +Definition: (.+?)\s*$", f.read(), re.M)
        self.assertTrue(found)
        for text in found:
            self.assertLessEqual(len(text), 200, text)
