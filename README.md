# Kaltura Skills

This repository contains a Codex skill for working with Kaltura through the official Python SDK.

To install from GitHub in Codex, ask it to use the `skill-installer` skill with `cedarville-university/kaltura-skills`.

e.g., Use $skill-installer to install the Codex skill from GitHub repo cedarville-university/kaltura-skills.

Current skill:

- `kaltura-tools`

The skill covers:

- Kaltura API session setup with `KalturaApiClient`
- media, category, caption, quiz, and reporting workflows
- YouTube-backed external media creation
- Canvas-ready Kaltura iframe and external URL generation

## Repository Layout

- [kaltura-tools](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools)
- [CHANGELOG.md](/Users/hye/Documents/GitHub/kaltura-skills/CHANGELOG.md)

## Install Locally

Install the skill into your local Codex skills folder:

```bash
rsync -a --delete /Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/ /Users/hye/.codex/skills/kaltura-tools/
```

Then invoke it in Codex with:

```text
$kaltura-tools
```

## Main Workflows

Skill entry point:

- [SKILL.md](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/SKILL.md)

References:

- [python-sdk-workflows.md](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/references/python-sdk-workflows.md)
- [task-doc-map.md](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/references/task-doc-map.md)
- [youtube-external-media-workflow.md](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/references/youtube-external-media-workflow.md)
- [canvas-embed-workflow.md](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/references/canvas-embed-workflow.md)
- [playground-workflows.md](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/references/playground-workflows.md)

Helper scripts:

- [kaltura_client_ops.py](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/scripts/kaltura_client_ops.py)
- [generate_canvas_embed.py](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/scripts/generate_canvas_embed.py)
- [import_youtube_external_media.py](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/scripts/import_youtube_external_media.py)

## Configuration

Template configuration lives in:

- [kaltura-tools/.env.example](/Users/hye/Documents/GitHub/kaltura-skills/kaltura-tools/.env.example)

Values you need to provide in `.env`:

- `KALTURA_PARTNER_ID`
- `KALTURA_ADMIN_SECRET`
- `KALTURA_USER_ID`
- `KALTURA_SERVICE_URL`
- `CANVAS_BASE_URL`
- `KALTURA_KAF_HOST`
- `KALTURA_PLAYER_SKIN`

The template already includes default non-secret display settings for iframe generation.

Default values already provided in the template:

- `EMBED_WIDTH=608`
- `EMBED_HEIGHT=402`
- `IFRAME_CLASS=lti-embed`
- `SHOW_DESCRIPTION=false`
- `SHOW_TITLE=false`
- `SHOW_TAGS=false`
- `SHOW_DURATION=false`
- `SHOW_OWNER=false`
- `SHOW_UPLOAD_DATE=false`
- `THUMB_EMBED=0`
- `AUTO_PLAY=0`
- `START_TIME=0`
- `END_TIME=0`
- `IS_PLAYLIST=0`
- `MEDIA_TITLE=Kaltura Media`

If you do not already have the Kaltura or Canvas tenant settings, ask your KMC admins for the correct values.

Runtime values such as Canvas `course_id` and Kaltura `entry_id` are passed as script arguments, not stored in env.
