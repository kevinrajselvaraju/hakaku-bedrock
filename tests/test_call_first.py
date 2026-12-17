"""Emergency numbers show only after the answer arrives, as a red "Call first" block with what to say on the call."""
import json
import os
import re
import shutil
import subprocess
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
    PAGE = f.read()

FAKE_DOM = """
function El(tag){this.tag=tag;this.children=[];this.attrs={};this.style={};this.textContent='';this.hidden=false}
El.prototype.appendChild=function(c){this.children.push(c);return c};
El.prototype.setAttribute=function(k,v){this.attrs[k]=v};
Object.defineProperty(El.prototype,'firstChild',{get:function(){return this.children[0]||null}});
var box=new El('div');var $=function(){return box};
var document={createElement:function(t){return new El(t)}};
var t=JSON.parse(process.argv[1]);var e=JSON.parse(process.argv[2]);
"""


class TestCallFirst(unittest.TestCase):
    def test_nothing_appears_while_typing(self):
        for gone in ('id="dangerBox"', 'id="welfareBox"', 'id="scamBox"', "addEventListener('input',function(){$('dangerBox')"):
            self.assertNotIn(gone, PAGE)
        self.assertIn('<div id="callFirst" hidden></div>', PAGE)

    def test_the_words_are_checked_when_the_button_is_pressed_and_the_block_is_drawn_with_the_answer(self):
        send = PAGE[PAGE.index("function send(ask)"):PAGE.index("function askPlain")]
        self.assertIn("sentEmerg=window.emergOf(s)", send)
        render = PAGE[PAGE.index("function render(d,sample)"):PAGE.index("var dl=d.deadline||{}")]
        self.assertIn("drawCallFirst(", render)

    def test_every_language_has_the_steps(self):
        for key, count in (("cf999", 4), ("cf15999", 3), ("cf997", 4)):
            lists = re.findall(key + r":(\[[^\]]+\])", PAGE)
            self.assertEqual(len(lists), 4, key)
            for one in lists:
                self.assertEqual(len(json.loads(one)), count, key)
        for key in ("cfT", "cfSay"):
            self.assertEqual(len(re.findall(key + r':"[^"]+"', PAGE)), 4, key)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_the_block_lists_only_the_numbers_that_match(self):
        src = PAGE[PAGE.index("function drawCallFirst"):PAGE.index("function render(d,sample)")]
        t = {"cfT": "Call first", "cfSay": "Say", "danger": "d", "welfareNote": "w", "scamNote": "s", "call999": "Call 999",
             "call15999": "Call 15999", "call997": "Call 997", "cf999": ["a"], "cf15999": ["b", "c"], "cf997": ["d"]}
        script = FAKE_DOM + src + "\ndrawCallFirst(e,t);console.log(JSON.stringify({hidden:box.hidden,hrefs:box.children.map(function(c){return c.children[2].attrs.href||c.children[2].href}),items:box.children.map(function(c){return c.children[4].children.length})}))"
        for flags, hrefs, items, hidden in (
                ({"danger": True, "welfare": False, "scam": False}, ["tel:999"], [1], False),
                ({"danger": True, "welfare": True, "scam": False}, ["tel:999", "tel:15999"], [1, 2], False),
                ({"danger": False, "welfare": False, "scam": True}, ["tel:997"], [1], False),
                ({"danger": False, "welfare": False, "scam": False}, [], [], True), (None, [], [], True)):
            run = subprocess.run(["node", "-e", script, json.dumps(t), json.dumps(flags)], capture_output=True, encoding="utf-8", timeout=60, check=True)
            got = json.loads(run.stdout)
            self.assertEqual((got["hrefs"], got["items"], got["hidden"]), (hrefs, items, hidden), flags)


if __name__ == "__main__":
    unittest.main()
