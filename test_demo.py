"""Offline smoke tests. Run python -m unittest test_demo."""
import os
import unittest
from unittest.mock import patch
from pathlib import Path
from streamlit.testing.v1 import AppTest

class DemoTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"COMPASS_API_KEY": ""})
        env.start()
        self.addCleanup(env.stop)
        self.app = AppTest.from_file(str(Path(__file__).with_name("app.py"))).run()
        self.assertFalse(self.app.exception)

    def ask(self, question):
        self.app.chat_input[0].set_value(question).run()
        self.assertFalse(self.app.exception)
        key = self.app.selectbox[0].value
        return next(v[-1] for k,v in self.app.session_state["threads"].items() if k.startswith(key))

    def test_summary(self):
        self.assertEqual(self.ask("低分评论主要有哪些顾虑？")["context"]["cited"], [101,102])
        self.assertIn("#101",self.ask("有哪些原文证据？")["content"])

    def test_live(self):
        self.assertEqual(self.ask("还有库存吗？")["context"]["ids"], [])

    def test_search(self):
        self.assertIn("2 条",self.ask("多少条提到打滑？")["content"])
        self.app.selectbox[0].select("DEMO-B").run()
        self.assertIn("2 条",self.ask("多少条提到漏水？")["content"])

if __name__=="__main__":
    unittest.main()
