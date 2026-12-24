#!/usr/bin/env python3
"""Validate shops.yaml against schema/shops.schema.json, semantic rules, and SKILL.md frontmatter."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SHOPS = ROOT / "shops.yaml"
DEFAULT_SCHEMA = ROOT / "schema" / "shops.schema.json"
DEFAULT_SKILL = ROOT / "SKILL.md"


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must parse to a YAML mapping")
    return data


def is_valid_https_uri(value: str) -> bool:
    parsed = urllib.parse.urlsplit(value)
    return parsed.scheme == "https" and bool(parsed.netloc) and not any(ch.isspace() for ch in value)


def validate_skill_frontmatter(skill_path: Path = DEFAULT_SKILL) -> list[str]:
    if not skill_path.exists():
        return [f"Missing {skill_path.name}"]
    text = skill_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return [f"{skill_path.name} must begin with YAML frontmatter ('---')"]
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return [f"{skill_path.name} frontmatter is not properly closed with '---'"]
    meta = yaml.safe_load(parts[1]) or {}
    errors: list[str] = []
    if not isinstance(meta, dict):
        return [f"{skill_path.name} frontmatter must be a YAML mapping"]
    if not meta.get("name"):
        errors.append(f"{skill_path.name} frontmatter missing required 'name'")
    if not meta.get("description"):
        errors.append(f"{skill_path.name} frontmatter missing required 'description'")
    return errors


def validate_catalog(shops_path: Path = DEFAULT_SHOPS, schema_path: Path = DEFAULT_SCHEMA) -> list[str]:
    errors: list[str] = []
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    data = load_yaml(shops_path)

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"Schema error at {loc}: {err.message}")

    shops = data.get("shops")
    if not isinstance(shops, list):
        return errors

    seen_ids: set[str] = set()
    seen_urls: dict[str, str] = {}
    seen_quote_urls: dict[str, str] = {}

    for idx, shop in enumerate(shops):
        if not isinstance(shop, dict):
            continue
        shop_id = shop.get("id", f"<index:{idx}>")

        if shop_id in seen_ids:
            errors.append(f"Duplicate shop id: '{shop_id}'")
        seen_ids.add(shop_id)

        # Explicit HTTPS URI hygiene across all URL fields
        mcp = shop.get("mcp") or {}
        for field_name, val in (
            ("website", shop.get("website")),
            ("quote_url", shop.get("quote_url")),
            ("docs_url", shop.get("docs_url")),
            ("llms_txt", shop.get("llms_txt")),
            ("mcp.url", mcp.get("url")),
            ("mcp.assistant_url", mcp.get("assistant_url")),
        ):
            if isinstance(val, str) and not is_valid_https_uri(val):
                errors.append(f"Shop '{shop_id}': invalid HTTPS URL in {field_name}: '{val}'")

        url = mcp.get("url")
        if isinstance(url, str):
            norm_url = url.rstrip("/").lower()
            if norm_url in seen_urls:
                errors.append(
                    f"Duplicate mcp.url '{url}' shared by '{seen_urls[norm_url]}' and '{shop_id}'"
                )
            seen_urls[norm_url] = shop_id

        qurl = shop.get("quote_url")
        if isinstance(qurl, str):
            norm_qurl = qurl.rstrip("/").lower()
            if norm_qurl in seen_quote_urls:
                errors.append(
                    f"Duplicate quote_url '{qurl}' shared by '{seen_quote_urls[norm_qurl]}' and '{shop_id}'"
                )
            seen_quote_urls[norm_qurl] = shop_id

        # Transport vs endpoint consistency & official flag hygiene
        if mcp:
            tr = mcp.get("transport")
            if tr in ("streamable-http", "sse") and not mcp.get("url"):
                errors.append(f"Shop '{shop_id}': transport '{tr}' requires mcp.url")
            if tr in ("stdio", "local-app") and not mcp.get("package"):
                errors.append(f"Shop '{shop_id}': transport '{tr}' requires mcp.package")
        elif "official" in shop:
            errors.append(f"Shop '{shop_id}': 'official' flag is only used on MCP-enabled shops")

        processes = shop.get("processes") or {}
        if isinstance(processes, dict):
            for proc_key, spec in processes.items():
                if isinstance(spec, dict):
                    pqurl = spec.get("quote_url")
                    if isinstance(pqurl, str) and not is_valid_https_uri(pqurl):
                        errors.append(
                            f"Shop '{shop_id}': invalid HTTPS URL in processes.{proc_key}.quote_url: '{pqurl}'"
                        )
        manufactured_in = shop.get("manufactured_in") or {}
        if isinstance(manufactured_in, dict) and isinstance(processes, dict):
            for proc_key in manufactured_in:
                if proc_key not in processes:
                    errors.append(
                        f"Shop '{shop_id}': manufactured_in references '{proc_key}', "
                        f"which is not defined under processes ({sorted(processes.keys())})"
                    )

        ships_to = set(shop.get("ships_to") or [])
        if "GLOBAL" in ships_to and len(ships_to) > 1:
            errors.append(
                f"Shop '{shop_id}': ships_to combines GLOBAL with specific regions ({sorted(ships_to)})"
            )
        ships_exclude = set(shop.get("ships_to_exclude") or [])
        overlap = ships_to & ships_exclude
        if overlap:
            errors.append(
                f"Shop '{shop_id}': ships_to and ships_to_exclude overlap on {sorted(overlap)}"
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Tool or Die shops.yaml")
    parser.add_argument("--shops", type=Path, default=DEFAULT_SHOPS)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    args = parser.parse_args()

    errors = validate_catalog(args.shops, args.schema)
    if args.shops.resolve() == DEFAULT_SHOPS.resolve():
        errors.extend(validate_skill_frontmatter(DEFAULT_SKILL))
    if errors:
        print(f"Validation failed with {len(errors)} error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    data = load_yaml(args.shops)
    print(f"OK: {len(data['shops'])} shops validated against {args.schema.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
