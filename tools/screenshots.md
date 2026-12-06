# Making the README screenshots and social preview

These use headless Microsoft Edge (or Chrome) that is already on most computers. No package is installed.

Start the site locally first:

```
python -m http.server 8123 --directory frontend
```

Then, from the repository root (PowerShell):

```
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
& $edge --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=7000 --window-size=375,812  --screenshot="$PWD\docs\screenshots\home-375.png"   http://localhost:8123/
& $edge --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=7000 --window-size=1440,900 --screenshot="$PWD\docs\screenshots\home-1440.png"  http://localhost:8123/
& $edge --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=7000 --window-size=375,812  --screenshot="$PWD\docs\screenshots\laws-375.png"   http://localhost:8123/laws.html
& $edge --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=7000 --window-size=1440,900 --screenshot="$PWD\docs\screenshots\laws-1440.png"  http://localhost:8123/laws.html
```

`--virtual-time-budget=7000` lets the 3-second intro finish before the picture is taken. The "New here? Take a tour" card in the corner is real: it appears on a first visit.

Social preview (1280 x 640): put `docs/banner.svg` inside a 1280 x 640 page and take a screenshot with `--window-size=1280,640`, then save it as `docs/social-preview.png`.

The answer screen is not captured here because it needs a typed case. Take it by hand with `?demo=1`.
