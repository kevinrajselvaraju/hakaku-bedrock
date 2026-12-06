// Light or dark: runs in the head so the page never flashes the wrong colours.
// The choice is kept on this device only (localStorage "hakaku_theme"); with no choice the device setting is used.
(function () {
  'use strict';
  var KEY = 'hakaku_theme';
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) { /* storage blocked */ }
  var mode = saved === 'light' || saved === 'dark' ? saved
    : (window.matchMedia && matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
  var root = document.documentElement;
  root.setAttribute('data-theme', mode);
  root.style.colorScheme = mode;
  window.hakakuTheme = {
    get: function () { return root.getAttribute('data-theme'); },
    set: function (m) {
      m = m === 'light' ? 'light' : 'dark';
      root.setAttribute('data-theme', m);
      root.style.colorScheme = m;
      try { localStorage.setItem(KEY, m); } catch (e) { /* storage blocked */ }
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute('content', m === 'light' ? '#f4f7fb' : '#0B1D33');
      document.dispatchEvent(new CustomEvent('hakaku:theme', { detail: m }));
    }
  };
})();
