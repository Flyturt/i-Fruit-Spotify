# Spotify Picker for iFruit

Pick a track from the Spotify playlist you’re playing, straight from the in-game iFruit phone.

![Version](https://img.shields.io/badge/version-4.0.0-blue) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

## Features

- Shows the playlist currently playing in Spotify (up to 200 entries)
- Four tracks on screen, with scroll up and down one track at a time
- Long titles scroll sideways so you can read them
- Refreshes about every 8 seconds, so playlist changes show up on their own
- Signs in with OAuth PKCE through Spotify’s official Web API (no Client Secret)
- Standard library only, nothing to `pip install`

## Requirements

- **Required:** [ScymicX/iFruit-Store](https://github.com/ScymicX/iFruit-Store) — the native iFruit phone apps, local Store and SDK for Grand Theft Auto VI on Windows.
- Tested on VODKA.
- Python 3.10 or newer, available to the iFruit host
- Spotify Premium
- A free app in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)

## Recommended

- [c4k3ss/GTA-VI-Spotify-Radio](https://github.com/c4k3ss/GTA-VI-Spotify-Radio) — use Spotify as a real GTA VI radio station through the game's audio wheel and plays from car speakers (larp mod).

## Quick start

1. Create a Spotify app with the redirect URI `http://127.0.0.1:8765/callback`.
2. Put this repository’s files in `%LOCALAPPDATA%\[YOUR_COMPATABILITY_LAYER]\mods\ifruit\apps\spotify_panel\`.
3. Run `python setup_config.py` in that folder and paste your Client ID.
4. Play a playlist in Spotify, then open **Spotify Picker** from the iFruit Store.

Full instructions are in the [setup guide](docs/SETUP.md). If something goes wrong, see [troubleshooting](docs/TROUBLESHOOTING.md).

## How it works

```mermaid
flowchart LR
    Phone[iFruit phone] <-->|local socket :9121| App[main.py]
    App <-->|HTTPS| Spotify[Spotify Web API]
    Browser -->|login callback :8765| App
    Spotify -->|controls playback| Player[Your Spotify device]
```

## Privacy

Tokens are saved on your PC in `%LOCALAPPDATA%\iFruitSpotifyPicker\tokens.json` as plain text. Never share or commit that file. To sign out, close the app and delete it. You can also remove the app’s access from your Spotify account page.

## Project layout

| File | Purpose |
|---|---|
| `main.py` | Spotify login, API calls and phone interface |
| `manifest.json` | App details read by the iFruit Store |
| `layout.json` | Phone screen layout |
| `config.example.json` | Template for your Client ID |
| `setup_config.py` | Helper that creates `config.json` |

## Limitations

No pause, skip, volume, shuffle or queue controls. Only playlists are supported, not albums, Liked Songs or podcasts.

## Contributing

Run `python main.py --self-test` before opening a pull request.

## Disclaimer

Unofficial community project. Not affiliated with or endorsed by Spotify, Apple, Rockstar Games or Take-Two.

## License

This project is licensed under the [MIT License](LICENSE).
