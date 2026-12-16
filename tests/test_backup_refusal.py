"""A backup model takes over when a model cannot be reached, never when it replied without an answer."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

try:
    import app
except ImportError:  # boto3 is not installed
    app = None


@unittest.skipUnless(app, "boto3 is not installed")
class TestBackupsNeverOverruleARefusal(unittest.TestCase):
    def run_with(self, error):
        with mock.patch.object(app, "call_model", side_effect=error) as call, mock.patch("builtins.print"):
            with self.assertRaises(Exception) as caught:
                app.analyse("system", "user")
        return [c.args[0] for c in call.call_args_list], caught.exception

    def test_a_reply_without_an_answer_stops_at_that_model(self):
        models, error = self.run_with(ValueError("no tool call"))
        self.assertEqual(models, [app.MODEL_ID, app.MODEL_ID])
        self.assertIsInstance(error, app.Blocked)

    def test_an_unreachable_model_still_uses_the_backups(self):
        models, error = self.run_with(ConnectionError())
        self.assertEqual(models, [app.MODEL_ID, app.MODEL_ID, *app.BACKUP_MODEL_IDS])
        self.assertIsInstance(error, RuntimeError)


if __name__ == "__main__":
    unittest.main()
