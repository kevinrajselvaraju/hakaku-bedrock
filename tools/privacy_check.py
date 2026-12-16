"""Checks on the live AWS account that typed words are not kept, and adds one dated row to the history.

    python tools/privacy_check.py --stack hakaku --region ap-southeast-5 --api <API_URL> --canary

Run it with your own SSO session (AWS_PROFILE). It only reads from AWS. With --canary it also sends ONE request
to the app holding a random marker, then searches the logs and the site bucket for that marker.
"""
import argparse
import datetime as dt
import json
import os
import re
import secrets
import string
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "docs", "evidence", "privacy-history.md")
MYT = dt.timezone(dt.timedelta(hours=8))
MAX_DAYS = 7
WAIT_SECONDS = 180
# Resource types that cannot hold what a person typed. Anything else is listed as able to store data.
CANNOT_STORE = {
    "AWS::ApiGateway::RestApi", "AWS::ApiGateway::Deployment", "AWS::ApiGateway::Stage", "AWS::Lambda::Function",
    "AWS::Lambda::Permission", "AWS::Lambda::Url", "AWS::IAM::Role", "AWS::Events::Rule",
    "AWS::CloudFront::Distribution", "AWS::CloudFront::OriginAccessControl", "AWS::CloudFront::ResponseHeadersPolicy",
    "AWS::S3::BucketPolicy", "AWS::Bedrock::Guardrail", "AWS::Bedrock::GuardrailVersion", "AWS::WAFv2::IPSet",
    "AWS::WAFv2::WebACL", "AWS::WAFv2::WebACLAssociation", "AWS::SNS::Topic", "AWS::SNS::Subscription",
    "AWS::CloudWatch::Alarm"}
# Stores that are expected: logs (checked for age and searched) and the site bucket (searched).
EXPECTED_STORES = {"AWS::Logs::LogGroup", "AWS::S3::Bucket"}
HEADER = ("# Privacy checks of the live app\n\n"
          "One row for each run of `tools/privacy_check.py`. Rows are only ever added. See "
          "[PRIVACY_PROOF.md](../PRIVACY_PROOF.md).\n\n"
          "| Date and time (MYT) | Stack | Code running (fingerprint, last changed) | Commit of the checker's copy | "
          "Resources that can store data | Log retention | Bedrock invocation logging | Gateway records requests | "
          "Canary sent | Canary found in logs | Canary found in S3 | Result | Checked by |\n"
          + "|---" * 13 + "|\n")


def post(url, body):
    request = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 - the address you gave
            return response.status
    except urllib.error.HTTPError as e:
        return e.code
    except (urllib.error.URLError, TimeoutError):
        return 0


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              encoding="utf-8", check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def insights_count(logs, groups, query, start, end, sleep):
    """Number of matching log lines, or None when the search did not finish."""
    query_id = logs.start_query(logGroupNames=groups, startTime=start, endTime=end, queryString=query)["queryId"]
    for _ in range(60):
        result = logs.get_query_results(queryId=query_id)
        if result["status"] == "Complete":
            rows = result["results"]
            return int(float({f["field"]: f["value"] for f in rows[0]}["n"])) if rows else 0
        if result["status"] in ("Failed", "Cancelled", "Timeout"):
            break
        sleep(2)
    return None


def bucket_matches(s3, bucket, marker):
    """Files in the bucket whose name or contents hold the marker."""
    found, token = 0, {}
    while True:
        page = s3.list_objects_v2(Bucket=bucket, **token)
        for item in page.get("Contents", []):
            body = s3.get_object(Bucket=bucket, Key=item["Key"])["Body"].read()
            found += marker in item["Key"] or marker.encode() in body
        if not page.get("IsTruncated"):
            return found
        token = {"ContinuationToken": page["NextContinuationToken"]}


def check(args, aws, ask=input, send=post, sleep=time.sleep, now=time.time, history=HISTORY):
    """Run every check, append the row, return 0 only if everything that was checked is as promised."""
    problems = []
    name = ask("Your first name, for the history table: ").strip()
    if not re.fullmatch(r"[A-Za-z][A-Za-z '-]{0,30}", name):
        print("Give a first name only.")
        return 2
    resources = aws["cloudformation"].describe_stack_resources(StackName=args.stack)["StackResources"]
    if len(resources) >= 100:
        problems.append("the stack has 100 resources or more, so the list may be incomplete")
    of = lambda kind: [r["PhysicalResourceId"] for r in resources if r["ResourceType"] == kind]  # noqa: E731

    stores = [r for r in resources if r["ResourceType"] not in CANNOT_STORE]
    print("Resources that can store data:")
    for r in stores:
        print(f"  {r['LogicalResourceId']}  {r['ResourceType']}")
    unexpected = sorted({r["ResourceType"] for r in stores} - EXPECTED_STORES)
    if unexpected:
        problems.append("unexpected kind of store: " + ", ".join(unexpected))

    groups, days = of("AWS::Logs::LogGroup"), []
    for group in groups:
        listed = aws["logs"].describe_log_groups(logGroupNamePrefix=group)["logGroups"]
        days += [g.get("retentionInDays") for g in listed if g["logGroupName"] == group] or [None]
    if not days or any(d is None or d > MAX_DAYS for d in days):
        problems.append(f"a log group keeps logs longer than {MAX_DAYS} days or has no limit")
    retention = ", ".join(sorted({"never deleted" if d is None else f"{d} days" for d in days})) or "no log groups"

    config = aws["bedrock"].get_model_invocation_logging_configuration().get("loggingConfig") or {}
    recording = bool(config.get("s3Config") or config.get("cloudWatchConfig"))
    if recording:
        problems.append("BEDROCK MODEL INVOCATION LOGGING IS ON: every prompt is being stored")

    gateway = False
    for api in of("AWS::ApiGateway::RestApi"):
        stage = aws["apigateway"].get_stage(restApiId=api, stageName="prod")
        settings = stage.get("methodSettings", {}).values()
        gateway |= bool(stage.get("accessLogSettings")) or any(
            s.get("dataTraceEnabled") or s.get("loggingLevel", "OFF") != "OFF" for s in settings)
    if gateway:
        problems.append("API Gateway is recording requests")

    code = []
    for function in of("AWS::Lambda::Function"):
        c = aws["lambda"].get_function_configuration(FunctionName=function)
        code.append((c["LastModified"][:19], c["CodeSha256"][:10]))
    running = f"{max(code)[1]}, {max(code)[0]} UTC" if code else "not found"

    sent, in_logs, in_s3 = "no", "not checked", "not checked"
    if args.canary:
        stack = aws["cloudformation"].describe_stacks(StackName=args.stack)["Stacks"][0]
        api_url = {o["OutputKey"]: o["OutputValue"] for o in stack.get("Outputs", [])}.get("ApiUrl", "")
        if args.api.rstrip("/") != api_url.rstrip("/"):
            print(f"--api is not the address of stack {args.stack}: the wrong logs would be searched. Nothing sent.")
            return 2
        marker = "CANARY-{}-{}".format(dt.datetime.fromtimestamp(now(), MYT).strftime("%Y%m%d"),
                                       "".join(secrets.choice(string.ascii_uppercase) for _ in range(8)))
        if ask(f"Send ONE request holding {marker} to {args.api}? About US$0.003. Type yes: ").strip() != "yes":
            print("Nothing sent.")
            return 2
        start = int(now()) - 60
        status = send(args.api.rstrip("/") + "/analyze",
                      {"situation": f"I was fired yesterday. {marker}", "area": "work", "language": "en",
                       "consent": True, "smoke": True})  # smoke: left out of the public statistics
        if status != 200:
            sent = f"failed (HTTP {status})"
            problems.append(f"the canary request was not accepted (HTTP {status}), so the search proves nothing")
        else:
            sent = "yes"
            print(f"Sent. Waiting {WAIT_SECONDS // 60} minutes for the logs to arrive.")
            sleep(WAIT_SECONDS)
            end = int(now()) + 60
            arrived = insights_count(aws["logs"], groups, 'filter @message like "analysed_smoke" | stats count(*) as n',
                                     start, end, sleep)
            found = insights_count(aws["logs"], groups, f'filter @message like "{marker}" | stats count(*) as n',
                                   end - 3600, end, sleep)
            if not arrived or found is None:
                in_logs = "not checked"
                problems.append("the request has not shown up in the logs, or the search did not finish")
            else:
                in_logs = str(found)
                if found:
                    problems.append("THE CANARY IS IN THE LOGS")
            in_s3 = sum(bucket_matches(aws["s3"], b, marker) for b in of("AWS::S3::Bucket"))
            if in_s3:
                problems.append("THE CANARY IS IN A BUCKET")
            in_s3 = str(in_s3)

    cells = [dt.datetime.fromtimestamp(now(), MYT).strftime("%Y-%m-%d %H:%M"), args.stack, running, commit(),
             ", ".join(sorted(f"{r['LogicalResourceId']}" for r in stores)) or "none", retention,
             "ON" if recording else "off", "yes" if gateway else "no", sent, in_logs, in_s3,
             "FAIL" if problems else "pass", name]
    new = not os.path.exists(history)
    os.makedirs(os.path.dirname(history), exist_ok=True)
    with open(history, "a", encoding="utf-8", newline="\n") as f:
        f.write((HEADER if new else "") + "| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |\n")
    print("\n".join(f"PROBLEM: {p}" for p in problems) or "Everything checked is as promised.")
    print(f"Row added to {os.path.relpath(history, ROOT)}")
    return 1 if problems else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stack", required=True)
    parser.add_argument("--region", default="ap-southeast-5")
    parser.add_argument("--api", default="", help="the stack's API address; needed with --canary")
    parser.add_argument("--canary", action="store_true")
    args = parser.parse_args(argv)
    if args.canary and not args.api:
        parser.error("--canary needs --api")
    import boto3

    session = boto3.Session(region_name=args.region)
    aws = {name: session.client(name) for name in
           ("cloudformation", "logs", "bedrock", "apigateway", "lambda", "s3")}
    return check(args, aws)


if __name__ == "__main__":
    sys.exit(main())
