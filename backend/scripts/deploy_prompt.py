#!/usr/bin/env python3
"""
Deploy (version-control) a new system prompt.

Usage:
    # Deploy new base prompt
    python scripts/deploy_prompt.py --file prompts/base_v2.txt --notes "Improved objection handling"

    # Deploy goal-specific prompt suffix
    python scripts/deploy_prompt.py --goal neet --file prompts/neet_v2.txt --notes "Updated NEET pricing"

    # List all versions for a goal
    python scripts/deploy_prompt.py --list
    python scripts/deploy_prompt.py --list --goal neet

    # Roll back to a specific version
    python scripts/deploy_prompt.py --rollback 3 --goal neet
"""

import argparse
import asyncio
import os
import ssl
import sys
from pathlib import Path

import asyncpg
import boto3
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

_host     = os.environ["AURORA_HOST"]
_port     = int(os.getenv("AURORA_PORT", "5432"))
_db       = os.environ["AURORA_DB"]
_user     = os.environ["AURORA_USER"]
_region   = os.getenv("AWS_REGION", "us-east-1")
_password = os.getenv("AURORA_PASSWORD")

_ssl_ctx = ssl.create_default_context()
_ssl_ctx.check_hostname = False
_ssl_ctx.verify_mode = ssl.CERT_NONE


def _get_password() -> str:
    if _password:
        return _password
    return boto3.client("rds", region_name=_region).generate_db_auth_token(
        DBHostname=_host, Port=_port, DBUsername=_user, Region=_region
    )


async def _connect():
    return await asyncpg.connect(
        host=_host, port=_port, database=_db, user=_user,
        password=_get_password(), ssl=_ssl_ctx,
    )


async def deploy(goal, file_path, notes, created_by):
    conn = await _connect()

    content = Path(file_path).read_text()

    async with conn.transaction():
        # Next version number
        row = await conn.fetchrow(
            "SELECT COALESCE(MAX(version), 0) AS v FROM prompt_versions WHERE goal IS NOT DISTINCT FROM $1",
            goal,
        )
        next_version = row["v"] + 1

        # Deactivate current active
        await conn.execute(
            "UPDATE prompt_versions SET is_active = FALSE WHERE goal IS NOT DISTINCT FROM $1 AND is_active = TRUE",
            goal,
        )

        # Insert new version as active
        await conn.execute(
            """
            INSERT INTO prompt_versions (goal, version, content, is_active, notes, created_by)
            VALUES ($1, $2, $3, TRUE, $4, $5)
            """,
            goal, next_version, content, notes, created_by,
        )

    # Invalidate Redis cache
    redis_url = os.environ.get("REDIS_URL")
    if redis_url:
        import redis.asyncio as aioredis
        r = aioredis.from_url(redis_url, decode_responses=True)
        cache_key = "prompt:base" if goal is None else f"prompt:goal:{goal}"
        await r.delete(cache_key)
        await r.aclose()
        print(f"Redis cache invalidated: {cache_key}")

    await conn.close()
    print(f"Deployed version {next_version} for goal={goal!r}. Active.")


async def list_versions(goal):
    conn = await _connect()
    rows = await conn.fetch(
        """
        SELECT id, version, is_active, notes, created_by, created_at
        FROM prompt_versions
        WHERE goal IS NOT DISTINCT FROM $1
        ORDER BY version DESC
        """,
        goal,
    )
    await conn.close()
    if not rows:
        print(f"No versions found for goal={goal!r}")
        return
    print(f"\nVersions for goal={goal!r}:")
    print(f"{'ID':>4}  {'Ver':>4}  {'Active':>6}  {'Created by':<15}  Notes")
    print("-" * 70)
    for r in rows:
        active = "✓" if r["is_active"] else " "
        print(f"{r['id']:>4}  {r['version']:>4}  {active:>6}  {str(r['created_by'] or ''):<15}  {r['notes'] or ''}")


async def rollback(version_id, goal):
    conn = await _connect()
    async with conn.transaction():
        row = await conn.fetchrow(
            "SELECT id FROM prompt_versions WHERE id = $1 AND goal IS NOT DISTINCT FROM $2",
            version_id, goal,
        )
        if not row:
            print(f"Version id={version_id} not found for goal={goal!r}", file=sys.stderr)
            sys.exit(1)
        await conn.execute(
            "UPDATE prompt_versions SET is_active = FALSE WHERE goal IS NOT DISTINCT FROM $1",
            goal,
        )
        await conn.execute(
            "UPDATE prompt_versions SET is_active = TRUE WHERE id = $1",
            version_id,
        )
    await conn.close()

    redis_url = os.environ.get("REDIS_URL")
    if redis_url:
        import redis.asyncio as aioredis
        r = aioredis.from_url(redis_url, decode_responses=True)
        cache_key = "prompt:base" if goal is None else f"prompt:goal:{goal}"
        await r.delete(cache_key)
        await r.aclose()

    print(f"Rolled back goal={goal!r} to version id={version_id}.")


def main():
    parser = argparse.ArgumentParser(description="Prompt version manager")
    parser.add_argument("--goal", default=None, help="Exam goal (neet/jee/...) or omit for base prompt")
    parser.add_argument("--file", help="Path to new prompt text file")
    parser.add_argument("--notes", default="", help="Release notes")
    parser.add_argument("--author", default=os.environ.get("USER", "cli"), help="Your name")
    parser.add_argument("--list", action="store_true", help="List all versions")
    parser.add_argument("--rollback", type=int, metavar="VERSION_ID", help="Roll back to version ID")
    args = parser.parse_args()

    if args.list:
        asyncio.run(list_versions(args.goal))
    elif args.rollback:
        asyncio.run(rollback(args.rollback, args.goal))
    elif args.file:
        asyncio.run(deploy(args.goal, args.file, args.notes, args.author))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
