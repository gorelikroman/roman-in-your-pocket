#!/usr/bin/env python3
"""Refresh a product pack from the repository its product keeps its design system in.

A pack is a portable copy: it has to work where the product's repository is not available.
`source.json` in the pack's `skills/product-layer/` folder says where the pack came from and
what it carries:

    {
      "repository": "<owner>/<repo>",           the source repository
      "commit": "<short sha>",                   the commit the pack was taken from
      "synced": "<YYYY-MM-DD>",
      "watch": ["docs/design-handbook"],         paths whose changes product.md has to absorb
      "log": "docs/handbook/decisions.md",       optional: the decisions log kept in the source;
                                                 design-decisions.md becomes a snapshot of it
      "log_note": "<one sentence>",              optional: added to the snapshot's header
      "copies": {                                optional: files copied into the pack as they are
        "docs/handbook/tokens.md": "knowledge/tokens.md"
      }
    }

This script compares the pack with a checkout of that repository and:

  --check      reports what is out of date; exits 1 when the pack is behind (usable in CI)
  (default)    refreshes the mechanical parts: the copies (Markdown ones get a banner, and links
               between copied files are rewritten to stay inside the pack), the snapshot of the
               log, the commit in source.json and in product.md, and a minor version bump in
               plugin.json. It then lists the watched files that changed: product.md summarises
               them in prose, and prose is updated by a person or by the critic, never here.

    python3 scripts/sync_pack.py ../my-product-packs/plugins/roman-in-your-pocket-alpha --source ../alpha-ds --check
    python3 scripts/sync_pack.py ../my-product-packs/plugins/roman-in-your-pocket-alpha --source ../alpha-ds

Files are read from the revision (`--rev`, default HEAD), not from the working tree, so a pack
never carries uncommitted text. To list what changed, the checkout must contain the recorded
commit; in a shallow clone run `git -C <source> fetch --depth=500 origin` first. Standard
library only.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

BANNER = "<!-- COPY of {src} in {repo}. Edit the source, then run Roman in your Pocket scripts/sync_pack.py. -->\n\n"
LOG_HEADER = ("<!-- Snapshot of {repo} {log} at commit {commit}, taken {date} by Roman in your Pocket\n"
              "     scripts/sync_pack.py. The canonical log lives in the source repository: edit it there and\n"
              "     refresh this copy.{note} -->\n\n")
HEADER_RE = re.compile(r"\A<!-- Snapshot of .*?-->\n\n", re.S)


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode and check:
        sys.exit(f"git {' '.join(args)} failed in {repo}:\n{r.stderr.strip()}")
    return r.stdout if not r.returncode else None


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def flatten_links(text, copies, repo_name, dst="", log=None):
    """Links between copied files point at the copies, a link to the decisions log points at its
    snapshot; any other relative link names its path in the source repository, because that
    file does not travel with the pack."""
    by_base = {os.path.basename(s): os.path.relpath(d, os.path.dirname(dst) or ".") for s, d in copies.items()}
    if log:
        by_base[os.path.basename(log)] = os.path.relpath("design-decisions.md", os.path.dirname(dst) or ".")

    def fix(m):
        label, target = m.group(1), m.group(2)
        if target.startswith(("http", "#", "mailto:")):
            return m.group(0)
        path, _, anchor = target.partition("#")
        base = os.path.basename(path)
        if base in by_base:
            return f"[{label}]({by_base[base]}{'#' + anchor if anchor else ''})"
        return f"{label} (`{path}` in the {repo_name} repository)"

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", fix, text)


def main():
    ap = argparse.ArgumentParser(description="Refresh a product pack from its source repository.")
    ap.add_argument("pack", help="the pack's folder: <pack repository>/plugins/roman-in-your-pocket-<slug>")
    ap.add_argument("--source", required=True, help="path to a checkout of the repository named in source.json")
    ap.add_argument("--rev", default="HEAD", help="revision to sync to (default: HEAD; e.g. origin/main)")
    ap.add_argument("--check", action="store_true", help="report only; exit 1 when the pack is behind")
    args = ap.parse_args()

    pack = os.path.abspath(args.pack)
    layer = os.path.join(pack, "skills", "product-layer")
    source_path = os.path.join(layer, "source.json")
    if not os.path.isfile(source_path):
        sys.exit(f"{source_path} not found: a pack without source.json has no source repository to follow")
    src = json.loads(read(source_path))
    repo = os.path.abspath(args.source)
    if git(repo, "rev-parse", "--git-dir", check=False) is None:
        sys.exit(f"{repo} is not a git checkout; pass --source")
    repo_name = src.get("repository", os.path.basename(repo))
    short_name = repo_name.split("/")[-1]
    old = src.get("commit", "")
    new = git(repo, "rev-parse", "--short=8", args.rev).strip()
    copies = src.get("copies", {})
    log = src.get("log")
    watch = src.get("watch", [])
    watch = [watch] if isinstance(watch, str) else list(watch)
    today = datetime.date.today().isoformat()

    # 1. Copies and the log: compare content, so a moved commit alone is not "behind".
    stale, missing, wanted = [], [], {}
    for s, d in copies.items():
        data = git(repo, "show", f"{new}:{s}", check=False)
        if data is None:
            missing.append(s)
            continue
        if s.endswith(".md"):
            data = BANNER.format(src=s, repo=repo_name) + flatten_links(data, copies, short_name, d, log)
        wanted[d] = data
        path = os.path.join(layer, d)
        if not os.path.exists(path) or read(path) != data:
            stale.append(d)
    extra = []
    for d in {os.path.dirname(d) for d in copies.values() if os.path.dirname(d)}:
        folder = os.path.join(layer, d)
        if os.path.isdir(folder):
            for name in sorted(os.listdir(folder)):
                rel = os.path.join(d, name)
                if os.path.isfile(os.path.join(folder, name)) and rel not in copies.values():
                    extra.append(rel)

    log_stale, log_body = False, None
    if log:
        log_body = git(repo, "show", f"{new}:{log}", check=False)
        if log_body is None:
            missing.append(log)
        else:
            path = os.path.join(layer, "design-decisions.md")
            have = HEADER_RE.sub("", read(path)) if os.path.exists(path) else None
            log_stale = have != log_body

    # 2. Watched files changed since the recorded commit: the prose of product.md follows them.
    changed, comparable = [], bool(old) and git(repo, "cat-file", "-e", f"{old}^{{commit}}", check=False) is not None
    if watch and comparable:
        out = git(repo, "diff", "--name-status", old, new, "--", *watch)
        skip = set(copies) | ({log} if log else set())
        for line in out.splitlines():
            parts = line.split("\t")
            if parts[-1].endswith((".md", ".json")) and parts[-1] not in skip:
                changed.append((parts[0][0], parts[-1]))

    behind = bool(stale or log_stale or changed or missing or extra)
    name = os.path.basename(pack)
    if not behind:
        print(f"{name} is current: nothing changed since {old or 'the last sync'} ({short_name} {new}).")
        if watch and not comparable:
            print(f"  note: commit {old or '(none recorded)'} is not in {repo}, so changes to the watched files "
                  f"could not be listed; fetch more history (git -C {repo} fetch --depth=500 origin).")
        return 0

    print(f"{name} is behind {short_name} {new} (recorded: {old or 'none'}).\n")
    for d in stale:
        print(f"  copy out of date   {d}")
    if log_stale:
        print(f"  log changed        {log} → design-decisions.md")
    for s in missing:
        print(f"  MISSING in source  {s}")
    for d in extra:
        print(f"  not in source.json {d} (a file in a generated folder that no copy produces)")
    kinds = {"A": "new", "M": "changed", "D": "removed", "R": "renamed"}
    for status, path in changed:
        print(f"  {kinds.get(status, status):18} {path}")
    if watch and not comparable:
        print(f"  note: commit {old or '(none recorded)'} is not in {repo}; changes to the watched files were not "
              f"listed (git -C {repo} fetch --depth=500 origin).")
    if missing:
        print("\nA source file is missing: fix `copies` / `log` in source.json, then run again.")
        return 1
    if args.check:
        print("\nRun without --check to refresh the pack.")
        return 1

    for d in stale:
        write(os.path.join(layer, d), wanted[d])
    if log:
        note = (" " + src["log_note"].strip()) if src.get("log_note") else ""
        write(os.path.join(layer, "design-decisions.md"),
              LOG_HEADER.format(repo=repo_name, log=log, commit=new, date=today, note=note) + log_body)

    product_path = os.path.join(layer, "product.md")
    if os.path.exists(product_path):
        product = read(product_path)
        if old:
            product = product.replace(f"@{old}", f"@{new}").replace(f"commit `{old}`", f"commit `{new}`")
        product = re.sub(r"Last updated: \d{4}-\d{2}-\d{2}", f"Last updated: {today}", product, count=1)
        write(product_path, product)

    src.update(commit=new, synced=today)
    write(source_path, json.dumps(src, indent=2, ensure_ascii=False) + "\n")

    plugin_path = os.path.join(pack, ".claude-plugin", "plugin.json")
    plugin = json.loads(read(plugin_path))
    major, minor, _patch = (int(x) for x in plugin["version"].split("."))
    plugin["version"] = f"{major}.{minor + 1}.0"
    write(plugin_path, json.dumps(plugin, indent=2, ensure_ascii=False) + "\n")

    print(f"\nRefreshed: {len(stale)} copies{', design-decisions.md' if log else ''}, source.json, "
          f"the commit in product.md, version {plugin['version']}.")
    if extra:
        print("Left alone: the files no copy produces; delete them or add them to `copies`.")
    if changed:
        print("\nproduct.md summarises these files; update its prose by hand or ask the critic "
              "(\"refresh the layer from these chapters\"):")
        for _status, path in changed:
            print(f"  - {path}")
        print(f"  (diff: git -C {repo} diff {old} {new} -- <file>)")
    print(f"\nThen run scripts/check_pack.py on the pack repository, commit and push; teammates run "
          f"`claude plugin update {name}@<marketplace>`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
