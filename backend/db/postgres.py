"""
AsyncPG connection pool — Aurora PostgreSQL with IAM token auth.

IAM tokens expire every 15 minutes. asyncpg supports a callable `password`
parameter: it is called on each NEW connection, so the pool always uses a
fresh token without any manual refresh logic.

Required env vars:
    AURORA_HOST, AURORA_PORT, AURORA_DB, AURORA_USER, AWS_REGION
"""

import asyncpg
import boto3
import os
import ssl
from typing import Optional

_pool: Optional[asyncpg.Pool] = None

_AURORA_HOST     = os.environ["AURORA_HOST"]
_AURORA_PORT     = int(os.getenv("AURORA_PORT", "5432"))
_AURORA_DB       = os.environ["AURORA_DB"]
_AURORA_USER     = os.environ["AURORA_USER"]
_AWS_REGION      = os.getenv("AWS_REGION", "us-east-1")
_AURORA_PASSWORD = os.getenv("AURORA_PASSWORD")  # set to use password auth instead of IAM

_rds_client = boto3.client("rds", region_name=_AWS_REGION)


def _generate_token() -> str:
    """Called by asyncpg on every new connection — always fresh."""
    if _AURORA_PASSWORD:
        return _AURORA_PASSWORD
    return _rds_client.generate_db_auth_token(
        DBHostname=_AURORA_HOST,
        Port=_AURORA_PORT,
        DBUsername=_AURORA_USER,
        Region=_AWS_REGION,
    )


# Aurora requires SSL
_ssl_ctx = ssl.create_default_context()
_ssl_ctx.check_hostname = False
_ssl_ctx.verify_mode = ssl.CERT_NONE   # use CERT_REQUIRED + CA bundle in strict envs


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            host=_AURORA_HOST,
            port=_AURORA_PORT,
            database=_AURORA_DB,
            user=_AURORA_USER,
            password=_generate_token,   # callable → fresh token per connection
            ssl=_ssl_ctx,
            min_size=5,
            max_size=20,
            command_timeout=10,
            statement_cache_size=100,
        )
    return _pool


async def close_pool() -> None:
    global _pool
    if _pool:
        await _pool.close()
        _pool = None
