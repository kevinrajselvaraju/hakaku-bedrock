import os
import re
import unittest

TEMPLATE = os.path.join(os.path.dirname(__file__), "..", "infra", "template.yaml")


class GuardrailLimits(unittest.TestCase):
    def setUp(self):
        with open(TEMPLATE, encoding="utf-8") as f:
            self.template = f.read()

    def test_no_denied_topics_because_they_blocked_abuse_victims(self):
        self.assertNotIn("TopicPolicyConfig:", self.template)

    def test_the_prompt_attack_and_personal_data_filters_stay(self):
        for part in ("Type: PROMPT_ATTACK", "SensitiveInformationPolicyConfig:", "Name: malaysian-ic", "Name: bank-account"):
            self.assertIn(part, self.template)

    def test_topic_definitions_fit_bedrock(self):
        # Bedrock rejects a topic definition over 200 characters, and the whole deploy rolls back.
        for text in re.findall(r"^ +Definition: (.+?)\s*$", self.template, re.M):
            self.assertLessEqual(len(text), 200, text)


if __name__ == "__main__":
    unittest.main()
