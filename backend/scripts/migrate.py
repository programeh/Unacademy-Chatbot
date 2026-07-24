#!/usr/bin/env python3
"""
Run all SQL migrations against Aurora PostgreSQL (IAM token auth).

Usage:
    python scripts/migrate.py
    (env vars loaded from .env automatically)
"""

import asyncio
import os
import ssl
import sys
from pathlib import Path

import asyncpg
import boto3
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

MIGRATIONS_DIR = Path(__file__).parent.parent / "migrations"

_host     = os.environ["AURORA_HOST"]
_port     = int(os.getenv("AURORA_PORT", "5432"))
_db       = os.environ["AURORA_DB"]
_user     = os.environ["AURORA_USER"]
_region   = os.getenv("AWS_REGION", "us-east-1")
_password = os.getenv("AURORA_PASSWORD")  # set this to skip IAM token auth

_ssl_ctx = ssl.create_default_context()
_ssl_ctx.check_hostname = False
_ssl_ctx.verify_mode = ssl.CERT_NONE


def _get_password() -> str:
    if _password:
        return _password
    return boto3.client("rds", region_name=_region).generate_db_auth_token(
        DBHostname=_host, Port=_port, DBUsername=_user, Region=_region
    )


async def run():
    conn = await asyncpg.connect(
        host=_host, port=_port, database=_db, user=_user,
        password=_get_password(), ssl=_ssl_ctx,
    )

    await conn.execute("""
        CREATE TABLE IF NOT EXISTS _migrations (
            filename   TEXT PRIMARY KEY,
            applied_at TIMESTAMPTZ DEFAULT NOW()
        )
    """)

    applied = {r["filename"] for r in await conn.fetch("SELECT filename FROM _migrations")}
    sql_files = sorted(MIGRATIONS_DIR.glob("*.sql"))

    if not sql_files:
        print("No migration files found in", MIGRATIONS_DIR)
        return

    for path in sql_files:
        if path.name in applied:
            print(f"  skip  {path.name}")
            continue
        print(f"  apply {path.name} ...", end=" ", flush=True)
        await conn.execute(path.read_text())
        await conn.execute("INSERT INTO _migrations (filename) VALUES ($1)", path.name)
        print("ok")

    await conn.close()
    print("Migrations complete.")


if __name__ == "__main__":
    asyncio.run(run())
