"""Small optional config helper; standard library only."""
import json
from pathlib import Path
p = Path(__file__).with_name("config.json")
client_id = input("Paste Spotify Developer App Client ID (not a secret): ").strip()
if not client_id or len(client_id) > 128:
    raise SystemExit("No valid Client ID supplied.")
p.write_text(json.dumps({"client_id": client_id}, indent=2) + "\n", encoding="utf-8")
print("Saved config.json. Launch Spotify Picker from iFruit Store to sign in.")
