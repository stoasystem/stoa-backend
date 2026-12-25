"""What `stoa-api` has built when its SnapStart snapshot is taken (#828).

Each check imports `stoa.main` in a fresh process, as Lambda does: this process has
imported everything already. A local server stands in for the endpoint Lambda gives
credentials from, and a small module for the hook library of Lambda's runtime.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"

_PROBE = '''
import http.server, json, os, random, sys, threading, types

hooks = []
library = types.ModuleType("snapshot_restore_py")
library.register_after_restore = lambda function, *args, **kwargs: hooks.append(function)
sys.modules["snapshot_restore_py"] = library

fetched = []
class Credentials(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # keeps the connection open for the next request
    def do_GET(self):
        fetched.append(self.client_address[1])
        body = json.dumps({
            "AccessKeyId": "testing", "SecretAccessKey": "testing", "Token": "testing",
            "Expiration": "2100-01-01T00:00:00Z",
        }).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):
        pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Credentials)
threading.Thread(target=server.serve_forever, daemon=True).start()
if os.environ.pop("PROBE_CREDENTIALS") == "container":
    os.environ["AWS_CONTAINER_CREDENTIALS_FULL_URI"] = (
        f"http://127.0.0.1:{server.server_port}/credentials"
    )

import botocore.httpsession, botocore.session
sent = []
botocore.httpsession.URLLib3Session.send = (
    lambda real: lambda self, request: (sent.append(request.url), real(self, request))[1]
)(botocore.httpsession.URLLib3Session.send)
created = []
botocore.session.Session.create_client = (
    lambda real: lambda self, service, *args, **kwargs: (
        created.append(service), real(self, service, *args, **kwargs)
    )[1]
)(botocore.session.Session.create_client)

import httpx
opened = []
httpx.AsyncClient.__init__ = (
    lambda real: lambda self, *args, **kwargs: (opened.append(1), real(self, *args, **kwargs))[1]
)(httpx.AsyncClient.__init__)

import stoa.main
from stoa import aws, deps, startup
from stoa.db import table
from stoa.services import curriculum_cache, star_map_candidates

facts = {"at_start": sorted(created), "credentials_fetched": len(fetched), "hooks": len(hooks),
         "certificates_loaded": len(opened),
         "aws_calls": [url for url in sent if "127.0.0.1" not in url],
         "pool_started": table._built_pool.cache_info().currsize,
         "key_provider_built": deps._configured_jwks_provider.cache_info().currsize,
         "content_kept": bool(star_map_candidates._content or curriculum_cache._kept)}

state = random.getstate()
for hook in hooks:
    hook()
facts["random_renewed"] = random.getstate() != state

created.clear()
table.table(), table.client()
for kind in startup.CLIENTS:
    aws.client(kind)
facts["built_by_the_first_request"] = sorted(created)

if hooks:
    # A snapshot older than its credentials: the first signed call renews them.
    import datetime
    credentials = aws.session().get_credentials()
    credentials._expiry_time = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
    credentials.get_frozen_credentials()
    facts["renewals"] = len(fetched) - 1
    facts["renewed_over_a_new_connection"] = fetched[-1] != fetched[0]

class Context:
    invoked_function_arn = ""
event = {
    "version": "2.0", "routeKey": "$default", "rawPath": "/health", "rawQueryString": "",
    "headers": {}, "isBase64Encoded": False,
    "requestContext": {"http": {"method": "GET", "path": "/health", "sourceIp": "127.0.0.1"},
                       "stage": "$default"},
}
facts["health"] = stoa.main.handler(event, Context())["statusCode"]
print("FACTS" + json.dumps(facts))
'''


def _start(initialization: str, credentials: str) -> subprocess.CompletedProcess[str]:
    env = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith("AWS_")
    }
    # Neither a profile on this machine nor an instance's own role may answer.
    nowhere = str(SRC / "no-such-file")
    env.update(
        AWS_CONFIG_FILE=nowhere,
        AWS_SHARED_CREDENTIALS_FILE=nowhere,
        AWS_EC2_METADATA_DISABLED="true",
        AWS_REGION="eu-central-2",
        AWS_DEFAULT_REGION="eu-central-2",
        AWS_LAMBDA_INITIALIZATION_TYPE=initialization,
        PROBE_CREDENTIALS=credentials,
        NO_PROXY="127.0.0.1",
        # This checkout's source, not whichever one the environment installed.
        PYTHONPATH=os.pathsep.join([str(SRC), env.get("PYTHONPATH", "")]),
    )
    if credentials == "static":
        env.update(AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing")
    return subprocess.run(
        [sys.executable, "-c", _PROBE], capture_output=True, text=True, timeout=120, env=env
    )


def _facts(result: subprocess.CompletedProcess[str]) -> dict[str, Any]:
    assert result.returncode == 0, result.stderr
    [line] = [line for line in result.stdout.splitlines() if line.startswith("FACTS")]
    return json.loads(line.removeprefix("FACTS"))


@pytest.fixture(scope="module")
def snapshot() -> dict[str, Any]:
    return _facts(_start("snap-start", "container"))


def test_the_first_request_after_a_restore_builds_no_client(snapshot: dict[str, Any]) -> None:
    assert snapshot["at_start"] == ["cognito-idp", "dynamodb", "dynamodb", "s3", "s3"]
    assert snapshot["built_by_the_first_request"] == []


def test_the_snapshot_holds_no_open_connection_and_nothing_a_request_reads(
    snapshot: dict[str, Any],
) -> None:
    assert snapshot["aws_calls"] == []
    assert snapshot["credentials_fetched"] == 1
    assert snapshot["pool_started"] == 0
    assert snapshot["key_provider_built"] == 0
    assert snapshot["content_kept"] is False


def test_expired_credentials_are_renewed_over_a_new_connection(snapshot: dict[str, Any]) -> None:
    assert snapshot["renewals"] == 1
    assert snapshot["renewed_over_a_new_connection"] is True


def test_the_certificates_are_loaded_before_the_snapshot(snapshot: dict[str, Any]) -> None:
    assert snapshot["certificates_loaded"] == 1


def test_a_restored_environment_draws_its_own_random_numbers(snapshot: dict[str, Any]) -> None:
    assert snapshot["hooks"] == 1
    assert snapshot["random_renewed"] is True


def test_the_handler_answers_after_the_hooks_have_run(snapshot: dict[str, Any]) -> None:
    """`asyncio.run` here or in a hook would take away the loop Mangum uses."""
    assert snapshot["health"] == 200


def test_without_snapstart_nothing_is_built_at_start() -> None:
    facts = _facts(_start("on-demand", "container"))
    assert facts["at_start"] == []
    assert facts["hooks"] == 0
    assert facts["credentials_fetched"] == 0
    assert facts["certificates_loaded"] == 0
    assert facts["health"] == 200


def test_credentials_that_would_expire_in_the_snapshot_stop_the_start() -> None:
    result = _start("snap-start", "static")
    assert result.returncode != 0
    assert "would not be renewed after a restore" in result.stderr
