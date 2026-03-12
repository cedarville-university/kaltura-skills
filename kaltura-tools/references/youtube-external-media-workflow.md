# YouTube External Media Workflow

Use this workflow when the user wants Kaltura media entries created from YouTube videos instead of uploading local media files.

## When To Use This Path

- The Kaltura tenant has `ExternalMedia` enabled.
- The source is a YouTube watch URL, short URL, or embed URL.
- The goal is a Kaltura media entry that points to YouTube.
- The user may also want the entry assigned to a category and embedded into Canvas.

Do not use `media.addFromUrl(...)` for YouTube pages. That path is for direct media files such as `.mp4`.

## Core API Shape

Use the `ExternalMedia` plugin with the YouTube video ID as `referenceId`:

```python
from KalturaClient.Plugins.Core import KalturaMediaType
from KalturaClient.Plugins.ExternalMedia import (
    KalturaExternalMediaEntry,
    KalturaExternalMediaSourceType,
)

entry = KalturaExternalMediaEntry()
entry.mediaType = KalturaMediaType.VIDEO
entry.externalSourceType = KalturaExternalMediaSourceType.YOUTUBE
entry.referenceId = "VIDEO_ID"
entry.name = "Video title"
entry.description = "Created from a YouTube source URL"

created = client.externalMedia.externalMedia.add(entry)
```

Do not set `sourceType=URL` and `dataUrl=<watch url>` for this path. In the validated tenant workflow for this skill, the API-doc pattern above produced playable YouTube external media entries while the URL-based variant did not.

## Single-Entry Workflow

1. Verify Kaltura credentials and create an admin KS session.
2. Confirm the target category exists if the user gave a category ID.
3. Create one test external media entry first.
4. Attach the created entry to the category with `categoryEntry.add(...)`.
5. Read the entry back and verify category membership.
6. Only then proceed to bulk creation.

Category assignment:

```python
from KalturaClient.Plugins.Core import KalturaCategoryEntry

client.categoryEntry.add(
    KalturaCategoryEntry(categoryId=CATEGORY_ID, entryId=created.id)
)
```

## Bulk Workflow

Preferred input fields:

- `video_title`
- `youtube_url`
- optional `youtube_id`
- optional `module`
- optional `reference_id`
- optional `tags`
- optional `description`

Steps:

1. Normalize each row to a single `video_title` and `youtube_url`.
2. Derive `youtube_id` from the URL if the row does not provide it.
3. Use the YouTube video ID as `reference_id`.
4. Check current category contents first to avoid duplicate creates on reruns.
5. Create entries one at a time and record:
   - source title
   - YouTube URL / ID
   - created Kaltura entry ID
   - category ID
   - status
   - any error text
6. Save a JSON or TSV report for rollback and downstream embedding.

Use the bundled script for this path:

```bash
python3 scripts/import_youtube_external_media.py \
  --env-file .env \
  --input course-youtube-links.json \
  --category-id 403843412
```

Validate without writing:

```bash
python3 scripts/import_youtube_external_media.py \
  --env-file .env \
  --input course-youtube-links.tsv \
  --category-id 403843412 \
  --dry-run
```

## Rollback

Before bulk creation, tell the user the rollback data you will keep:

- created Kaltura entry IDs
- category ID used
- source title / YouTube URL / reference ID

Rollback operations:

- Remove category link: `client.categoryEntry.delete(entry_id, category_id)`
- Delete created external media entry: `client.externalMedia.externalMedia.delete(entry_id)`

Only delete entries that were created by the current run and recorded in the report.

## Canvas Follow-Up

If the user wants these entries embedded in Canvas:

1. Build Canvas-ready iframe HTML with `scripts/generate_canvas_embed.py`.
2. Map each Canvas placeholder page to exactly one Kaltura entry.
3. Back up current Canvas page bodies before replacing content.
4. Replace placeholder text with the iframe HTML.
5. Verify the iframe and entry ID are present in the saved page body.
6. Publish only pages that contain the expected embed code.

## Practical Notes

- `client.externalMedia` is a plugin proxy; the service call is `client.externalMedia.externalMedia.add(...)`.
- For YouTube-backed entries, the validated creation path is `referenceId=<youtube_id>` plus `externalSourceType=YOUTUBE`.
- Treat the watch URL as input for deriving the YouTube ID, not as the field written to the Kaltura entry.
- Tenant capability matters: if `ExternalMedia` or YouTube support is disabled in the account, the SDK surface may exist but the write call can still fail.
