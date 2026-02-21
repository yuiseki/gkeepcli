# ADR 002: CLI Command Structure for gkeepcli

## Status
Accepted

## Context
`gkeepcli` provides a command-line interface for Google Keep personal accounts via `gkeepapi`.
The command structure must reflect the current implementation in `src/gkeepcli/main.py`.

## Decision
`gkeepcli` uses Python `click` with the top-level command `gkeep` and two command groups: `config` and `notes`.

### 1. Top-Level Commands
- `gkeep config`
- `gkeep notes`

There are no global flags at the top level in the current implementation.

### 2. Configuration Commands (`config`)
- `gkeep config set KEY VALUE`

Supported keys:
- `email`
- `master_key`

Behavior:
- Unknown keys print an error message and do not modify stored credentials.
- Credentials are written to `~/.config/gkeepcli/credentials.json`.

### 3. Note Commands (`notes`)
- `gkeep notes ls [--json] [--all]`
- `gkeep notes get IDENTIFIER [--json]`
- `gkeep notes create --text TEXT [--title TEXT] [--label TEXT ...] [--pinned]`

Behavior:
- `notes ls` returns pinned notes by default. `--all` includes non-pinned notes.
- `notes get` first resolves `IDENTIFIER` as note ID, then falls back to exact title match.
- `notes create` can create missing labels and applies `--pinned` when specified.
- `notes create` calls `keep.sync()` after note creation.

### 4. Authentication and Credential Resolution
For note commands:
- Stored credentials are loaded from:
1. `./gkeepapi_credential.json` (current directory)
2. `~/.config/gkeepcli/credentials.json`
- Environment variables override stored values:
  - `GKEEP_EMAIL`
  - `GKEEP_MASTER_KEY`

### 5. Output Contract
- `--json` outputs machine-readable JSON.
- Without `--json`, the CLI prints human-readable text.
- `notes ls` prints a hint to use `--all` when running in default mode.

## Consequences
- The documented command surface is now aligned with the implementation.
- Users can rely on stable behavior for `config set`, `notes ls`, `notes get`, and `notes create`.
- Commands not implemented in code are intentionally excluded from this ADR.
