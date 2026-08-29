---
name: nova-island-cards
description: The ONLY source of truth for Nova Island / Daily Challenge Tool card data — names, numeric IDs, class, type, cost, health, descriptions, abilities and keywords, per-card balance history, pack/expansion info, flavor text, and cross-card filtering (list all cost-2 Moxie friends, show every Boom Superpower, etc.). Use this whenever the user mentions a card by name (e.g. "Bloom Cat", "Cannon", "Time Gate") OR pastes bare numeric card IDs or deck ID arrays (e.g. "[145, 2, 5, 130]", "what are the cards in this list") — only this skill's card-data-reference.json can resolve IDs to names. Also use it when the task is to BUILD, randomize, import, or emit SQL for decks, scenarios, or challenges, not just to answer questions about them: any task that will print or reason about a card name, cost, or class needs this skill first. Triggers on card costs, classes (Boom, Cosmic, Cyber, Distortion, Energy, Floral, Magic, Moxie), types (Friend, Power, Superpower), "which cards..." / "what does X do" / "when did X change" / "when was X added", decks, packs (Greenhouse, etc.), balance / meta / buff / nerf questions, and anything about the Daily Challenge Tool. Trigger even when the user doesn't say "Nova Island" — card names, class names, or numeric IDs alone are enough context. NEVER answer from memory or by grepping card arrays out of index.html; those go stale between patches.
---

# Nova Island card knowledge

This skill answers questions about the Nova Island card game by reading local JSON files. Three data sources are available; use the one best suited to the question.

## Data sources

### 1. Novadex snapshot (rich, with history) — primary source

Path: `~/.claude/skills/nova-island-cards/data/cardData.json`

A local cache of `https://novadex.azurewebsites.net/data/cardData.json`. **1605 entries covering 200 unique cards**, one entry per historical version of each card. Each entry has:

- `name`, `class` (int 1–8), `type` (int 1–4), `cost`, `health`
- `description` — plain text, no HTML tags
- `pack` — expansion pack ("Greenhouse", etc.); empty string for base-set cards
- `tags` — comma-separated ability keywords ("When Played, Spawn, Bloom")
- `related` — related cards ("Name=Bloom Kitten")
- `level` — Research Road unlock level (-1 = not on Research Road)
- `juice` — token/currency cost to unlock (varies)
- `rows` — 4-element array `[Penthouse, Mezz, Lobby, Basement]` where 1 = playable in that boundary
- `start` — date this version took effect (YYYY-MM-DD, missing for the oldest tracked version of some cards)
- `end` — date this version was replaced (missing for the current live version)
- `flavor`, `note1`, `note2` — flavor text and lore (only on the CURRENT version — 200 entries)
- `nickname` — sometimes empty

**When to prefer this file**: card history / release dates / balance change tracking, pack info, tags, flavor text, current descriptions.

**Refreshing**: this cache is static. To pull the latest data (after a balance patch, for example):
```bash
python3 ~/.claude/skills/nova-island-cards/scripts/refresh_data.py
```
The script refreshes ALL three bundled data files (novadex + tidy list + rich reference) and reports what changed.

### 2. Balance Change Tool tidy list (bundled)

Path: `~/.claude/skills/nova-island-cards/data/cards.json`

Structure: `[{name, class, type, cost}]` with class/type as human-readable strings (Boom / Cosmic / Cyber / Distortion / Energy / Floral / Magic / Moxie, and Friend / Power / Superpower). **200 cards** — the canonical existence list, hand-maintained.

**When to prefer this file**: quick lookups where you want string class/type without joining. If it disagrees with the Novadex snapshot on a card's existence, this file is authoritative for "does the card exist" — newly-added cards land here first.

**Upstream**: <https://github.com/thirteen-games/Balance-Change-Tool/blob/main/cards.json>. This snapshot updates when the skill is refreshed (see refresh section below).

### 3. Daily Challenge Tool rich data (bundled)

Path: `~/.claude/skills/nova-island-cards/data/card-data-reference.json`

Rich card data used by the Daily Challenge Tool: `{id, name, canonicalName, description (HTML-ish with <b> tags), cardTypeId, cardClassId, cost, startingHealth, abilities [array of structured ability objects], playableSlotFiltersInclusive/Exclusive}`. **153 cards — missing all Superpowers.**

**When to prefer this file**: when the user needs the numeric card ID (used by decks and other tools), OR when structured ability data is needed (triggers, filters, spawn targets as raw objects). For everything else prefer Novadex or the tidy list.

## Numeric ID mappings

Both Novadex and Daily-Challenge-Tool use the **same** numeric class IDs:

- `class` / `cardClassId`: 1=Boom, 2=Energy, 3=Moxie, 4=Floral, 5=Cyber, 6=Distortion, 7=Cosmic, 8=Magic

For type/`cardTypeId`, the two files diverge:

- **Daily-Challenge-Tool** (`cardTypeId`): 1=Friend, 2=Power. No Superpowers.
- **Novadex** (`type`): 1=Friend, 2=Power, 3=Superpower, 4=Superpower. Novadex splits Superpowers into two sub-types (24 cards each). The tidy Balance-Change-Tool list collapses both into "Superpower". If asked, mention the sub-type distinction exists but the human-friendly answer is just "Superpower".

Always translate numeric IDs to their human names in responses — nobody wants to hear "cardClassId 4".

## Answering strategies

### Single-card lookup ("what does Bloom Cat do?", "how much does X cost?")

Load the Novadex snapshot and find the CURRENT version (the one without `end`):

```python
import json
nx = json.load(open('/Users/danperper/.claude/skills/nova-island-cards/data/cardData.json'))
current = [c for c in nx if c['name'].lower() == 'bloom cat' and 'end' not in c][0]
# current has description, cost, health, pack, tags, flavor, note1, note2, etc.
```

Names are stored with proper case in the file; match case-insensitively when the user types casually.

### Filter lists ("list all cost-2 Moxie friends")

The tidy list is fastest for pure class/type/cost filters. For richer output (with descriptions or tags), filter on Novadex CURRENT entries:

```python
current = [c for c in nx if 'end' not in c]  # 200 current versions
matches = [c for c in current if c['class'] == 3 and c['type'] == 1 and c['cost'] == 2]
# 3 = Moxie, 1 = Friend
```

When listing 15+ cards, use a markdown table. Sort by class then cost then name unless the question suggests otherwise.

### "Which cards trigger on X" (ability search)

Two approaches, use whichever is easier:

1. **Tag match** — the Novadex `tags` field is a comma-separated list of keywords. For "which cards trigger on ally death":
   ```python
   matches = [c for c in current if 'When Destroyed' in c['tags']]
   ```
2. **Description text search** — for phrasing not covered by tags:
   ```python
   matches = [c for c in current if 'destroyed' in c['description'].lower()]
   ```

Common tag values seen in Novadex: `When Played`, `Start of Round`, `Start of Energizing`, `When Energized`, `When Damaged`, `When Destroyed`, `When Other Card Played`, `Damage`, `Spawn`, `Bloom`, `Add Card`, `Draw`, `Delete`, `Destroy`, `Move`, `Suspend`, `Fracture`, `Transform`, `Zap`, `Increase Health`, `Override`, `Glitch`, `Hack`, `Get Coin`, `Eject`. Multiple tags are separated by `, `.

### History and release-date questions ("when was X added?", "how has Y changed?")

Group all Novadex entries by name and sort by dates:

```python
from collections import defaultdict
by_name = defaultdict(list)
for c in nx: by_name[c['name']].append(c)

def timeline(name):
    versions = by_name.get(name, [])
    versions.sort(key=lambda v: (v.get('start') or '0000', v.get('end') or '9999'))
    return versions

for v in timeline('Bloom Cat'):
    start = v.get('start', 'pre-tracking')
    end   = v.get('end', 'current')
    print(f"{start} -> {end}: cost={v['cost']} health={v['health']} — {v['description']}")
```

**Release date**: use the earliest known date for the card — either the oldest `start` or, if the oldest version has no `start`, note that "the card existed before Novadex tracking began" and give the earliest `end` date instead. Some very old cards (73 version rows) have no `start` on their first tracked version; the actual game release date isn't recorded in the JSON for those and can only be described qualitatively as "before Novadex started tracking".

Cards recently added to Balance-Change-Tool's `cards.json` but not yet in Novadex (e.g., **Time Gate** added 2026 — search returns nothing) should be flagged as "no Novadex history yet". Report their class/type/cost from the tidy list.

### Pack / expansion questions

Novadex's `pack` field names the expansion (e.g., "Greenhouse"). Base-set cards have `pack: ""`. Group by pack when the user asks about expansions:

```python
from collections import Counter
pack_counts = Counter(c['pack'] for c in current)
```

### Deck analysis (numeric IDs)

If the user pastes numeric card IDs, only `card-data-reference.json` has the id→name mapping. Load both files:

```python
import os
here = os.path.expanduser('~/.claude/skills/nova-island-cards/data')
rich = json.load(open(f'{here}/card-data-reference.json'))
id_to_name = {c['id']: c['name'] for c in rich}
# Then look up class/type/cost from Novadex or the tidy list.
```

Superpower cards will not have IDs (they're absent from `card-data-reference.json`).

## Output style

- Match the phrasing of the question. A one-card lookup gets a short prose answer; a multi-card filter gets a markdown table with columns like `Card | Class | Type | Cost | Description` (add or drop columns based on the ask).
- Card names as they appear in the data — "Bloom Cat", not "bloomcat" or "Bloom_Cat".
- For history questions, prefer a compact timeline table (`Date range | Cost | Health | Description`) rather than dumping every field.
- When quoting flavor text, put it in italics or a blockquote to distinguish from mechanical description.

## Class colors (UI reference)

- Boom = orange
- Cosmic = purple
- Cyber = cyan
- Distortion = pink
- Energy = yellow
- Floral = green
- Magic = blue
- Moxie = pink/salmon

## Related tools

- **Balance Change Tool** (https://thirteen-games.github.io/Balance-Change-Tool/) — analyzes win/loss data using `cards.json`.
- **Novadex** (https://novadex.azurewebsites.net) — public card browser. Source of `cardData.json`.
- **Daily Challenge Tool** — internal, uses `card-data-reference.json`.
