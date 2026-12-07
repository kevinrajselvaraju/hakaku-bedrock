# Making the README screenshots and social preview

These use headless Microsoft Edge (or Chrome) that is already on most computers. No package is installed.

Start the site locally first:

```
python -m http.server 8123 --directory frontend
```

Then, from the repository root:

```
python tools/screenshots.py
```

It writes `home`, `answer` and `laws` at 375 x 812 (phone) and 1440 x 900 (desktop) into `docs/screenshots/`. It uses headless Microsoft Edge through its DevTools port (set `EDGE` to another Chromium browser if needed), skips the intro and tour, taps the **Work** example for the answer, waits for animations to finish, and hides the scrollbar so the page fills the frame.

Social preview (1280 x 640): put `docs/banner.svg` inside a 1280 x 640 page and take a screenshot with `--window-size=1280,640`, then save it as `docs/social-preview.png`.

