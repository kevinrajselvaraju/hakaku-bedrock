# Test results, 16 December 2026, 16:34

Run on the version on `main` (`bda0ba9`, the same app code as the live site). The output below is as printed.

| Check | Result |
| --- | --- |
| Automated unit tests | 616 ran: 615 passed, 1 skipped |
| Lint (ruff) | Passed |
| Eval case files | 63 cases valid |
| Smoke test on the live API | 4 of 4 passed |
| Full evaluation, 63 cases | 98% passed, 98% with a source, 8.4 s average (run earlier on 16 December, before the last backend fixes) |

## Output
```
=== Unit tests
Ran 616 tests in 28.560s
OK (skipped=1)
=== Lint
All checks passed!
=== Eval case files
63 cases OK
=== Smoke test, live API
ok   health
ok   work
ok   gig
ok   renting
=== Last full evaluation (frontend/trust.json)
{'run_date': '2026-12-16', 'cases': 63, 'pass_rate': 0.984, 'citation_rate': 0.983, 'avg_latency_ms': 8444, 'model': 'global.anthropic.claude-haiku-5-5', 'source': 'local handler'}
```

## Checks on GitHub for every merge
![GitHub checks on main, all passing](tests-github-checks.jpg)

## Evaluation shown on the live Transparency page
![63 test cases, 98% passed](tests-evaluation.jpg)
