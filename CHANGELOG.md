# Changelog

## [1.3.0] — 2026-06-14

### Added
- Persistent model mapping cache (`model-map.json`) — detection runs once, reuses on subsequent sessions
- Auto-confirm for known providers (DeepSeek, Anthropic, OpenAI, Google) — zero questions
- Confirmation prompt only for unknown/custom providers
- `/model-redetect` command to clear cache and re-run detection
- User can respond "idk"/"whatever" to accept auto-detected mapping

## [1.1.0] — 2026-06-14

### Added
- `auto-model-router` — intelligent model routing (flash ↔ pro) with ~30% cost savings
- Multi-agent compatibility across all skills (Hermes, Claude Code, OpenCode, Codex)
- Platform-agnostic architecture: skills document concepts, not platform-specific commands
- Comprehensive documentation in `docs/` for both skills
- CI validation for skill frontmatter (`author`, `version`, `agents`)

### Changed
- `zero-day-deck` — updated to v1.1.0 with multi-agent support, platform-agnostic paths
- Frontmatter now requires `agents: [...]` field for all skills
- Author unified to `phenricks` across all files
- Contributing guide updated for multi-agent conventions

## [1.0.0] — Initial

### Added
- `zero-day-deck` — professional PowerPoint generation with Zero-Day brand identity
- Repository scaffolding (README, LICENSE, CI, contributing guide)

[1.1.0]: https://github.com/phenricks/skillforge/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/phenricks/skillforge/releases/tag/v1.0.0
