#!/usr/bin/env python3
"""Validate the public catalog, companion file paths, and PNG headers."""

import argparse
import json
from pathlib import Path
import re
import struct
import sys


ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
PNG_PREFIX = b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR"


def png_header(path):
    with path.open("rb") as file:
        header = file.read(29)
    if not header.startswith(PNG_PREFIX) or len(header) != 29:
        raise ValueError("not a PNG header")
    return struct.unpack(">IIBBBBB", header[16:])


def validate(root, assets=True):
    try:
        catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
        config = json.loads((root / "topic_rules.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [str(error)]
    if not isinstance(catalog, dict) or not isinstance(config, dict):
        return ["catalog and topic rules must both be JSON objects"]
    errors = []
    seen = set()
    seen_names = set()
    entries = catalog.get("companions")
    if catalog.get("version") != 1 or catalog.get("sprite_version") != 2:
        errors.append("expected catalog.version=1 and sprite_version=2")
    if not isinstance(entries, list) or not entries:
        return errors + ["companions must be a non-empty list"]
    for entry in entries:
        if not isinstance(entry, dict):
            errors.append("companion entry must be an object")
            continue
        slug = entry.get("slug")
        if not isinstance(slug, str) or not SLUG.fullmatch(slug):
            errors.append(f"invalid slug: {slug!r}")
            continue
        if slug in seen:
            errors.append(f"duplicate slug: {slug}")
        seen.add(slug)
        for key in ("name", "description"):
            value = entry.get(key)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{slug}: empty or missing {key}")
            elif key == "name":
                display = value.strip().casefold()
                if display in seen_names:
                    errors.append(f"{slug}: duplicate display name")
                seen_names.add(display)

        sprite = f"companions/{slug}/spritesheet.png"
        if entry.get("spritesheet") != sprite:
            errors.append(f"{slug}: invalid spritesheet path")
        elif assets:
            try:
                path = (root / sprite).resolve(strict=True)
                if not path.is_relative_to(root.resolve()):
                    raise ValueError("sprite path points outside the repository")
                width, height, _, color, _, _, _ = png_header(path)
                if (width, height) != (1536, 2288):
                    errors.append(f"{slug}: incorrect PNG dimensions {width}×{height}")
                if color not in (3, 4, 6):
                    errors.append(f"{slug}: PNG header does not support alpha")
            except (OSError, ValueError) as error:
                errors.append(f"{slug}: {error}")
        if "preview" in entry:
            preview = f"companions/{slug}/preview.png"
            if entry["preview"] != preview:
                errors.append(f"{slug}: invalid preview path")
            elif assets:
                try:
                    path = (root / preview).resolve(strict=True)
                    if not path.is_relative_to(root.resolve()):
                        raise ValueError("preview path points outside the repository")
                    png_header(path)
                except (OSError, ValueError) as error:
                    errors.append(f"{slug} preview: {error}")

    rules = config.get("rules")
    if not isinstance(rules, dict):
        return errors + ["rules must be a JSON object"]
    if set(rules) - seen:
        extra = ", ".join(sorted(set(rules) - seen))
        errors.append(f"rules reference uncataloged slugs: {extra}")
    for key in ("minimum_score", "minimum_margin"):
        if type(config.get(key)) is not int or config[key] < 1:
            errors.append(f"{key} must be a positive integer")
    for slug, groups in rules.items():
        if not isinstance(groups, list) or not groups:
            errors.append(f"{slug}: empty or missing rule groups")
            continue
        for group in groups:
            valid = (
                isinstance(group, list) and len(group) > 1 and
                type(group[0]) is int and group[0] > 0 and
                all(isinstance(s, str) and s.strip() for s in group[1:])
            )
            if not valid:
                errors.append(f"{slug}: rule needs a positive weight and non-empty phrases")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-only", action="store_true", help="skip sprite and preview files")
    args = parser.parse_args()
    errors = validate(ROOT, assets=not args.metadata_only)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Catalog and topic rules validated" + ("." if args.metadata_only else "; PNG headers checked."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
