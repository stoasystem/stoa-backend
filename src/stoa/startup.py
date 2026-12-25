"""What `stoa-api` builds before its SnapStart snapshot, and renews after a restore (#828).

With SnapStart, Lambda runs the import of `stoa.main` once, when a version is
published, keeps a snapshot of the process, and starts every new environment from it.
Whatever is built here is in the snapshot, so no user's request waits for it.

Two kinds of thing belong in `prepare`: code to load, and objects that hold no data.
What a request reads does not: the JWKS keys, the curriculum and star map caches, who
is on duty. Those judge their age by `time.monotonic`, which says nothing about how
long a snapshot has been kept, so an old copy would pass for a new one. No AWS call is
made either, and the connection the credentials came over is closed: one kept open
would be dead after a restore, and the request that found it so would wait.

Without SnapStart `prepare` does nothing, and the first request builds what it needs.
"""

from __future__ import annotations

import random

import httpx
from botocore.credentials import RefreshableCredentials

from stoa import aws
from stoa.aws import Kind
from stoa.config import Settings
from stoa.db import table as db_table

# What Lambda sets AWS_LAMBDA_INITIALIZATION_TYPE to while it makes a snapshot.
SNAP_START = "snap-start"

# Signing in, and reading and signing uploads. The rest are built when first used.
CLIENTS = (Kind.COGNITO, Kind.S3, Kind.S3_PRESIGN)


def prepare(settings: Settings) -> None:
    """Build what belongs in the snapshot, if one is being made. Called once, by `stoa.main`.

    Raises rather than leave something half built: the version then never becomes
    ready, and the deploy stops before any traffic reaches it.
    """
    if settings.aws_lambda_initialization_type != SNAP_START:
        return

    # Part of Lambda's Python runtime, and not of the package.
    from snapshot_restore_py import (  # type: ignore[import-not-found]
        register_after_restore,
    )

    db_table.table()
    db_table.client()
    for kind in CLIENTS:
        aws.client(kind)
    # Building the clients fetched credentials. A snapshot outlives them, so they
    # must be ones botocore renews by itself once they have expired.
    if not isinstance(aws.session().get_credentials(), RefreshableCredentials):
        raise RuntimeError("the credentials in the snapshot would not be renewed after a restore")
    _close_credentials_connection()

    # The first client loads the certificates; the one that fetches the JWKS keys is
    # a new one each time and finds them loaded.
    httpx.AsyncClient()

    # Every environment restored from one snapshot would otherwise wait the same
    # "random" time before a retry, and collide again. Nothing secret comes from
    # `random`: tokens and ids read the operating system.
    register_after_restore(random.seed)


def _close_credentials_connection() -> None:
    """Close what botocore keeps open to Lambda's credentials endpoint.

    The next renewal opens a new one. botocore has no public way to do this;
    `tests/test_startup.py` fails if a release of it moves these attributes.
    """
    providers = aws.session()._session.get_component("credential_provider")
    providers.get_provider("container-role")._fetcher._session.close()
