# Changelog

## 2026-03-10

### kaltura-tools

- Updated the YouTube external-media workflow to use the API-doc creation shape:
  - `externalSourceType=KalturaExternalMediaSourceType.YOUTUBE`
  - `referenceId=<youtube_id>`
- Documented that the URL-based variant using `sourceType=URL` and `dataUrl=<youtube watch url>` did not produce playable entries in the validated tenant workflow.
- Updated the bulk import script to create and dedupe YouTube entries by `referenceId`.
