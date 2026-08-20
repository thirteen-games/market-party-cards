# market-party-cards

A [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills) that gives Claude full knowledge of the Market Party / Nova Island card game — every card's current stats and abilities, every historical version and balance change, pack info, tags, flavor text, and cross-card filtering.

Once installed, ask Claude things like:

- "What does Bloom Cat do?"
- "When was Cannon added to the game?"
- "List all cost-2 Moxie friends"
- "Which Boom Superpowers have the Damage tag?"
- "How has Rerun changed over time?"
- "Cards in the Greenhouse pack that involve Bloom"

## Install

1. Clone or download this repo.
2. Copy the whole folder into your Claude skills directory:

   ```sh
   cp -r market-party-cards ~/.claude/skills/
   ```

3. Restart Claude Code (or open a new session). The skill loads automatically.

That's it. No configuration — the three data snapshots are bundled inside `data/`.

## What's included

```
market-party-cards/
├── SKILL.md                            # Skill instructions (what Claude reads)
├── README.md                           # This file
├── data/
│   ├── cardData.json                   # Novadex snapshot: 1605 rows, 200 cards, full history
│   ├── cards.json                      # Balance Change Tool tidy list: 200 cards
│   └── card-data-reference.json        # Daily Challenge Tool rich data: 153 cards + IDs
└── scripts/
    └── refresh_data.py                 # Update cardData.json and cards.json from the web
```

## Refreshing the data

The bundled data files are **snapshots**. When the game ships a new balance patch or adds cards, run:

```sh
python3 ~/.claude/skills/market-party-cards/scripts/refresh_data.py
```

That refreshes:
- `cardData.json` from `https://novadex.azurewebsites.net/data/cardData.json`
- `cards.json` from `https://raw.githubusercontent.com/thirteen-games/Balance-Change-Tool/main/cards.json`

It prints a short diff showing which cards were added / removed / had version changes.

`card-data-reference.json` isn't published on the public web and is refreshed manually when needed — copy the latest from the Daily-Challenge-Tool repo into `data/`.

## Contributing / updating for teammates

If you notice the skill needs updating (new card mechanic, new pack, mistake in the SKILL.md instructions), open a PR against this repo. Once merged, teammates pull the update:

```sh
cd /path/to/market-party-cards && git pull
```

then restart Claude to pick up the new SKILL.md.
