# Playground Workflow Inventory

Source notebook: `/Users/hye/Documents/GitHub/canvas-tools-ctl/kaltura/playground.ipynb`  
Last extracted: 2026-03-05

## Executed Workflows (Confirmed by `execution_count`)

## 1) Session Bootstrap

- Cell: `1` (`execution_count=1`)
- Pattern used:
  - `client.session.start(token, userid, KalturaSessionType.ADMIN, pid, None, "disableentitlement")`
  - `client.setKs(ks)`
- Notes:
  - Uses values from local `kaltura.json`.
  - KS was printed to output in the notebook.

## 2) Media Search by Category + Paged CSV Export

- Cell: `20` (`execution_count=2`)
- Pattern used:
  - `KalturaMediaEntryFilter().categoriesIdsMatchOr = <category_id>`
  - `client.media.list(filter, pager)` with `pager.pageSize=200`
  - paged loop via `pager.setPageIndex(current)`
  - write `entry_id, name, duration, created_at` to CSV
- Notes:
  - This is the most complete “production-like” batch workflow in the notebook.

## Implemented Helper Workflows (Defined and Ready)

All of these are defined in cell `1` and can be reused directly.

## Category Management

- `addCategory(client, name, parentid)` -> `client.category.add(...)`
- `delCategory(client, catid)` -> `client.category.delete(...)`
- `moveCategory(client, catids, parentid)` -> `client.category.move(...)`

## Category-Entry Management

- `addCategoryEntry(client, entryid, catid)` -> `client.categoryEntry.add(...)`
- `delCategoryEntry(client, entryid, catid)` -> `client.categoryEntry.delete(...)`

## Media Search Patterns

- `getEntriesInCategory(client, catid, pageindex=1)`:
  - uses `KalturaMediaEntryFilter.categoriesIdsMatchOr`
  - calls `client.media.list(...)`
- `searchEntries(client, pageindex=1, searchtext="")`:
  - uses `KalturaMediaEntryFilter.nameLike`
  - calls `client.media.list(...)`
- `getEntriesByUserId(client, userid, pageindex=1)`:
  - uses `KalturaMediaEntryFilter.userIdEqual`
  - calls `client.media.list(...)`

## Captions / Transcript Retrieval

- `getCaptionAsset(client, entryid)`:
  - sets `entryIdEqual`
  - calls `client.caption.captionAsset.list(...)`
- `save_file(url, filename)`:
  - downloads file using `urllib.request.urlretrieve(...)`
- Caption extraction cells (`14`, `15`) show:
  - reading `associatedTranscriptIds`
  - downloading each transcript asset via `client.attachment.attachmentAsset.serve(id)`
  - generating CSV mapping `entryid, entryname, txt_id, json_id`

## Quiz Creation Pipeline

- `clone_media(client, entry_id)` -> `client.baseEntry.clone(...)`
- `create_quiz_entry(source_entry_id, quiz=None)`:
  - clones source entry
  - creates quiz via `client.quiz.quiz.add(...)`
  - renames cloned entry with `client.baseEntry.update(...)`
- `update_quiz_entry(client, quiz_entry_id, quiz)` -> `client.quiz.quiz.update(...)`
- `add_mc_question_cue(entry_id, question)`:
  - builds `KalturaQuestionCuePoint`
  - appends `KalturaOptionalAnswer`
  - writes cue via `client.cuePoint.cuePoint.add(...)`
- `add_video_quiz(source_entry_id, quiz_file, quiz=None)`:
  - reads JSON question set
  - creates quiz entry
  - posts each question cue

## Other Prepared Patterns

- Question inspection cell (`3`):
  - filter with `KalturaQuestionCuePointFilter.entryIdEqual`
  - list with `client.cuePoint.cuePoint.list(filter, pager)`
- User lookup + owner-based media loop (cell `18`):
  - `client.user.get(userid)`
  - `getEntriesByUserId(...)`
- Direct media URL fetch (cell `24`):
  - `m = client.media.get(entry_id)` then `m.dataUrl`
- Analytics scaffold (cell `17`):
  - `KalturaReportInputFilter.fromDay`, `toDay` assigned
  - report execution call not yet implemented in notebook cell

## Workflow Coverage vs Your Target Tasks

- Covered strongly:
  - search by category id
  - search by owner
  - create category
  - add category entries
  - create video quizzes with questions
  - captions retrieval/download
  - media preview/data URL pattern
- Partially covered:
  - media analytics (filter scaffold exists, report calls not shown in executed cells)
  - player checks (embed snippet present as comment, no `uiConf` calls in notebook)
- Not explicitly shown in notebook:
  - co-owner via `entitledUsersEdit/Publish/View` fields (supported in skill docs but not used in playground)

## Practical Notes For Skill Usage

- Treat cell `20` as the baseline pattern for robust pagination/export workflows.
- Reuse quiz helpers as a bundled script candidate if you want to operationalize them outside the notebook.
- Avoid printing full KS tokens in future runs.
