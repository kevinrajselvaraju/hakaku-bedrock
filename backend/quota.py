"""A rolling 24-hour cap on calls to this function, so a bot cannot spend the lease budget.

API Gateway throttling limits the rate, not the total. This asks CloudWatch how many times this
function ran in the last 24 hours and refuses new model work above DAILY_CALL_LIMIT. It stores
nothing and reads only a count. The limit is a rough guide (each answer is one call here, but
health, feedback and event calls count too). It fails open: if CloudWatch cannot be read, the
request goes ahead, because the throttles (and WAF, when it is on) still apply.
"""
import os
import time

import boto3

LIMIT = int(os.environ.get("DAILY_CALL_LIMIT", "0") or 0)  # 0 = no cap
CACHE_SECONDS = 120
_cache = {"at": 0.0, "n": 0}
_cw = {}


def _client():
    if "c" not in _cw:
        _cw["c"] = boto3.client("cloudwatch")
    return _cw["c"]


def calls_last_day(name, clock=time.time, client=None):
    """Sum of Lambda Invocations for `name` over the last 24 hours (cached for two minutes)."""
    t = clock()
    if t - _cache["at"] < CACHE_SECONDS:
        return _cache["n"]
    import datetime as dt
    end = dt.datetime.fromtimestamp(t, dt.timezone.utc)
    out = (client or _client()).get_metric_statistics(
        Namespace="AWS/Lambda", MetricName="Invocations",
        Dimensions=[{"Name": "FunctionName", "Value": name}],
        StartTime=end - dt.timedelta(hours=24), EndTime=end, Period=3600, Statistics=["Sum"])
    _cache["n"] = int(sum(p.get("Sum", 0) for p in out.get("Datapoints", [])))
    _cache["at"] = t
    return _cache["n"]


def over_limit(limit=None, name=None, clock=time.time, client=None):
    limit = LIMIT if limit is None else limit
    if limit <= 0:
        return False
    try:
        return calls_last_day(name or os.environ.get("AWS_LAMBDA_FUNCTION_NAME", ""), clock, client) >= limit
    except Exception:  # noqa: BLE001 - fail open
        return False
