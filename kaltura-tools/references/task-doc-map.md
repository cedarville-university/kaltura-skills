# Kaltura Task-to-Docs Map (Extracted)

Last validated: 2026-03-05  
SDK baseline: `KalturaApiClient==22.13.1`

## 1) Retrieve Categories

- Service/action: `category.list(filter, pager)`
- Core filter class: `KalturaCategoryFilter`
- Common filter fields:
  - `idEqual`, `idIn`
  - `parentIdEqual`
  - `fullNameStartsWith`, `ancestorIdIn`
  - `freeText`, `statusEqual`
- Sources:
  - https://developer.kaltura.com/api-docs/service/category/action/list/
  - https://developer.kaltura.com/api-docs/service/category/action/get/

## 2) Retrieve Media Entries

- Service/actions:
  - `media.list(filter, pager)`
  - `media.get(entryId, version=-1)`
- Core filter class: `KalturaMediaEntryFilter`
- Common filter fields:
  - `idEqual`, `idIn`
  - `nameLike`, `freeText`
  - `statusEqual`, `mediaTypeEqual`
  - `createdAtGreaterThanOrEqual`, `updatedAtLessThanOrEqual`
- Sources:
  - https://developer.kaltura.com/api-docs/service/media/action/list/
  - https://developer.kaltura.com/api-docs/service/media/action/get/

## 3) Retrieve Media Captions

- Service/actions:
  - `captionAsset.list(filter, pager)`
  - `captionAsset.get(captionAssetId)`
  - `captionAsset.getUrl(id, storageId=...)`
- Core filter class: `KalturaCaptionAssetFilter`
- Common filter fields:
  - `entryIdEqual`, `entryIdIn`
  - `formatEqual`, `formatIn`
  - `statusEqual`, `statusIn`
- Sources:
  - https://developer.kaltura.com/api-docs/service/captionAsset/action/list
  - https://developer.kaltura.com/api-docs/service/captionAsset/action/get/
  - https://developer.kaltura.com/api-docs/service/captionAsset/action/getUrl/

## 4) Search Media by Category ID

- Approach A (direct on media filter): `media.list(KalturaMediaEntryFilter(...), pager)`
- Relevant media filter fields:
  - `categoriesIdsMatchOr`
  - `categoriesIdsMatchAnd`
  - `categoryAncestorIdIn`
- Approach B (map category-entry first): `categoryEntry.list(KalturaCategoryEntryFilter(...), pager)` then `media.get`/`media.list`
- Relevant category-entry filter fields:
  - `categoryIdEqual`, `categoryIdIn`
  - `entryIdEqual`, `entryIdIn`
- Sources:
  - https://developer.kaltura.com/api-docs/service/media/action/list/
  - https://developer.kaltura.com/api-docs/service/categoryEntry/action/list/

## 5) Search Media by Owner

- Primary call: `media.list(filter, pager)`
- Owner-related fields in `KalturaMediaEntryFilter`:
  - `userIdEqual`, `userIdIn`
  - `creatorIdEqual`
- Notes:
  - In Kaltura, `userId` is the entry owner in most workflows.
  - Validate owner semantics in your tenant permissions model.
- Source:
  - https://developer.kaltura.com/api-docs/service/media/action/list/

## 6) Create Category

- Service/action: `category.add(category)`
- Object: `KalturaCategory`
- Minimal fields typically needed:
  - `name`
  - `parentId` (use `0` for root-level where applicable)
  - optional `description`, `tags`, `referenceId`
- Source:
  - https://developer.kaltura.com/api-docs/service/category/action/add

## 7) Add Co-Owner / Collaborator on Media

- Common API path: `baseEntry.update(entryId, baseEntry)`
- Object: `KalturaBaseEntry`
- Collaboration fields:
  - `entitledUsersEdit`
  - `entitledUsersPublish`
  - `entitledUsersView`
- Notes:
  - These fields are the standard collaboration/entitlement route for additional users.
  - True owner transfer is a separate ownership concern from entitlement lists.
- Source:
  - https://developer.kaltura.com/api-docs/service/baseEntry/action/update/

## 8) Create Video Quizzes + Questions

- Quiz-level calls:
  - `quiz.add(entryId, quiz)`
  - `quiz.update(entryId, quiz)`
  - `quiz.list(filter, pager)`
  - `quiz.getUrl(entryId, quizOutputType)`
- Quiz object: `KalturaQuiz`
- Question-level calls:
  - `cuePoint.add(cuePoint)`
  - `cuePoint.list(filter, pager)`
- Question object: `KalturaQuestionCuePoint`
- Answer model object: `KalturaOptionalAnswer`
- Helpful enums:
  - `KalturaQuestionType` (e.g., multiple choice, true/false, open question)
  - `KalturaCuePointType` includes `QUIZ_QUESTION`, `QUIZ_ANSWER`
- Sources:
  - https://developer.kaltura.com/api-docs/service/quiz
  - https://developer.kaltura.com/api-docs/service/quiz/action/add
  - https://developer.kaltura.com/api-docs/service/quiz/action/update
  - https://developer.kaltura.com/api-docs/service/quiz/action/list
  - https://developer.kaltura.com/api-docs/service/quiz/action/getUrl
  - https://developer.kaltura.com/api-docs/service/cuePoint/action/add
  - https://developer.kaltura.com/api-docs/service/cuePoint/action/list

## 9) Check Players

- Service/actions:
  - `uiConf.list(filter, pager)`
  - `uiConf.get(id)`
- Filter object: `KalturaUiConfFilter`
- Common fields:
  - `nameLike`
  - `objTypeEqual`
  - `tagsMultiLikeOr`
- Sources:
  - https://developer.kaltura.com/api-docs/service/uiConf/action/list/
  - https://developer.kaltura.com/api-docs/service/uiConf/action/get/

## 10) Generate Preview / Playback Context

- Core call: `baseEntry.getPlaybackContext(entryId, contextDataParams)`
- Params object: `KalturaEntryContextDataParams`
- Common context fields:
  - `referrer`, `userAgent`, `flavorTags`
  - `streamerType`, `mediaProtocol`
- Supporting quiz preview/download URL:
  - `quiz.getUrl(entryId, quizOutputType)`
- Sources:
  - https://developer.kaltura.com/api-docs/service/baseEntry/action/getPlaybackContext/
  - https://developer.kaltura.com/api-docs/service/quiz/action/getUrl
  - https://knowledge.kaltura.com/help/how-to-retrieve-the-download-or-streaming-url-using-api-calls

## 11) Media Analytics

- Service/actions:
  - `report.getTable(reportType, reportInputFilter, pager, ...)`
  - `report.getTotal(reportType, reportInputFilter, ...)`
- Filter object: `KalturaReportInputFilter`
- Useful analytics filters:
  - `entryIdIn`
  - `ownerIdsIn`
  - `categoriesIdsIn`
  - `fromDate`, `toDate` (or day-based fields)
  - `uiConfIdIn`, `countryIn`, `domainIn`
- Sources:
  - https://developer.kaltura.com/console/service/report/action/getTable
  - https://developer.kaltura.com/console/service/report/action/getTotal
  - https://knowledge.kaltura.com/help/how-to-export-a-report-via-api

## 12) Create External Media Entries From YouTube URLs

- Service/action:
  - `externalmedia_externalmedia.add(entry)`
  - `externalmedia_externalmedia.get(id)`
  - `externalmedia_externalmedia.list(filter, pager)`
- Object:
  - `KalturaExternalMediaEntry`
- Required fields:
  - `name`
  - `mediaType=KalturaMediaType.VIDEO`
  - `externalSourceType=KalturaExternalMediaSourceType.YOUTUBE`
  - `referenceId=<youtube_id>`
- Notes:
  - In the Python SDK, the service call path is `client.externalMedia.externalMedia.add(...)`.
  - In the validated tenant workflow, the API-doc shape with `referenceId=<youtube_id>` produced playable entries.
  - Do not use `sourceType=KalturaSourceType.URL` plus `dataUrl=<youtube watch url>` for this path.
  - Do not use `media.addFromUrl(...)` for YouTube watch pages.
- Sources:
  - https://developer.kaltura.com/api-docs/service/externalmedia_externalmedia/action/add
  - https://developer.kaltura.com/api-docs/service/externalmedia_externalmedia/action/get
  - https://developer.kaltura.com/api-docs/service/externalmedia_externalmedia/action/list

## 13) Attach Media Entries To Categories

- Service/action:
  - `categoryEntry.add(categoryEntry)`
  - `categoryEntry.list(filter, pager)`
  - `categoryEntry.delete(entryId, categoryId)`
- Object:
  - `KalturaCategoryEntry`
- Minimal fields:
  - `categoryId`
  - `entryId`
- Notes:
  - Use this immediately after external media creation when the user wants the entries grouped into a course category.
  - Keep the created entry IDs and category ID in a report so the batch can be rolled back cleanly.
- Sources:
  - https://developer.kaltura.com/api-docs/service/categoryEntry/action/add/
  - https://developer.kaltura.com/api-docs/service/categoryEntry/action/list/
  - https://developer.kaltura.com/api-docs/service/categoryEntry/action/delete/

## General References

- API overview: https://developer.kaltura.com/api-docs/Overview
- Kaltura Python SDK repo: https://github.com/kaltura/KalturaGeneratedAPIClientsPython
