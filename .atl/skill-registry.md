# Skill Registry

Project: `gestion-clubes`
Stack: Python 3.12, Django 5, pytest, SQLite in dev, modular Django apps

## User Skills

| Trigger / Context | Skill | Notes |
| --- | --- | --- |
| Go tests, Bubble Tea TUI testing | `go-testing` | Global skill; usually not relevant in this repo unless external Go tooling appears |
| Creating new AI skills | `skill-creator` | Use before creating or refactoring any skill assets |
| Creating a pull request | `branch-pr` | Use for PR readiness, issue linkage, and reviewability |
| Creating a GitHub issue | `issue-creation` | Use for issue templates, triage, and approval flow |
| Judgment day / dual review / adversarial review | `judgment-day` | Use for blind parallel review orchestration |
| SDD exploration | `sdd-explore` | Use when clarifying a feature or change before proposing |
| SDD proposal | `sdd-propose` | Use after exploration to define scope and intent |
| SDD spec writing | `sdd-spec` | Use to define behavioral requirements and scenarios |
| SDD design writing | `sdd-design` | Use for architecture and technical design decisions |
| SDD tasks breakdown | `sdd-tasks` | Use to break spec + design into dependency-ordered tasks |
| SDD implementation | `sdd-apply` | Use to implement approved change tasks |
| SDD verification | `sdd-verify` | Use to validate delivered work against artifacts |
| SDD archive | `sdd-archive` | Use to close and persist a completed change |

## Compact Rules

### Python / Django
- Prefer Django conventions over custom framework abstractions.
- Keep domain/business rules in services or domain apps, not inline in admin or view code.
- Preserve current app boundaries: `accounts`, `admin_panel`, `payments`, `communications`, `activities`, `teachers`, `public_site`.
- Treat `payments` and `communications` as domain/service-oriented apps; avoid reintroducing heavy template-driven flows there without justification.
- Respect split settings structure: `config.settings.base`, `config.settings.dev`, `config.settings.prod`.
- Default local/dev assumptions should remain compatible with `config.settings.dev` and SQLite unless a change explicitly targets production infra.

### Views, forms, and HTTP behavior
- Sensitive mutating actions should use POST, not GET.
- Reuse services from `admin_panel` and other apps instead of duplicating business rules inline.
- Protect authenticated users without a `Socio` profile from broken flows.
- Favor small, explicit Django views/forms over clever indirection.

### Testing
- Use pytest with `DJANGO_SETTINGS_MODULE=config.settings.dev`.
- Follow the existing test discovery patterns from `pytest.ini`: `tests.py`, `test_*.py`, `*_tests.py`.
- Prefer targeted regression coverage for permissions, edge cases, and business rules.
- Do not introduce test strategy that assumes build steps; this project is Python/Django-first.

### Project structure and docs
- Keep architecture changes aligned with the README's current module responsibilities.
- When documenting agent workflows or AI conventions, prefer local references over external URLs.
- Skills must follow the canonical template and be registered in the global `AGENTS.md` catalog.

### Contribution hygiene
- Verify technical claims against code/docs before asserting them.
- Propose alternatives with tradeoffs when a structural decision matters.
- Do not build after changes unless the user explicitly asks for something that truly requires it.

## Local References

- `README.md`
- `pytest.ini`
- `requirements.txt`
