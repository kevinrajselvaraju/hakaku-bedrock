"""Runs once a day: counts the last 30 days of log lines and writes stats.json to the site bucket.

Only counts leave this function. The log lines it reads hold no user text.
"""
import datetime
import json
import os
import time

import boto3

DAYS = 30
MYT = datetime.timezone(datetime.timedelta(hours=8))
QUERIES = {
    "by_day": 'filter event="analysed" | stats count(*) as n by datefloor(@timestamp + 8h, 1d) as key',
    "by_area": 'filter event="analysed" | stats count(*) as n by area as key',
    "by_language": 'filter event="analysed" | stats count(*) as n by language as key',
    "dated": 'filter event="analysed" and deadline_kind="date" | stats count(*) as n by deadline_status as key',
    "actions": 'filter event="action" | stats count(*) as n by action as key',
    "feedback": 'filter event="feedback" | stats count(*) as n by helpful as key',
}


def counts(logs, groups, query, start, end, wait=time.sleep):
    """Run one Logs Insights query and return {key: count}."""
    query_id = logs.start_query(logGroupNames=groups, startTime=start, endTime=end, queryString=query,
                                limit=1000)["queryId"]
    for _ in range(60):
        result = logs.get_query_results(queryId=query_id)
        if result["status"] == "Complete":
            break
        if result["status"] in ("Failed", "Cancelled", "Timeout"):
            raise RuntimeError("query " + result["status"])
        wait(1)
    else:
        raise RuntimeError("query did not finish")
    out = {}
    for row in result["results"]:
        fields = {f["field"]: f["value"] for f in row}
        if "key" in fields:
            out[fields["key"]] = int(float(fields["n"]))
    return out


def build(found, today):
    """Turn the raw query counts into the published file."""
    first = today - datetime.timedelta(days=DAYS - 1)
    per_day = {key[:10]: n for key, n in found["by_day"].items()}
    dates = [(first + datetime.timedelta(days=i)).isoformat() for i in range(DAYS)]
    dated = found["dated"]
    # Logs Insights reports JSON booleans as 1 and 0.
    yes = sum(n for k, n in found["feedback"].items() if k in ("1", "true"))
    no = sum(n for k, n in found["feedback"].items() if k in ("0", "false"))
    return {
        "generated_on": today.isoformat(), "from": dates[0], "to": dates[-1],
        "total": sum(found["by_area"].values()),
        "by_day": [{"date": d, "n": per_day.get(d, 0)} for d in dates],
        "by_area": found["by_area"],
        "by_language": found["by_language"],
        "deadlines": {"found": sum(dated.values()), "passed": dated.get("passed", 0),
                      "live": dated.get("open", 0) + dated.get("today", 0)},
        "actions": found["actions"],
        "feedback": {"helpful": yes, "not_helpful": no},
        "helpful_rate": round(yes / (yes + no), 3) if yes + no else None,
    }


def handler(event=None, context=None, now=None):
    now = now or datetime.datetime.now(MYT)
    today = now.astimezone(MYT).date()
    start = datetime.datetime.combine(today - datetime.timedelta(days=DAYS - 1), datetime.time(), MYT)
    groups = [g for g in os.environ["LOG_GROUPS"].split(",") if g]
    logs = boto3.client("logs")
    found = {name: counts(logs, groups, query, int(start.timestamp()), int(now.timestamp()))
             for name, query in QUERIES.items()}
    data = build(found, today)
    boto3.client("s3").put_object(Bucket=os.environ["SITE_BUCKET"], Key="stats.json",
                                  Body=json.dumps(data).encode("utf-8"), ContentType="application/json",
                                  CacheControl="no-cache")
    print(json.dumps({"event": "stats_written", "total": data["total"]}))
    return {"total": data["total"]}
