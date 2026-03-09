#!/usr/bin/env python3
"""
Small helper for KalturaApiClient verification and smoke checks.

Commands:
  versions   - show installed SDK version and latest version on PyPI
  session    - create a KS session and print masked status
  list-media - list recent media entries
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from importlib.metadata import PackageNotFoundError, version


def _installed_version() -> str | None:
    try:
        return version("KalturaApiClient")
    except PackageNotFoundError:
        return None


def _latest_version_from_pypi() -> str | None:
    url = "https://pypi.org/pypi/KalturaApiClient/json"
    try:
        with urllib.request.urlopen(url, timeout=15) as response:
            payload = json.load(response)
            return payload["info"]["version"]
    except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError):
        return None


def cmd_versions() -> int:
    installed = _installed_version()
    latest = _latest_version_from_pypi()

    print(f"Installed: {installed or 'not installed'}")
    print(f"Latest (PyPI): {latest or 'unavailable'}")
    return 0


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if value:
        return value
    raise ValueError(f"Missing required environment variable: {name}")


def _build_client():
    from KalturaClient import KalturaClient, KalturaConfiguration

    service_url = os.getenv("KALTURA_SERVICE_URL", "https://www.kaltura.com")
    config = KalturaConfiguration(service_url)
    return KalturaClient(config)


def _start_session(client):
    from KalturaClient.Plugins.Core import KalturaSessionType

    partner_id = int(_require_env("KALTURA_PARTNER_ID"))
    admin_secret = _require_env("KALTURA_ADMIN_SECRET")
    user_id = os.getenv("KALTURA_USER_ID", "admin")

    ks = client.session.start(
        secret=admin_secret,
        userId=user_id,
        type=KalturaSessionType.ADMIN,
        partnerId=partner_id,
    )
    client.setKs(ks)
    return ks


def cmd_session(show_ks: bool) -> int:
    try:
        client = _build_client()
        ks = _start_session(client)
    except Exception as exc:
        print(f"Session failed: {exc}", file=sys.stderr)
        return 1

    if show_ks:
        print(f"KS: {ks}")
    else:
        print(f"KS created: {ks[:8]}...{ks[-8:]}")
    return 0


def cmd_list_media(page_size: int) -> int:
    try:
        from KalturaClient.Plugins.Core import KalturaFilterPager, KalturaMediaEntryFilter

        client = _build_client()
        _start_session(client)

        media_filter = KalturaMediaEntryFilter()
        pager = KalturaFilterPager(pageSize=page_size, pageIndex=1)
        response = client.media.list(media_filter, pager)
    except Exception as exc:
        print(f"List failed: {exc}", file=sys.stderr)
        return 1

    total_count = getattr(response, "totalCount", "unknown")
    print(f"Total matching entries: {total_count}")
    for item in getattr(response, "objects", []) or []:
        entry_id = getattr(item, "id", "<no-id>")
        name = getattr(item, "name", "<no-name>")
        media_type = getattr(item, "mediaType", "<no-media-type>")
        print(f"- {entry_id} | {name} | mediaType={media_type}")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="KalturaApiClient helper commands")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("versions", help="Show installed and latest SDK versions")

    session_parser = subparsers.add_parser("session", help="Create and validate a KS session")
    session_parser.add_argument(
        "--show-ks",
        action="store_true",
        help="Print full KS (avoid in shared logs)",
    )

    media_parser = subparsers.add_parser("list-media", help="List media entries")
    media_parser.add_argument("--page-size", type=int, default=5, help="Results per page")

    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.command == "versions":
        return cmd_versions()
    if args.command == "session":
        return cmd_session(show_ks=args.show_ks)
    if args.command == "list-media":
        return cmd_list_media(page_size=args.page_size)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
