# Audit 06: Quick exit really erases a kept answer (real browser check)

Result on 16 Dec 2026, against `main` at `cad7f60`: **PASS**. Before Kevin's fix (`d0a8d8b`) the saved answer
survived Quick exit; after it, the saved answer is deleted before the page leaves.

How it was checked: a headless Chromium page on a secure origin, running the same logic as `frontend/index.html`
(`canKeep`, `vault`, the Keep button's encrypt-and-save, and the new Quick-exit handler near line 1237). The only
change is that `location.replace(...)` is replaced by a flag, so the test page does not navigate away.

To repeat it with Playwright (any secure origin works, here a fake one served by `page.route`):

1. Save an encrypted answer into IndexedDB database `hakaku-keep`, store `kv`, key `last`, the same way the
   Keep button does, and set `sessionStorage['hakaku-state']`.
2. Run the Quick-exit steps: clear session and local storage, delete `last` from the vault, then leave.
3. Read `last` again. Expected: nothing there. Session storage is empty.

Observed: `savedBefore: true`, `finishedHow: "delete-completed"`, `keptStillThereAfter: false`,
`sessionStorageCleared: true`.

Not covered by this check: the real page's full script (it was not loaded as a whole), Safari or Firefox, and
private-browsing modes where IndexedDB is unavailable (then `canKeep()` is false and Quick exit simply leaves).
