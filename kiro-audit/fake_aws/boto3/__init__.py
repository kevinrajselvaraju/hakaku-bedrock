"""Offline stand-in for boto3, used only when the real boto3 is not installed.

It never talks to AWS: every call raises. The audit scripts replace the Bedrock client with a scripted one.
"""


class _Fake:
    def __getattr__(self, name):
        def call(*args, **kwargs):
            raise RuntimeError("stub boto3: no AWS access (%s)" % name)
        return call


def client(*args, **kwargs):
    return _Fake()
