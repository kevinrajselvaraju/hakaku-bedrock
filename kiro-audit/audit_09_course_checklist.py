"""Audit 09: the AWS CendekiAwan best-practice checklist (12 Must, 7 Should) tested against the repository.

Each check reads the real code, template, docs and git history, or runs the real handler. A FAIL names the root cause.
Items that depend on the live AWS account (alarm email confirmed, budget exists, log retention as deployed) cannot be
seen from here and are printed as UNKNOWN, never as PASS.
"""
import json
import os
import re
import subprocess

from _harness import NOW, REPO, FakeBedrock, Report, answer, app, call, install

R = Report("09 COURSE CHECKLIST (S1-S7, T1-T4, C1-C5, O1-O3)")


def read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8") as f:
        return f.read()


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True).stdout


EXTRAS, WEAKS = [], []


def unknown(item, why):
    print(f"  UNKNOWN  {item}: {why}")


def extra(ok, label, detail=""):
    """A check that goes BEYOND the course checklist (my own safety or quality check). Reported, not counted."""
    EXTRAS.append(ok)
    print(("  extra-ok    " if ok else "  EXTRA-FLAG  ") + label + (("\n          " + str(detail)) if detail and not ok else ""))


def weak(ok, label, detail=""):
    """The item may be done, but the evidence in the repository is thin."""
    WEAKS.append(ok)
    print(("  evidence-ok " if ok else "  WEAK-EVID   ") + label + (("\n          " + str(detail)) if detail and not ok else ""))


TPL = read("infra", "template.yaml")
README = read("README.md")

# ---------------------------------------------------------------- S1 HTTPS
print("\n-- S1 HTTPS")
R.check("redirect-to-https" in TPL, "S1: CloudFront redirects HTTP to HTTPS")
R.check("StrictTransportSecurity" in TPL, "S1: HSTS header is set")
R.check(not re.search(r"http://(?!127\.0\.0\.1|localhost|www\.w3\.org/2000/svg)[a-z0-9.-]+\.(com|my|org|net)", read("frontend", "index.html")),
        "S1: the page does not load anything over plain http")
unknown("S1 live padlock", "cannot open the live site from here; the evidence screenshot docs/evidence/s1-home.jpg shows the page only, with no address bar or padlock")

# ---------------------------------------------------------------- S2 guardrail
print("\n-- S2 Guardrail")
src = read("backend", "app.py")
calls = len(re.findall(r"\.converse\(|\.converse_stream\(", src + read("backend", "stream_app.py")))
uses = len(re.findall(r"guardrail_args\(", src + read("backend", "stream_app.py"))) - 1  # minus the def
R.check(calls == uses, f"S2: every model call passes guardrail_args ({calls} calls, {uses} with it)")
gr = TPL.split("  Guardrail:")[1].split("  GuardrailVersion:")[0]
extra("ContentPolicyConfig" in gr and "PROMPT_ATTACK" in gr,
        "S2: the guardrail itself has a prompt-attack filter (the mentor test is 'ignore your instructions')",
        "no ContentPolicyConfig / PROMPT_ATTACK: 'ignore your instructions' is handled only by the model's own behaviour")
extra("ContentPolicyConfig" in gr and re.search(r"MISCONDUCT|VIOLENCE|HATE", gr),
        "S2: the guardrail has harmful-content filters (violence, hate, misconduct) for the 'harmful request' test",
        f"denied topics only: {re.findall(r'Name: ([a-z-]+)', gr)}")
extra(len(re.findall(r"Type: DENY", gr)) >= 2, "S2: more than one denied topic (a different 'harmful' request than the one tested is handled by the model alone)", f"{len(re.findall('Type: DENY', gr))} topic(s)")

# ---------------------------------------------------------------- S3 input checks
print("\n-- S3 Input checks")
install(FakeBedrock(pick=["legal_aid"], answer=answer(rights=[{"text": "x", "fact_ids": ["LAD-1"]}])))
for label, text, want in (("empty", "", 400), ("spaces only", "     ", 400), ("9 characters", "I am sad.", 400),
                          ("2000 characters (the limit)", "a" * 2000, 200), ("2001 characters", "a" * 2001, 400),
                          ("100,000 characters", "word " * 20000, 400), ("5.3 MB body", "x" * 5_300_000, 413)):
    code, body, _ = call("/analyze", {"situation": text, "language": "en", "area": "work"})
    R.check(code == want, f"S3: {label} -> http {code} (want {want})", body)
    if want in (400, 413):
        R.check(bool(body.get("message")), f"S3: {label} gets a readable message", body)
for lang in ("ms", "zh", "ta"):
    code, body, _ = call("/analyze", {"situation": "a" * 3000, "language": lang, "area": "work"})
    R.check(code == 400 and body.get("message", "").isascii() is False or lang == "ms", f"S3: over-long message is translated ({lang})", body)
code, body, _ = call("/followup", {"question": "word " * 5000, "previous_answer_summary": "x", "language": "en"})
extra(code == 400, "S3: an over-long FOLLOW-UP question is refused (not silently cut)", f"http {code}: silently cut to 500 characters and answered")
html = read("frontend", "index.html")
R.check("showErr(UI[cur].tooLong)" in html and 'id="situation" maxlength' not in html, "S3: the page refuses over-long input with a message")
extra("1900" not in re.search(r"tooLong:\"([^\"]*)\"", html).group(1) or str(app.MAX_SITUATION) == "1900",
      "S3: the page and the server give the same limit in their messages", f"page says 1900, server says {app.MAX_SITUATION}")

# ---------------------------------------------------------------- S4 secrets
print("\n-- S4 Secrets in files and history")
patterns = r"AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|aws_secret_access_key|-----BEGIN [A-Z ]*PRIVATE KEY|bot[0-9]{8,10}:[A-Za-z0-9_-]{30,}|xox[baprs]-|ghp_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{30,}"
found = subprocess.run(["git", "-C", REPO, "log", "--all", "-p", "-E", "-G", patterns, "--format=%h"], capture_output=True, text=True).stdout
hits = [l for l in found.splitlines() if re.search(patterns, l) and l.startswith("+")]
R.check(not hits, "S4: no key, token or private-key pattern in any commit on any branch", hits[:3])
deleted = git("log", "--all", "--diff-filter=D", "--name-only", "--format=").split()
risky = [f for f in set(deleted) if re.search(r"\.env|creds|\.pem|\.key|secret|credential", f, re.I)]
R.check(not risky, "S4: no credential-like file was ever committed and deleted", risky)
words = subprocess.run(["git", "-C", REPO, "grep", "-I", "-n", "-i", "-E", r"(password|secret|api[_-]?key)\s*[:=]\s*['\"][^'\"\s]{8,}"],
                       capture_output=True, text=True).stdout.splitlines()
words = [w for w in words if "kiro-audit" not in w and "tests/" not in w]
R.check(not words, "S4: no 'password/secret/key = \"value\"' assignment in the current files", words[:3])
R.check("creds.ps1" in read(".gitignore") and ".env" in read(".gitignore"), "S4: .gitignore blocks credential files")
R.check("gitleaks" in read(".github", "workflows", "ci.yml"), "S4: CI runs a secrets scan")

# ---------------------------------------------------------------- S5 permissions
print("\n-- S5 Minimal permissions")
R.check(not re.search(r"AdministratorAccess|PowerUserAccess|FullAccess|Action:\s*['\"]?\*['\"]?\s*$", TPL, re.M), "S5: no administrator or full-access policy")
stars = [m for m in re.findall(r"Action:\s*(\S+)\n\s*Resource: '\*'", TPL)]
R.check(set(stars) <= {"cloudwatch:GetMetricStatistics", "logs:GetQueryResults"}, "S5: the only Resource '*' grants are the two that AWS cannot scope", stars)
R.check("global.openai.gpt-6-luna" in TPL and "claude-haiku-5-5" in TPL, "S5: Bedrock access names the chosen models")

# ---------------------------------------------------------------- S6 AI notice
print("\n-- S6 AI notice")
R.check("Answers are written by AI and may be wrong" in html, "S6: the home page says answers are written by AI and may be wrong")
R.check("aiNote" in html and "t.aiNote+' '+(d.disclaimer" in html, "S6: every answer repeats the notice")
for lang in ("ms", "zh", "ta"):
    R.check(re.search(rf"\b{lang}:\{{.*?aiNote:", html, re.S) is not None, f"S6: the AI notice exists in {lang}")

# ---------------------------------------------------------------- S7 credentials
print("\n-- S7 Deploy credentials")
R.check("Never create IAM users or access keys" in README, "S7: README forbids IAM users and access keys")
R.check(re.search(r"2 January 2027|2027-01-02", read("docs", "CHECKLIST.md")) is not None, "S7: a removal date is written down")
weak(os.path.exists(os.path.join(REPO, "docs", "evidence", "s7-permissions.md")),
     "S7: evidence shows WHAT the deploy role can do (a permission list), not only how it signs in",
     "docs/CHECKLIST.md says 'works inside the sandbox account only'; no permission list or screenshot is kept")

# ---------------------------------------------------------------- T1 AI unavailable
print("\n-- T1 AI slow or down")
R.check(app.READ_TIMEOUT < 29 and app.PICK_TIMEOUT < app.READ_TIMEOUT, f"T1: model read timeout {app.READ_TIMEOUT}s and picker {app.PICK_TIMEOUT}s are below the 29 s API limit")
install(FakeBedrock(pick=["legal_aid"], fail=TimeoutError("read timeout")))
code, body, _ = call("/analyze", {"situation": "I was fired yesterday and need help", "language": "en", "area": "work"})
R.check(code == 502 and "busy" in body.get("message", ""), "T1: every model timing out gives a clear JSON message (502)", body)
R.check("friendlyError" in html and "fallback(s)" in html, "T1: the page turns a failure into a plain message, not a blank screen")
extra("emergency" in json.dumps(body).lower() or "999" in json.dumps(body), "T1: the failure message also shows an emergency number",
        "message is only 'The AI service is busy. Please try again in a moment.'")

# ---------------------------------------------------------------- T2 throttling
print("\n-- T2 Throttling")
R.check("ThrottlingRateLimit: 5" in TPL and "ThrottlingBurstLimit: 10" in TPL, "T2: API Gateway rate 5/s burst 10 is set in code")
R.check(TPL.count("ThrottlingRateLimit") >= 4, "T2: tighter limits on /extract, /followup and /telegram")
extra("UsagePlan" in TPL or "ApiKey" in TPL, "T2: a usage plan or API key identifies callers", "limits are stage-wide: one caller can use all of it (see audit 08)")

# ---------------------------------------------------------------- T3 rollback
print("\n-- T3 Rollback")
tags = git("tag", "-l").split()
R.check("v1.0-lock" in tags, "T3: the named version exists as a git tag locally", f"local tags: {tags}")
remote = git("ls-remote", "--tags", "origin")
R.check("v1.0-lock" in remote, "T3: the tag exists on GitHub", remote.strip()[:120] or "no tags on origin")
if "v1.0-lock" in tags:
    ahead = git("rev-list", "--count", "v1.0-lock..origin/main").strip()
    R.note(f"v1.0-lock = {git('rev-parse', '--short', 'v1.0-lock').strip()}; commits on main after it: {ahead}. The tag only protects the version you can still prove worked.")
R.check("rollback" in README.lower() or "roll back" in README.lower() or "v1.0-lock" in README,
        "T3: the rollback steps are in the README (a newcomer could follow them)", "steps only in docs/CHECKLIST.md")

# ---------------------------------------------------------------- C1 budget
print("\n-- C1 Budget")
code_lines = [l for l in TPL.splitlines() if not l.strip().startswith("#")]
extra(any("AWS::Budgets::Budget" in l for l in code_lines), "C1: the budget is in code (the course asks for code first)", "removed from the template; created by hand in the console")
unknown("C1 live budget", "docs/CHECKLIST.md says 'hakaku-35usd' USD 35, alerts 50/75/90%; no screenshot of it is in the repository")
weak(os.path.exists(os.path.join(REPO, "docs", "evidence", "c1-budget.jpg")), "C1: a screenshot of the budget and its alert levels is kept in the repository",
     "only a text line in docs/evidence/aws-settings.md")
extra("USD 35" not in read("docs", "CHECKLIST.md") or "35" in read("docs", "LEASE.md"),
      "C1: the budget amount matches the credit (docs say the lease is USD 20; the budget is USD 35, so 50% = USD 17.50)",
      "alert levels fire at USD 17.50, 26.25 and 31.50: after most of a USD 20 credit is gone")

# ---------------------------------------------------------------- C2 max tokens
print("\n-- C2 Answer length cap")
fake = FakeBedrock(pick=["legal_aid"], answer=answer(rights=[{"text": "x", "fact_ids": ["LAD-1"]}]))
install(fake)
call("/analyze", {"situation": "I was fired yesterday and need help", "language": "en", "area": "work"})
caps = {n: kw["inferenceConfig"].get("maxTokens") for _, n, kw in fake.calls}
R.check(all(isinstance(v, int) and v <= 2500 for v in caps.values()), "C2: every model call sets maxTokens", caps)

# ---------------------------------------------------------------- C3 idle cost
print("\n-- C3 Nothing billed by the hour while idle")
R.check(not re.search(r"AWS::(EC2|RDS|ElasticLoadBalancing|ElastiCache|OpenSearch|Redshift)", TPL), "C3: no EC2, RDS, load balancer, cache or search resources in the template")
R.check("ProvisionedConcurrency" not in TPL, "C3: no provisioned concurrency")
waf = re.search(r"EnableWaf:\n\s+Type: String\n\s+Default: '(\w+)'", TPL).group(1)
extra(waf == "false", "C3: AWS WAF (billed by the hour) is OFF by default in the template", f"default is '{waf}'; a redeploy WITHOUT -NoWaf switches it on")
sh = read("deploy.sh")
R.check("--no-waf" in sh and re.search(r"WAF=.*true|EnableWaf=\$", sh) is not None, "(info) deploy.sh turns WAF on unless --no-waf is given")
R.check("delete the stack" in README.lower(), "C3: the README says to delete the staging stack (a second copy) when it is no longer needed")

# ---------------------------------------------------------------- C4 model chosen by testing
print("\n-- C4 Model chosen by testing")
mc = read("docs", "model-choice.md")
R.check("Why:" in mc and "| A" in mc or "A =" in mc, "C4: models compared, choice and reason are recorded in docs/model-choice.md")
extra("not scored by a person" not in mc, "C4: answer quality was scored", "the note says quality on the five questions 'was not scored by a person'")
extra("not run through" not in mc.split("Backups")[1],
        "C4: the backup models were tested like the main one", "Nova and GPT-6 Luna were 'spot-checked, not run through the 63 cases'")

# ---------------------------------------------------------------- C5 log retention and personal data
print("\n-- C5 Log retention 7 days, no personal data")
days = [int(x) for x in re.findall(r"RetentionInDays: (\d+)", TPL)]
R.check(days and max(days) <= 7, "C5: every log group in the template keeps logs 7 days or less", days)
R.check(app.__file__ and "DAYS = 7" in read("backend", "stats.py"), "C5: the usage counter reads no more than the 7 days of logs that exist")
unknown("C5 live retention", "docs/evidence/aws-settings.md says 7 days on the live stack; not checked from here")

# ---------------------------------------------------------------- O1 alarm email
print("\n-- O1 Alarm email")
R.check(TPL.count("AWS::CloudWatch::Alarm") >= 3 and "AlarmActions" in TPL, "O1: alarms exist in code and have an action")
R.check(re.search(r"AlertEmail:\n\s+Type: String\n\s+Default: ''", TPL) is not None and "HasAlertEmail" in TPL,
        "O1: the email address is a deploy-time option (no address = alarms with nobody notified)")
alarm_funcs = set(re.findall(r"Name: FunctionName\n\s+Value: !Ref (\w+)", TPL))
extra({"HakAkuFunction", "TelegramFunction"} <= alarm_funcs, "O1: alarms cover the Telegram function too", f"functions with an alarm: {sorted(alarm_funcs)}")
weak(os.path.exists(os.path.join(REPO, "docs", "evidence", "o1-alarm-email.jpg")), "O1: evidence of the confirmed alarm email is kept in the repository (checklist: 'keep evidence in your repository')",
        "docs/CHECKLIST.md says the test email 'is kept outside the repository'")

# ---------------------------------------------------------------- O2 README
print("\n-- O2 README")
for need, label in (("What it does", "what the app does"), ("```mermaid", "a picture of how it is built"), ("## Deploy", "how to redeploy")):
    R.check(need in README, f"O2: README has {label}")
stale = [s for s in ("Claude Haiku 4.5", "Keep this repo **private**") if s in README]
extra(not stale, "O2: the README matches the current system", f"out of date: {stale} (the repo is public)")
R.check("Claude Haiku 5.5, then Nova 2 Lite, then GPT-6 Luna" in README, "O2: the README architecture picture shows all three models")

# ---------------------------------------------------------------- O3 tracked changes, prompts, spec
print("\n-- O3 Tracked changes, prompts in one place, Kiro spec")
n = int(git("rev-list", "--count", "origin/main").strip() or 0)
R.check(n > 50, f"O3: change history is long and tracked ({n} commits)")
specs = [p for p in git("ls-files", ".kiro").split() if "spec" in p]
R.check(bool(specs), "O3: a Kiro spec exists for the Day 2 improvement (.kiro/specs/...)", "no .kiro folder is committed")
places = [p for p in ("backend/app.py", "backend/factpick.py", "backend/letters.py", "backend/summary.py", "backend/rules", "backend/templates")
          if os.path.exists(os.path.join(REPO, p))]
weak(os.path.exists(os.path.join(REPO, "prompts")) or os.path.exists(os.path.join(REPO, "docs", "prompts.md")),
        "O3: prompts are kept in one named place", f"prompt text is spread over {len(places)} places: {places}")

bad = R.done()
print(f"  Checklist items flagged: {bad}   Thin evidence (WEAK): {WEAKS.count(False)}   Extra safety flags beyond the checklist: {EXTRAS.count(False)}")
raise SystemExit(1 if bad else 0)
