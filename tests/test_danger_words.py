"""The emergency boxes are word lists in the page: check them against real ways people describe danger."""
import json
import os
import re
import shutil
import subprocess
import unittest

PAGE = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
MUST = {
    "DG": ["My brother was killed in a fight", "My uncle forced himself on me when I was 12",
           "Her teacher touches her private parts", "there is no point living anymore", "I am thinking of ending it all",
           "Saya tak mahu hidup lagi", "saya diterajang", "badan saya lebam", "我不想活了", "我丈夫经常打人",
           "last night he push me to the wall", "Along kata nak bakar kedai saya", "saya tak boleh keluar dari hostel",
           "My friend took too many pills", "高利贷说要放火烧我的店"],
    "AB": ["My husband hits me", "My neighbour locks her toddler alone", "Suami saya pukul saya",
           "my husband angry again, last night he push me", "anak dia tinggalkan dia sorang", "குழந்தை அழுகிறது, அடிக்கிறார்"],
    "SC": ["I transferred RM20,000 to a stranger", "I banked in RM5000 to a seller", "I gave my TAC"],
}
QUIET = ["My employer has not paid my salary", "My landlord refuses to return my deposit",
         "My boss pushed me to resign", "Saya tak boleh keluar duit dari bank", "My follower count dropped"]


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestDangerWords(unittest.TestCase):
    def test_boxes_show_for_danger_and_stay_hidden_otherwise(self):
        with open(PAGE, encoding="utf-8") as f:
            lists = "\n".join(re.findall(r"^var (?:DG|SC|AB)=new RegExp\(.*$", f.read(), re.M))
        script = lists + "\nvar m=%s,q=%s,bad=[];Object.keys(m).forEach(function(k){m[k].forEach(function(t){" % (
            json.dumps(MUST), json.dumps(QUIET)) + (
            "if(!eval(k).test(t))bad.push(k+': '+t)})});q.forEach(function(t){if(DG.test(t)||SC.test(t)||AB.test(t))"
            "bad.push('false alarm: '+t)});console.log(JSON.stringify(bad))")
        run = subprocess.run(["node"], input=script, capture_output=True, encoding="utf-8", timeout=60, check=True)
        self.assertEqual(json.loads(run.stdout), [])


if __name__ == "__main__":
    unittest.main()
