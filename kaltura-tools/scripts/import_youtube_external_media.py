#!/usr/bin/env python3
"""
Create Kaltura external media entries from YouTube URLs and optionally attach them to a category.

Supported input formats:
  - JSON array of objects
  - TSV/CSV with header row

Required columns/keys:
  - video_title (or placeholder_title/source_title/title/name)
  - youtube_url

Optional columns/keys:
  - youtube_id
  - module
  - reference_id
  - tags
  - description
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from KalturaClient import KalturaClient, KalturaConfiguration
from KalturaClient.Plugins.Core import (
    KalturaCategoryEntry,
    KalturaFilterPager,
    KalturaMediaEntryFilter,
    KalturaMediaType,
    KalturaSessionType,
)
from KalturaClient.Plugins.ExternalMedia import (
    KalturaExternalMediaEntry,
    KalturaExternalMediaSourceType,
)


TITLE_KEYS = ("video_title", "placeholder_title", "source_title", "title", "name")


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def require_env(name: str) -> str:
    value = os.getenv(name)
    if value:
        return value
    raise ValueError(f"Missing required environment variable: {name}")


def build_client() -> KalturaClient:
    config = KalturaConfiguration(os.getenv("KALTURA_SERVICE_URL", "https://www.kaltura.com"))
    client = KalturaClient(config)
    ks = client.session.start(
        secret=require_env("KALTURA_ADMIN_SECRET"),
        userId=os.getenv("KALTURA_USER_ID", "admin"),
        type=KalturaSessionType.ADMIN,
        partnerId=int(require_env("KALTURA_PARTNER_ID")),
    )
    client.setKs(ks)
    return client


def youtube_id_from_url(url: str) -> str | None:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if host in {"youtu.be", "www.youtu.be"}:
        return parsed.path.lstrip("/").split("/")[0] or None
    if host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]
        parts = [part for part in parsed.path.split("/") if part]
        if len(parts) >= 2 and parts[0] in {"embed", "shorts", "live", "v"}:
            return parts[1]
    return None


def load_rows(path: Path) -> list[dict[str, str]]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            raise ValueError("JSON input must be an array of row objects.")
        return [dict(item) for item in payload]

    delimiter = "\t" if suffix == ".tsv" else ","
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        return [dict(row) for row in reader]


def normalize_row(raw: dict[str, str], default_tags: str) -> dict[str, str]:
    title = next((raw.get(key, "").strip() for key in TITLE_KEYS if raw.get(key, "").strip()), "")
    youtube_url = raw.get("youtube_url", "").strip()
    if not title:
        raise ValueError(f"Missing title in row: {raw}")
    if not youtube_url:
        raise ValueError(f"Missing youtube_url in row: {raw}")

    youtube_id = raw.get("youtube_id", "").strip() or youtube_id_from_url(youtube_url) or ""
    if not youtube_id:
        raise ValueError(f"Could not derive youtube_id from row: {raw}")

    reference_id = raw.get("reference_id", "").strip() or youtube_id
    tags = raw.get("tags", "").strip() or default_tags
    module = raw.get("module", "").strip()
    description = raw.get("description", "").strip()
    if not description:
        description = "Imported from YouTube as Kaltura external media."
        if module:
            description += f" Source module: {module}."
        if youtube_id:
            description += f" Source YouTube ID: {youtube_id}."

    return {
        "video_title": title,
        "youtube_url": youtube_url,
        "youtube_id": youtube_id,
        "module": module,
        "reference_id": reference_id,
        "tags": tags,
        "description": description,
    }


def fetch_category_entries(
    client: KalturaClient, category_id: int | None
) -> tuple[dict[str, str], dict[str, str]]:
    if not category_id:
        return {}, {}
    media_filter = KalturaMediaEntryFilter()
    media_filter.categoriesIdsMatchOr = str(category_id)
    pager = KalturaFilterPager(pageSize=500, pageIndex=1)
    response = client.media.list(media_filter, pager)
    objects = list(getattr(response, "objects", []) or [])
    by_reference_id = {
        getattr(item, "referenceId", ""): getattr(item, "id", "")
        for item in objects
        if getattr(item, "referenceId", "")
    }
    by_name = {
        getattr(item, "name", ""): getattr(item, "id", "")
        for item in objects
        if getattr(item, "name", "")
    }
    return by_reference_id, by_name


def create_entry(
    client: KalturaClient,
    row: dict[str, str],
    category_id: int | None,
) -> dict[str, str]:
    entry = KalturaExternalMediaEntry()
    entry.name = row["video_title"]
    entry.description = row["description"]
    entry.mediaType = KalturaMediaType.VIDEO
    entry.externalSourceType = KalturaExternalMediaSourceType.YOUTUBE
    entry.referenceId = row["reference_id"]
    entry.tags = row["tags"] or None
    created = client.externalMedia.externalMedia.add(entry)
    if category_id:
        client.categoryEntry.add(
            KalturaCategoryEntry(categoryId=category_id, entryId=created.id)
        )
    return {
        **row,
        "kaltura_entry_id": created.id,
        "status": "created",
        "category_id": category_id or "",
        "notes": "",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Import YouTube URLs into Kaltura as external media entries."
    )
    parser.add_argument("--input", required=True, help="Path to JSON, TSV, or CSV input file.")
    parser.add_argument(
        "--category-id",
        type=int,
        default=None,
        help="Optional Kaltura category ID to attach each created entry to.",
    )
    parser.add_argument(
        "--env-file",
        default=".env",
        help="Path to env file containing Kaltura credentials.",
    )
    parser.add_argument(
        "--default-tags",
        default="youtube-import",
        help="Fallback comma-separated tags when the input row omits tags.",
    )
    parser.add_argument(
        "--out-json",
        default=None,
        help="Optional JSON report path. Defaults next to input file.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate input and show planned actions without creating entries.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    env_values = parse_env_file(Path(args.env_file))
    for key, value in env_values.items():
        os.environ.setdefault(key, value)

    rows = [
        normalize_row(raw, default_tags=args.default_tags)
        for raw in load_rows(Path(args.input))
    ]

    if args.dry_run:
        print(f"Validated {len(rows)} rows from {args.input}")
        for row in rows[:10]:
            print(
                f"- {row['video_title']} | {row['youtube_url']} | ref={row['reference_id'] or '<none>'}"
            )
        return 0

    client = build_client()
    existing_by_reference_id, existing_by_name = fetch_category_entries(
        client, args.category_id
    )

    results: list[dict[str, str]] = []
    for row in rows:
        existing_id = existing_by_reference_id.get(row["reference_id"])
        if existing_id:
            results.append(
                {
                    **row,
                    "kaltura_entry_id": existing_id,
                    "status": "existing",
                    "category_id": args.category_id or "",
                    "notes": "Entry with same reference_id already present in target category.",
                }
            )
            continue

        existing_id = existing_by_name.get(row["video_title"])
        if existing_id:
            results.append(
                {
                    **row,
                    "kaltura_entry_id": existing_id,
                    "status": "existing",
                    "category_id": args.category_id or "",
                    "notes": "Entry with same title already present in target category.",
                }
            )
            continue

        try:
            created = create_entry(client, row=row, category_id=args.category_id)
            results.append(created)
            existing_by_reference_id[row["reference_id"]] = created["kaltura_entry_id"]
            existing_by_name[row["video_title"]] = created["kaltura_entry_id"]
        except Exception as exc:  # pragma: no cover - network/API dependent
            results.append(
                {
                    **row,
                    "kaltura_entry_id": "",
                    "status": "error",
                    "category_id": args.category_id or "",
                    "notes": str(exc),
                }
            )

    out_json = Path(args.out_json) if args.out_json else Path(args.input).with_suffix(
        ".kaltura-import-report.json"
    )
    report = {
        "generated_at_epoch": int(time.time()),
        "category_id": args.category_id,
        "input": str(Path(args.input).resolve()),
        "results": results,
    }
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    created_count = sum(1 for row in results if row["status"] == "created")
    existing_count = sum(1 for row in results if row["status"] == "existing")
    error_count = sum(1 for row in results if row["status"] == "error")
    print(f"created={created_count} existing={existing_count} errors={error_count}")
    print(out_json)
    return 0 if error_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
