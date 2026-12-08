# Product layers

The skill's core is design-system-agnostic. A **product layer** adds one product's design
system, patterns, voice and decisions on top of it, so building and reviewing that product
use its real components and its own rules.

```
universal rules      lenses/, catalog/, foundations/          — this skill, never product-specific
company layer        products/_company/product.md             — optional: what all products share
product layer        product.md                               — the product's design system and patterns
                     design-decisions.md                      — the product's decisions log, grown by reviews
```

The core ships no product layer. A layer lives in one of three places:

| Where | Who gets it | When to use |
|---|---|---|
| A **product pack** — a separate plugin, `roman-in-your-pocket-<slug>` | whoever installs the pack | the usual way: teams install only the products they work on, and the core stays shareable |
| The product repository's `.roman-in-your-pocket/` | anyone working in that repository | developers and QA inside the product's code |
| `products/<slug>/` in a private copy of this skill | everyone with that copy | a single-product team that keeps its own fork |

## How a layer is loaded

1. **By name.** The request names the product; the name is matched against the title and
   the `Names` line of every layer — installed packs (an available skill named
   `roman-in-your-pocket-<slug>:product-layer`), this folder, and the working repository's
   `.roman-in-your-pocket/product.md` (list every name people actually use: the official one,
   localized ones, the repo slug).
2. **By repository.** No name in the request, and the working repository has
   `.roman-in-your-pocket/product.md` (a product repo can keep its layer there instead of in this
   folder) → that layer. If a named product and the repository's layer disagree, the name
   wins and the mismatch is pointed out.
3. **Otherwise** universal rules only — a product is never guessed. The first line of the
   deliverable says so and lists the available layers, so the requester can name one.
4. The skill loads `products/_company/product.md` if it exists, then the product's
   `product.md` and `design-decisions.md`. The product wins over the company where they
   differ.

Switching is per request: "now the same screen in Beta" loads Beta's layer and drops
Alpha's. Every deliverable starts with the active layer ("Product: Alpha"), so a report can
never be read as the wrong product's.

## Precedence

A product layer is "the project's confirmed decisions" in the precedence order of
`SKILL.md`: it outranks universal `warning` and `note` rules, never a universal `blocking`
one. The **hard rules** section of `product.md` is the project's hard rules of the review
method (§4.5): breaking one is `debt` with no `context` exception.

## The pack standard

Every pack answers the same questions in the same places, so a person or an agent who knows one
pack can read any other. `scripts/check_pack.py <pack-repo>` checks it.

| Question | Where the answer is |
|---|---|
| Which product is this, and which is it not? | `SKILL.md` description (`Names - …`), `product.md` header |
| Where does the truth live, and which commit is this pack from? | `product.md` §0, `source.json` |
| Where is what in the design tool: the library, the product's files, pages, the handoff section? | `product.md` §2, rows "Component library" and "Product design files" |
| Where are the components documented, and how do I open or run that? | `product.md` §2, row "Component docs / Storybook" |
| Which tokens exist: colour, type, spacing, radius, sizes, elevation, motion? | `product.md` §2 token roles; full values in `knowledge/` when the pack carries them |
| Which component in which situation? | `product.md` §4 |
| How are screens put together, and which states does a flow draw? | `product.md` §5 |
| What is never allowed? | `product.md` §6 |
| How does it move? | `product.md` §7 |
| How do I work in the design file and in the code? | `product.md` §9 |
| What is decided, what is open, what is known to be behind? | `design-decisions.md`, `product.md` §8 and §10 |

`product.md` keeps its eleven sections under the same numbers and titles in every pack
(`_template/product.md`). §0, §8 and §9 may be absent when the product has nothing to say
there; no other section is added, renumbered or renamed. What does not fit a section goes into
a subsection of the nearest one.

A pack holds the same files in every product; only the last three are optional:

```
plugins/roman-in-your-pocket-<slug>/
  .claude-plugin/plugin.json                 name: roman-in-your-pocket-<slug>, version
  skills/product-layer/SKILL.md              the product's names; lists the files below
  skills/product-layer/product.md            the passport, §0–§10
  skills/product-layer/design-decisions.md   the decisions log
  skills/product-layer/source.json           optional: the repository and commit the pack follows
  skills/product-layer/knowledge/            optional: copies of the product's own long documents
  skills/<another-skill>/SKILL.md            optional: a procedure only this product has
```

**`knowledge/`** holds documents that are too long for the passport and that the product
already keeps: the map of the design files, the full token values, the component list with
props, the flows, the screens. They are copies; the originals stay in the product's repository,
and `source.json` lists each copy. `SKILL.md` names every file in `knowledge/` with one line on
what it is for, and the critic opens only the one a task needs.

**`source.json`** is for a pack that follows a repository (a design system, a handbook):

```json
{
  "repository": "<owner>/<repo>",
  "commit": "<short sha the pack was taken from>",
  "synced": "<YYYY-MM-DD>",
  "watch": ["docs/design-handbook"],
  "log": "docs/design-handbook/decisions.md",
  "copies": { "docs/design-handbook/tokens.md": "knowledge/tokens.md" }
}
```

`watch` lists the paths whose changes `product.md` has to absorb; `log`, when the product keeps
its decisions log in the repository, makes `design-decisions.md` a snapshot of it; `copies` maps
source files to files in the pack. `scripts/sync_pack.py <pack> --source <checkout>` refreshes
the copies, the snapshot, the commit and the version, and lists the watched files that changed;
with `--check` it only reports and exits 1 when the pack is behind. A pack with no source
repository has no `source.json`: its `product.md` is the handbook.

## Creating a layer for a product

The full procedure — the inputs to ask for, the scaffold, filling the passport, learning from
shipped screens and the owner's decision rounds — is `method/product-method.md`;
`/roman-in-your-pocket:new-product` runs it. In short:

1. Scaffold a pack with `scripts/new_pack.py` (or `cp -R products/_template <place>` for a
   product repository's `.roman-in-your-pocket/` or a fork's `products/<slug>/`). The template
   holds `product.md` and an empty `design-decisions.md` (the same file as
   `templates/design-decisions.md`).
2. Fill `product.md` §0–§3 by hand: an existing handbook if there is one, what the product is,
   the design system's sources (library link, token source, component docs), the voice.
3. Run a review in **learn mode** on the product's most recent, most trusted screens
   (`method/review-method.md` §0, §5 "Bootstrapping a new project"). Its decisions delta and
   component inventory become the first rows of `design-decisions.md` and §4–§5 of
   `product.md`; what is decided but not built goes to §10.
4. The owner answers in rounds; each round confirms rows, supersedes old ones, answers open
   questions and bumps the pack version.
5. From then on, reviews grow the log and builds use the components and patterns listed here.

## Packaging a layer as a product pack

The quickest way is `/roman-in-your-pocket:new-product` (the whole procedure, `method/product-method.md`)
or the scaffold alone, `python3 scripts/new_pack.py <pack-repo> --product "<Name>" --names
"<names>"`. The structure it writes:

A pack is a plugin with one skill that holds the layer's files (the optional files: The pack
standard, above). Keep all your packs in one private repository of your own that doubles as a
marketplace, so the team adds one marketplace and installs the products it works on:

```
<your-product-packs>/
  .claude-plugin/marketplace.json            lists the packs
  plugins/roman-in-your-pocket-<slug>/
    .claude-plugin/plugin.json               name: roman-in-your-pocket-<slug>, version
    skills/product-layer/SKILL.md            the product's names; points at the two files
    skills/product-layer/product.md          the layer (from products/_template/)
    skills/product-layer/design-decisions.md the decisions log
```

`skills/product-layer/SKILL.md`:

```markdown
---
name: product-layer
description: Alpha product layer for Roman in your Pocket (design system, patterns, voice, hard rules, decisions log). Names - Alpha, Alpha app, alpha-app. Load only when a Roman in your Pocket request names Alpha.
---

# Alpha — product layer for Roman in your Pocket

Data, not a procedure. Roman in your Pocket reads `product.md` and `design-decisions.md` in this
folder as the Alpha layer (Roman in your Pocket `SKILL.md` · Product layers).
```

`.claude-plugin/marketplace.json` at the repository root:

```json
{
  "name": "<your-product-packs>",
  "owner": { "name": "<your-team>" },
  "plugins": [
    { "name": "roman-in-your-pocket-alpha", "source": "./plugins/roman-in-your-pocket-alpha",
      "description": "Alpha product layer for Roman in your Pocket" }
  ]
}
```

Install next to the core:

```bash
claude plugin marketplace add <your-org>/<your-product-packs>
claude plugin install roman-in-your-pocket-alpha@<your-product-packs>
```

Before a push, `python3 scripts/check_pack.py <pack-repo>` checks every pack against the
standard. Updating a layer is a commit to the pack and a version bump in its `plugin.json`; teammates
run `claude plugin update roman-in-your-pocket-alpha@<your-product-packs>`. To give a whole product
repository's team the pack automatically, list the marketplace and the plugin in that
repository's `.claude/settings.json` (`extraKnownMarketplaces`, `enabledPlugins`), as in the
main README.
