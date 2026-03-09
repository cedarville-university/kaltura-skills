# Canvas Embed Workflow

Generate Canvas-ready Kaltura embed code from env configuration and runtime IDs.

## What is fixed in env

Put reusable defaults in `.env` using `./.env.example`:

- Canvas domain/base URL
- Kaltura KAF host and player skin
- player size and display toggles
- autoplay and timing flags

Do not store `course_id` or `entry_id` in env.

## What must be provided at runtime

- `course_id`
- `entry_id`
- optional `media_title` fallback

## Command

```bash
python3 scripts/generate_canvas_embed.py \
  --env-file .env \
  --course-id 83 \
  --entry-id 1_7vklgzf2 \
  --media-title "Lecture Video" \
  --mode both
```

Modes:

- `iframe`: output only Canvas iframe HTML (default)
- `external-url`: output only Canvas external URL
- `both`: output both values

Title resolution for iframe:

1. Fetch Kaltura media entry title by `entry_id` (preferred)
2. Use `--media-title` if API lookup fails
3. Use `MEDIA_TITLE` from env as final fallback

## Save to file

```bash
python3 scripts/generate_canvas_embed.py \
  --env-file .env \
  --course-id 83 \
  --entry-id 1_7vklgzf2 \
  --mode iframe \
  --out temp/embed.html
```

## Workflow steps

1. Copy `.env.example` to `.env`.
2. Fill tenant-level values once.
3. Run script with `--course-id` and `--entry-id`.
4. Paste generated iframe HTML into Canvas page content, or use generated external URL for module External URL item.
