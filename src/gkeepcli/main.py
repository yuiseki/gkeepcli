import click
import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import gkeepapi

load_dotenv()

CONFIG_DIR = Path.home() / ".config" / "gkeepcli"
CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"

def load_stored_credentials():
    # 1. Local gkeepapi_credential.json
    local_cred = Path("gkeepapi_credential.json")
    if local_cred.exists():
        return json.loads(local_cred.read_text(encoding="utf-8"))
    
    # 2. Global ~/.config/gkeepcli/credentials.json
    if CREDENTIALS_FILE.exists():
        return json.loads(CREDENTIALS_FILE.read_text(encoding="utf-8"))
    
    return {}

@click.group()
def cli():
    """Google Keep CLI for Personal Accounts"""
    pass

@cli.group()
def config():
    """Manage configuration"""
    pass

@config.command("set")
@click.argument("key")
@click.argument("value")
def config_set(key, value):
    """Set a configuration value (email, master_key)"""
    creds = load_stored_credentials()
    if key == "email":
        creds["email"] = value
    elif key == "master_key":
        creds["master_key"] = value
    else:
        click.echo(f"Unknown key: {key}", err=True)
        return

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CREDENTIALS_FILE.write_text(json.dumps(creds, indent=2), encoding="utf-8")
    click.echo(f"Config set: {key}")

@cli.group()
def notes():
    """Note operations"""
    pass

@notes.command("ls")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON")
@click.option("--all", "show_all", is_flag=True, help="Show all notes (not just pinned)")
def notes_ls(as_json, show_all):
    """List notes (pinned only by default)"""
    creds = load_stored_credentials()
    email = os.getenv("GKEEP_EMAIL") or creds.get("email")
    master_key = os.getenv("GKEEP_MASTER_KEY") or creds.get("master_key")

    if not email or not master_key:
        click.echo("Error: Credentials not found.", err=True)
        return

    keep = gkeepapi.Keep()
    try:
        keep.authenticate(email, master_key)
    except Exception as e:
        click.echo(f"Authentication failed: {e}", err=True)
        return

    if show_all:
        all_notes = keep.all()
    else:
        all_notes = keep.find(pinned=True)
    
    if as_json:
        results = []
        for n in all_notes:
            results.append({
                "id": n.id,
                "title": n.title,
                "text": n.text,
                "pinned": n.pinned,
                "labels": [l.name for l in n.labels.all()],
                "timestamps": {
                    "created": n.timestamps.created.isoformat() if n.timestamps.created else None,
                    "updated": n.timestamps.updated.isoformat() if n.timestamps.updated else None,
                }
            })
        click.echo(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for n in all_notes:
            prefix = "📌 " if n.pinned else "- "
            click.echo(f"{prefix}[{n.id}] {n.title or '(No title)'}")
        
        if not show_all and not as_json:
            click.echo("\nHint: use --all to see not pinned notes", err=True)

@notes.command("get")
@click.argument("identifier")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON")
def notes_get(identifier, as_json):
    """Get note by ID or Title"""
    creds = load_stored_credentials()
    email = os.getenv("GKEEP_EMAIL") or creds.get("email")
    master_key = os.getenv("GKEEP_MASTER_KEY") or creds.get("master_key")

    if not email or not master_key:
        click.echo("Error: Credentials not found.", err=True)
        return

    keep = gkeepapi.Keep()
    try:
        keep.authenticate(email, master_key)
    except Exception as e:
        click.echo(f"Authentication failed: {e}", err=True)
        return

    # Try by ID first, then by Title
    note = keep.get(identifier)
    if not note:
        # Search by title (exact match)
        candidates = keep.find(query=identifier)
        exact = [n for n in candidates if n.title == identifier]
        if exact:
            note = exact[0]

    if not note:
        click.echo(f"Error: Note not found with ID or Title: {identifier}", err=True)
        sys.exit(1)

    if as_json:
        result = {
            "id": note.id,
            "title": note.title,
            "text": note.text,
            "pinned": note.pinned,
            "labels": [l.name for l in note.labels.all()],
            "timestamps": {
                "created": note.timestamps.created.isoformat() if note.timestamps.created else None,
                "updated": note.timestamps.updated.isoformat() if note.timestamps.updated else None,
            }
        }
        click.echo(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        click.echo(f"Title: {note.title or '(No title)'}")
        click.echo(f"ID: {note.id}")
        click.echo(f"Pinned: {'Yes' if note.pinned else 'No'}")
        click.echo(f"Labels: {', '.join([l.name for l in note.labels.all()])}")
        click.echo("-" * 20)
        click.echo(note.text)

@notes.command("create")
@click.option("--title", help="Note title")
@click.option("--text", required=True, help="Note text")
@click.option("--label", multiple=True, help="Labels to add")
@click.option("--pinned", is_flag=True, help="Pin the note")
def notes_create(title, text, label, pinned):
    """Create a new note"""
    creds = load_stored_credentials()
    email = os.getenv("GKEEP_EMAIL") or creds.get("email")
    master_key = os.getenv("GKEEP_MASTER_KEY") or creds.get("master_key")

    if not email or not master_key:
        click.echo("Error: Credentials not found.", err=True)
        return

    keep = gkeepapi.Keep()
    try:
        keep.authenticate(email, master_key)
    except Exception as e:
        click.echo(f"Authentication failed: {e}", err=True)
        return

    note = keep.createNote(title or "", text)
    if pinned:
        note.pinned = True
    
    for l_name in label:
        l_obj = keep.findLabel(l_name) or keep.createLabel(l_name)
        note.labels.add(l_obj)

    keep.sync()
    click.echo(f"Created note: {note.id}")

if __name__ == "__main__":
    cli()
