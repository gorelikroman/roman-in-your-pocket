#!/usr/bin/env python3
"""Check a product pack repository against the pack standard (products/README.md).

Every pack answers the same questions in the same places, so anyone who knows one pack can
read another. This script checks the shape, not the content:

- the marketplace lists every pack in plugins/ and nothing else
- each pack has plugin.json (name = folder, a three-part version) and the product-layer skill
- product-layer/SKILL.md has `name: product-layer` and a description that carries `Names - …`
- product.md has its title, the Names line and sections 1–10 under their standard titles, in
  order (0, 8 and 9 may be absent); §2 names where the library, the product's design files, the
  tokens, the component code and the component docs live, and the spacing, type and radius tokens
- design-decisions.md exists
- source.json, when present, has repository / commit / synced, and every copy it lists exists
- a knowledge/ folder is mentioned in SKILL.md, so the critic knows it is there

Errors fail the check (exit 1). Warnings do not: placeholders still to fill, optional sections
that are absent.

    python3 scripts/check_pack.py ../my-product-packs
    python3 scripts/check_pack.py ../my-product-packs --pack roman-in-your-pocket-alpha

Standard library only.
"""
import argparse
import json
import os
import re
import sys

SECTIONS = {
    0: "Source of truth",
    1: "The product",
    2: "Design system sources",
    3: "Voice and terms",
    4: "Components",
    5: "Patterns",
    6: "Hard rules",
    7: "Motion register",
    8: "Tolerated exceptions",
    9: "Working in the design file",
    10: "Known drift and open questions",
}
OPTIONAL = {0, 8, 9}
# §2 rows: what a reader must be able to find, and the words that count as naming it.
SOURCES = {
    "the component library (design)": ("component library",),
    "the product's design files": ("product design files", "product figma files", "design files"),
    "the design tokens": ("design tokens", "token source"),
    "the component code": ("component code",),
    "the component docs (Storybook or equivalent)": ("component docs", "storybook"),
}
# Token roles §2 has to name, each by any of its words; sizes are recommended, not required.
ROLES = {"spacing": ("spacing",), "type": ("type", "typography"), "radius": ("radius", "radii")}
RECOMMENDED = {"sizes (control heights, hit area, icons, breakpoints)": ("size", "sizes", "sizing", "tap target", "hit area")}
PLACEHOLDER = re.compile(r"`<[^`>\n]+>`")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def check_pack(repo, name, errors, warnings):
    pack = os.path.join(repo, "plugins", name)
    layer = os.path.join(pack, "skills", "product-layer")
    err = lambda msg: errors.append(f"{name}: {msg}")
    warn = lambda msg: warnings.append(f"{name}: {msg}")

    try:
        plugin = json.loads(read(os.path.join(pack, ".claude-plugin", "plugin.json")))
        if plugin.get("name") != name:
            err(f"plugin.json name {plugin.get('name')!r} differs from the folder name")
        if not re.fullmatch(r"\d+\.\d+\.\d+", str(plugin.get("version", ""))):
            err("plugin.json version is not MAJOR.MINOR.PATCH")
    except (OSError, ValueError) as e:
        err(f".claude-plugin/plugin.json: {e}")

    skill_path = os.path.join(layer, "SKILL.md")
    skill = read(skill_path) if os.path.isfile(skill_path) else ""
    if not skill:
        err("skills/product-layer/SKILL.md is missing")
    else:
        front = re.match(r"---\n(.*?)\n---", skill, re.S)
        if not front or not re.search(r"^name:\s*product-layer\s*$", front.group(1), re.M):
            err("SKILL.md frontmatter: name must be product-layer")
        if not front or "Names - " not in front.group(1):
            err("SKILL.md description must list the product's names as `Names - …` (how the critic finds the pack)")

    if not os.path.isfile(os.path.join(layer, "design-decisions.md")):
        err("skills/product-layer/design-decisions.md is missing")

    product_path = os.path.join(layer, "product.md")
    if not os.path.isfile(product_path):
        err("skills/product-layer/product.md is missing")
    else:
        product = read(product_path)
        if not re.match(r"# Product layer — \S", product):
            err("product.md must start with `# Product layer — <name>`")
        if "**Names:**" not in product:
            err("product.md has no **Names:** line")
        found = [(int(n), title.strip()) for n, title in re.findall(r"^## (\d+)\. (.+)$", product, re.M)]
        numbers = [n for n, _ in found]
        if numbers != sorted(numbers) or len(set(numbers)) != len(numbers):
            err(f"product.md sections are out of order or repeated: {numbers}")
        for n, title in found:
            want = SECTIONS.get(n)
            if want is None:
                err(f"product.md §{n} is not a standard section (the standard has 0–10)")
            elif not title.lower().startswith(want.lower()):
                err(f"product.md §{n} is titled {title!r}; the standard title starts with {want!r}")
        for n, want in SECTIONS.items():
            if n not in numbers:
                (warn if n in OPTIONAL else err)(f"product.md has no §{n} {want}")
        m = re.search(r"^## 2\. .*?(?=^## \d+\. |\Z)", product, re.S | re.M)
        if m:
            section = m.group(0).lower()
            for what, words in SOURCES.items():
                if not any(w in section for w in words):
                    err(f"product.md §2 does not say where {what} live")
            has = lambda words: any(re.search(rf"\b{re.escape(w)}\b", section) for w in words)
            for role, words in ROLES.items():
                if not has(words):
                    err(f"product.md §2 does not name the {role} tokens")
            for role, words in RECOMMENDED.items():
                if not has(words):
                    warn(f"product.md §2 does not name {role}")
        left = len(PLACEHOLDER.findall(product))
        if left:
            warn(f"product.md still has {left} placeholders to fill")

    source_path = os.path.join(layer, "source.json")
    if os.path.isfile(source_path):
        try:
            source = json.loads(read(source_path))
            for key in ("repository", "commit", "synced"):
                if not source.get(key):
                    err(f"source.json: missing {key}")
            for dst in source.get("copies", {}).values():
                if not os.path.isfile(os.path.join(layer, dst)):
                    err(f"source.json lists the copy {dst}, which does not exist; run scripts/sync_pack.py")
        except ValueError as e:
            err(f"source.json: {e}")
    if os.path.isdir(os.path.join(layer, "knowledge")) and "knowledge/" not in skill:
        err("the pack has a knowledge/ folder that SKILL.md does not mention")


def main():
    ap = argparse.ArgumentParser(description="Check a product pack repository against the pack standard.")
    ap.add_argument("repo", help="the pack repository (the folder that holds .claude-plugin/ and plugins/)")
    ap.add_argument("--pack", help="check one pack only, by its folder name")
    args = ap.parse_args()
    repo = os.path.abspath(args.repo)
    errors, warnings = [], []

    plugins_dir = os.path.join(repo, "plugins")
    on_disk = sorted(d for d in os.listdir(plugins_dir) if os.path.isdir(os.path.join(plugins_dir, d))) \
        if os.path.isdir(plugins_dir) else []
    if not on_disk:
        sys.exit(f"{repo} has no plugins/ folder with packs")
    try:
        market = json.loads(read(os.path.join(repo, ".claude-plugin", "marketplace.json")))
        for key in ("name", "owner", "plugins"):
            if key not in market:
                errors.append(f"marketplace.json: missing {key}")
        listed = {p.get("name"): p.get("source") for p in market.get("plugins", [])}
        for name in on_disk:
            if name not in listed:
                errors.append(f"marketplace.json does not list {name}")
            elif os.path.normpath(str(listed[name])) != os.path.normpath(f"plugins/{name}"):
                errors.append(f"marketplace.json: {name} has source {listed[name]!r}, expected './plugins/{name}'")
        for name in listed:
            if name not in on_disk:
                errors.append(f"marketplace.json lists {name}, which is not in plugins/")
    except (OSError, ValueError) as e:
        errors.append(f".claude-plugin/marketplace.json: {e}")

    packs = [args.pack] if args.pack else on_disk
    for name in packs:
        if name not in on_disk:
            sys.exit(f"no pack {name} in {plugins_dir}")
        if not name.startswith("roman-in-your-pocket-"):
            errors.append(f"{name}: a pack's folder and plugin name start with roman-in-your-pocket-")
        check_pack(repo, name, errors, warnings)

    for w in warnings:
        print(f"warning  {w}")
    for e in errors:
        print(f"ERROR    {e}")
    if errors:
        print(f"\nerrors: {len(errors)}; packs checked: {len(packs)}.")
        return 1
    print(f"OK — packs checked: {len(packs)}; all follow the pack standard" + (f" ({len(warnings)} warnings)" if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
