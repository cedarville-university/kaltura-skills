# Kaltura Python SDK Workflows

## Prerequisites

- Install SDK: `python3 -m pip install --upgrade KalturaApiClient`
- Set credentials:
  - `KALTURA_PARTNER_ID`
  - `KALTURA_ADMIN_SECRET`
  - `KALTURA_USER_ID` (optional, default `admin`)
  - `KALTURA_SERVICE_URL` (optional, default `https://www.kaltura.com`)

## Bootstrap Client And KS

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

## List Recent Media Entries

```python
from KalturaClient.Plugins.Core import KalturaMediaEntryFilter, KalturaFilterPager

media_filter = KalturaMediaEntryFilter()
pager = KalturaFilterPager(pageSize=10, pageIndex=1)
response = client.media.list(media_filter, pager)

for entry in response.objects or []:
    print(entry.id, entry.name, entry.mediaType)
```

## Create Entry Metadata, Then Ingest From URL

```python
from KalturaClient.Plugins.Core import KalturaMediaEntry, KalturaMediaType

entry = KalturaMediaEntry(
    name="Demo Upload",
    description="Created by API",
    mediaType=KalturaMediaType.VIDEO,
)
created = client.media.add(entry)

ingested = client.media.addFromUrl(created, "https://example.com/video.mp4")
print(ingested.id)
```

Use this for direct media files, not YouTube watch pages.

## Create External Media Entry From YouTube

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
entry.name = "YouTube-backed entry"
entry.description = "Created from a YouTube source URL"

created = client.externalMedia.externalMedia.add(entry)
print(created.id)
```

Use the YouTube ID for `referenceId`. Do not send the watch URL via `dataUrl` for this flow.

## Attach Entry To Category

```python
from KalturaClient.Plugins.Core import KalturaCategoryEntry

client.categoryEntry.add(
    KalturaCategoryEntry(categoryId=403843412, entryId=created.id)
)
```

## Read Back And Verify Category Membership

```python
from KalturaClient.Plugins.Core import KalturaCategoryEntryFilter, KalturaFilterPager

created = client.externalMedia.externalMedia.get("ENTRY_ID")
category_filter = KalturaCategoryEntryFilter(entryIdEqual="ENTRY_ID")
pager = KalturaFilterPager(pageSize=20, pageIndex=1)
links = client.categoryEntry.list(category_filter, pager)

print(created.id, created.name)
for item in links.objects or []:
    print(item.entryId, item.categoryId)
```

## Fetch Single Entry

```python
entry = client.media.get("ENTRY_ID")
print(entry.id, entry.name, entry.status)
```

## Update Entry Metadata

```python
from KalturaClient.Plugins.Core import KalturaMediaEntry

update_obj = KalturaMediaEntry(name="Renamed title")
updated = client.media.update("ENTRY_ID", update_obj)
print(updated.id, updated.name)
```

## Delete Entry

```python
client.media.delete("ENTRY_ID")
```

Confirm destructive actions before executing delete calls.

## Troubleshooting

- If auth fails, verify partner ID, admin secret, and service URL first.
- If YouTube external media creation fails, verify the tenant has `ExternalMedia` and YouTube source support enabled.
- If requests fail with permission errors, verify KS type (`ADMIN`) and user privileges.
- If object fields appear missing, inspect service response objects with `vars(obj)` for debugging.
- Prefer incremental validation:
  1. `session.start`
  2. `media.list`
  3. one test write operation
  4. bulk write operation
