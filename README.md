
# Skillforge

> Where intelligence meets craft. A curated collection of skills for
> [Hermes Agent](https://github.com/NousResearch/hermes-agent).

Skillforge is a monorepo of high-quality, battle-tested skills that extend
your Hermes agent with domain-specific capabilities — from generating
professional slide decks to automating complex workflows.

## Why Skillforge?

Skills are what make Hermes different. They're reusable procedures that
accumulate over time, making the agent better at your specific tasks.
Skillforge gives you a head start with production-ready skills that are
documented, tested, and maintained.

## Skills

| Skill | Description | Hermes |
|-------|-------------|--------|
| [`zero-day-deck`](skills/zero-day-deck/) | Professional PowerPoint generation with brand identity — dark corporate tech aesthetic, 12+ slide layouts, 16:9 widescreen | ≥ 2.0 |

## Quick Install

```bash
# Add Skillforge as a skill source
hermes skills tap add https://github.com/USERNAME/skillforge

# Install a specific skill
hermes skills install zero-day-deck

# Or install all at once
hermes skills install zero-day-deck
```

**Manual install:**

```bash
git clone https://github.com/USERNAME/skillforge
cp -r skillforge/skills/* ~/.hermes/skills/
```

## Usage

```python
# zero-day-deck
import sys
sys.path.insert(0, "~/.hermes/skills/zero-day-deck/scripts")
from slides import ZeroDayDeck

deck = ZeroDayDeck("~/.hermes/skills/zero-day-deck/brand.json")
deck.title_slide("My Presentation", subtitle="Built with Skillforge")
deck.closing_slide(message="Thank You")
deck.save("output.pptx")
```

## Structure

```
skillforge/
├── skills/               # One directory per skill
│   └── zero-day-deck/
│       ├── SKILL.md      # Skill definition (YAML frontmatter + body)
│       ├── brand.json    # Customizable brand configuration
│       ├── scripts/      # Executable scripts and libraries
│       └── assets/       # Images, fonts, templates
├── docs/                 # Contributing guide, examples
└── .github/workflows/    # CI validation
```

## Contributing

See [CONTRIBUTING.md](docs/CONTRIBUTING.md).

Skills are self-contained directories with a `SKILL.md` at their root.
To propose a new skill, open a PR with your skill directory under `skills/`.

## License

MIT — see [LICENSE](LICENSE).
