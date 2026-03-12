---
name: kaltura-tools
description: Build and troubleshoot Python integrations for the Kaltura video platform using the official KalturaApiClient SDK. Use when a request involves creating Kaltura sessions (KS), listing/uploading/updating/deleting media entries, working with Kaltura services from Python, or replacing raw Kaltura REST calls with SDK-based code.
---

# Kaltura Tools

## Overview

Use the official `KalturaApiClient` Python library for all Kaltura operations, not handcrafted REST calls. Create authenticated client sessions, run media workflows, and troubleshoot SDK-level errors quickly.

## Workflow

1. Confirm target operation and scope.
2. Confirm credentials and endpoint.
3. Install or verify SDK version.
4. Create KS session with SDK.
5. Execute minimal, validated service call.
6. Expand to requested workflow.

## Credentials And Endpoint

Require these values before making authenticated calls:

- `KALTURA_PARTNER_ID` (numeric partner id)
- `KALTURA_ADMIN_SECRET` (admin secret for KS generation)
- `KALTURA_USER_ID` (optional; default `admin`)
- `KALTURA_SERVICE_URL` (optional; default `https://www.kaltura.com`)

Never print full admin secrets or full KS values in output.

## Install And Verify SDK

Install or upgrade with:

```bash
python3 -m pip install --upgrade KalturaApiClient
```

Use helper script for version checks and connectivity:

```bash
python3 scripts/kaltura_client_ops.py versions
python3 scripts/kaltura_client_ops.py session --show-ks
python3 scripts/kaltura_client_ops.py list-media --page-size 5
```

Create YouTube-backed external media entries and attach them to a category:

```bash
python3 scripts/import_youtube_external_media.py \
  --env-file .env \
  --input course-youtube-links.json \
  --category-id 403843412
```

For YouTube imports, prefer the API-doc creation shape: set `externalSourceType=YOUTUBE` and `referenceId=<youtube_id>`. Do not use the watch URL as `dataUrl` for this workflow.

Generate Canvas-ready embed HTML from env defaults and runtime IDs:

```bash
python3 scripts/generate_canvas_embed.py --env-file .env --course-id 83 --entry-id 1_7vklgzf2 --mode iframe
```

`generate_canvas_embed.py` resolves iframe title from the Kaltura media entry first (via `entry_id`), then falls back to `--media-title` or `MEDIA_TITLE`.

## Minimal Auth Pattern

Use this pattern for all authenticated calls:

```python
from KalturaClient import KalturaClient, KalturaConfiguration
from KalturaClient.Plugins.Core import KalturaSessionType

config = KalturaConfiguration("https://www.kaltura.com")
client = KalturaClient(config)

ks = client.session.start(
    secret=ADMIN_SECRET,
    userId=USER_ID,
    type=KalturaSessionType.ADMIN,
    partnerId=PARTNER_ID,
)
client.setKs(ks)
```

## Core Media Pattern

List media with explicit filter and pager:

```python
from KalturaClient.Plugins.Core import KalturaMediaEntryFilter, KalturaFilterPager

media_filter = KalturaMediaEntryFilter()
pager = KalturaFilterPager(pageSize=5, pageIndex=1)
response = client.media.list(media_filter, pager)
```

For additional patterns (entry creation and URL ingest), read `references/python-sdk-workflows.md`.
For YouTube-backed external media entry creation and category assignment, read `references/youtube-external-media-workflow.md`.
For task-specific endpoint mapping and extracted key params, read `references/task-doc-map.md`.
For your notebook-derived, already-used workflows, read `references/playground-workflows.md`.
For Canvas iframe/external URL generation, read `references/canvas-embed-workflow.md`.

## Execution Rules

- Prefer SDK methods over direct HTTP calls.
- Start with read-only operations (`get`, `list`) before write operations.
- Ask for explicit confirmation before destructive actions (`delete`, bulk updates).
- Return concrete code snippets that match the user’s partner/account context.
- Use `scripts/kaltura_client_ops.py` when quick verification is enough.
