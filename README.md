# gkeepcli

Google Keep personal account CLI built on `gkeepapi`.

## Requirements
- Python 3.13+
- Valid Google Keep credentials:
  - `email`
  - `master_key`

## Install
```bash
uv sync
```

Run CLI:
```bash
uv run gkeep --help
```

## Credential Setup

`gkeepcli` reads stored credentials in this order:
1. `./gkeepapi_credential.json`
2. `~/.config/gkeepcli/credentials.json`

Environment variables override stored values:
- `GKEEP_EMAIL`
- `GKEEP_MASTER_KEY`

Set global credentials:
```bash
uv run gkeep config set email "your-email@gmail.com"
uv run gkeep config set master_key "aas_..."
```

## Commands

### List notes
Pinned notes only (default):
```bash
uv run gkeep notes ls
```

All notes:
```bash
uv run gkeep notes ls --all
```

JSON output:
```bash
uv run gkeep notes ls --json
```

### Get a note
By note ID or exact title:
```bash
uv run gkeep notes get NOTE_ID_OR_TITLE
uv run gkeep notes get NOTE_ID_OR_TITLE --json
```

### Create a note
```bash
uv run gkeep notes create --text "body text"
uv run gkeep notes create --title "todo" --text "buy milk" --label errands --label home --pinned
```

## Current Scope
- Implemented:
  - `config set`
  - `notes ls`
  - `notes get`
  - `notes create`
- Not implemented:
  - note deletion/trash commands
  - label-only command group
  - global CLI flags
