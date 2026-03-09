#!/usr/bin/env python3
"""
Generate Canvas-ready Kaltura embed HTML and/or Canvas external URL.

Usage examples:
  python3 scripts/generate_canvas_embed.py --course-id 83 --entry-id 1_abc123
  python3 scripts/generate_canvas_embed.py --course-id 83 --entry-id 1_abc123 --mode both
"""

from __future__ import annotations

import argparse
import html
from pathlib import Path
from urllib.parse import quote


REQUIRED_ENV_KEYS = [
    "CANVAS_BASE_URL",
    "KALTURA_KAF_HOST",
    "KALTURA_PLAYER_SKIN",
    "EMBED_WIDTH",
    "EMBED_HEIGHT",
    "SHOW_DESCRIPTION",
    "SHOW_TITLE",
    "SHOW_TAGS",
    "SHOW_DURATION",
    "SHOW_OWNER",
    "SHOW_UPLOAD_DATE",
    "THUMB_EMBED",
    "AUTO_PLAY",
    "START_TIME",
    "END_TIME",
    "IS_PLAYLIST",
]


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


def resolve_config(env_values: dict[str, str]) -> dict[str, str]:
    missing = [key for key in REQUIRED_ENV_KEYS if not env_values.get(key)]
    if missing:
        missing_list = ", ".join(missing)
        raise ValueError(
            f"Missing required configuration keys: {missing_list}. "
            "Set them in .env or pass --env-file."
        )
    config = dict(env_values)
    config.setdefault("IFRAME_CLASS", "lti-embed")
    config.setdefault("MEDIA_TITLE", "Kaltura Media")
    config.setdefault("KALTURA_USER_ID", "admin")
    config.setdefault("KALTURA_SERVICE_URL", "https://www.kaltura.com")
    return config


def build_kaltura_url(entry_id: str, cfg: dict[str, str]) -> str:
    return (
        f"https://{cfg['KALTURA_KAF_HOST']}/browseandembed/index/media/entryid/{entry_id}"
        f"/showDescription/{cfg['SHOW_DESCRIPTION']}"
        f"/showTitle/{cfg['SHOW_TITLE']}"
        f"/showTags/{cfg['SHOW_TAGS']}"
        f"/showDuration/{cfg['SHOW_DURATION']}"
        f"/showOwner/{cfg['SHOW_OWNER']}"
        f"/showUploadDate/{cfg['SHOW_UPLOAD_DATE']}"
        f"/playerSize/{cfg['EMBED_WIDTH']}x{cfg['EMBED_HEIGHT']}"
        f"/playerSkin/{cfg['KALTURA_PLAYER_SKIN']}"
        f"/thumbEmbed/{cfg['THUMB_EMBED']}"
        f"/autoPlay/{cfg['AUTO_PLAY']}"
        f"/startTime/{cfg['START_TIME']}"
        f"/endTime/{cfg['END_TIME']}"
        f"/isPlaylist/{cfg['IS_PLAYLIST']}/"
    )


def build_canvas_external_url(course_id: str, entry_id: str, cfg: dict[str, str]) -> str:
    base = cfg["CANVAS_BASE_URL"].rstrip("/")
    kaltura_url = build_kaltura_url(entry_id=entry_id, cfg=cfg)
    encoded_kaltura_url = quote(kaltura_url, safe="")
    return (
        f"{base}/courses/{course_id}/external_tools/retrieve"
        f"?borderless=1&url={encoded_kaltura_url}"
    )


def build_iframe_html(
    course_id: str,
    entry_id: str,
    media_title: str,
    cfg: dict[str, str],
) -> str:
    src = build_canvas_external_url(course_id=course_id, entry_id=entry_id, cfg=cfg)
    width = cfg["EMBED_WIDTH"]
    height = cfg["EMBED_HEIGHT"]
    iframe_class = cfg["IFRAME_CLASS"]

    return (
        "<p>"
        f'<iframe class="{html.escape(iframe_class)}" '
        f'style="width: {html.escape(width)}px; height: {html.escape(height)}px;" '
        f'title="{html.escape(media_title, quote=True)}" '
        f'src="{html.escape(src, quote=True)}" '
        f'width="{html.escape(width)}" '
        f'height="{html.escape(height)}" '
        'allowfullscreen="allowfullscreen" '
        'webkitallowfullscreen="webkitallowfullscreen" '
        'mozallowfullscreen="mozallowfullscreen" '
        'allow="geolocation *; microphone *; camera *; midi *; encrypted-media *; autoplay *; clipboard-write *; display-capture *">'
        "</iframe>"
        "</p>"
    )


def fetch_kaltura_entry_title(entry_id: str, cfg: dict[str, str]) -> str | None:
    partner_id = cfg.get("KALTURA_PARTNER_ID", "").strip()
    admin_secret = cfg.get("KALTURA_ADMIN_SECRET", "").strip()
    if not partner_id or not admin_secret:
        return None

    try:
        from KalturaClient import KalturaClient, KalturaConfiguration
        from KalturaClient.Plugins.Core import KalturaSessionType
    except Exception:
        return None

    try:
        client = KalturaClient(KalturaConfiguration(cfg["KALTURA_SERVICE_URL"]))
        ks = client.session.start(
            secret=admin_secret,
            userId=cfg["KALTURA_USER_ID"],
            type=KalturaSessionType.ADMIN,
            partnerId=int(partner_id),
        )
        client.setKs(ks)
        entry = client.media.get(entry_id)
        name = getattr(entry, "name", None)
        if isinstance(name, str) and name.strip():
            return name.strip()
    except Exception:
        return None
    return None


def resolve_media_title(entry_id: str, cli_media_title: str | None, cfg: dict[str, str]) -> str:
    kaltura_title = fetch_kaltura_entry_title(entry_id=entry_id, cfg=cfg)
    if kaltura_title:
        return kaltura_title
    if cli_media_title:
        return cli_media_title
    return cfg["MEDIA_TITLE"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate Canvas-ready Kaltura iframe HTML and/or external URL. "
            "course_id and entry_id must be provided as runtime args."
        )
    )
    parser.add_argument("--course-id", required=True, help="Canvas course ID (runtime input)")
    parser.add_argument("--entry-id", required=True, help="Kaltura media entry ID (runtime input)")
    parser.add_argument(
        "--media-title",
        default=None,
        help="Fallback iframe title if API title lookup fails",
    )
    parser.add_argument(
        "--mode",
        choices=["iframe", "external-url", "both"],
        default="iframe",
        help="Output type",
    )
    parser.add_argument(
        "--env-file",
        default=".env",
        help="Path to env file (default: .env)",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Optional output file path. Prints to stdout if omitted.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    env_values = parse_env_file(Path(args.env_file))
    cfg = resolve_config(env_values)
    external_url = build_canvas_external_url(
        course_id=args.course_id,
        entry_id=args.entry_id,
        cfg=cfg,
    )
    iframe_html = ""
    if args.mode in {"iframe", "both"}:
        media_title = resolve_media_title(
            entry_id=args.entry_id,
            cli_media_title=args.media_title,
            cfg=cfg,
        )
        iframe_html = build_iframe_html(
            course_id=args.course_id,
            entry_id=args.entry_id,
            media_title=media_title,
            cfg=cfg,
        )

    if args.mode == "iframe":
        output = iframe_html
    elif args.mode == "external-url":
        output = external_url
    else:
        output = "\n".join(
            [
                "### Canvas External URL",
                external_url,
                "",
                "### Canvas Iframe HTML",
                iframe_html,
            ]
        )

    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
