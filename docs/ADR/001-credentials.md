# ADR 001: Credential Management for gkeepcli

## Status
Accepted

## Context
`gkeepcli` authenticates to Google Keep through `gkeepapi`.
Authentication requires:
- Google account email
- Google master token (`master_key`)

The credential lookup and storage behavior must match `src/gkeepcli/main.py`.

## Decision

### 1. Stored Credential File Format
Credential JSON format:
```json
{
  "email": "user@gmail.com",
  "master_key": "aas_..."
}
```

### 2. Stored Credential Lookup Order
`load_stored_credentials()` resolves files in this order:
1. `./gkeepapi_credential.json` (current directory)
2. `~/.config/gkeepcli/credentials.json`

If neither file exists, an empty object is returned.

### 3. Runtime Precedence
In note commands, runtime values are resolved as:
- `email`: `GKEEP_EMAIL` env var, then stored `email`
- `master_key`: `GKEEP_MASTER_KEY` env var, then stored `master_key`

If either value is missing, commands print `Error: Credentials not found.` and exit early.

### 4. Write Path
`gkeep config set KEY VALUE` writes credentials to:
- `~/.config/gkeepcli/credentials.json`

Supported keys:
- `email`
- `master_key`

## Consequences
- Credentials can be managed globally or locally per working directory.
- Environment variables allow per-command override without rewriting credential files.
- Sensitive tokens are stored as plain JSON and must be protected at the filesystem level.
