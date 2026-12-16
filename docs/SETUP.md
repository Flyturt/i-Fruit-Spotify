# Setup guide

## 1. Check Python

Open Command Prompt and run `python --version`. You need 3.10 or newer.

## 2. Create your Spotify app

1. Sign in at <https://developer.spotify.com/dashboard>.
2. Create an app with any name. If asked which API you need, choose **Web API**.
3. Add this Redirect URI exactly: `http://127.0.0.1:8765/callback`
4. Save, then copy the **Client ID**. You do not need the Client Secret.

The app owner needs Spotify Premium, and so does the account controlling playback. To let someone else use your app, add them under its user management settings (up to five users).

## 3. Install the mod

Download this repository (**Code → Download ZIP**) and copy its files into:

```
%LOCALAPPDATA%\VODKA\mods\ifruit\apps\spotify_panel\
```

Tested on VODKA.
Use your own VODKA apps folder if it differs. `manifest.json` must sit directly inside `spotify_panel`, not in a nested folder.

## 4. Add your Client ID

In the `spotify_panel` folder, run:

```
python setup_config.py
```

Or copy `config.example.json` to `config.json` and replace the placeholder, keeping the quotes.

## 5. Connect

1. Start playing a playlist in the Spotify app.
2. Open the iFruit Store, then install and launch **Spotify Picker**.
3. Approve access in the browser window that opens.
4. Return to the game. Reopen the app if the login message is still showing.

## Controls

| Button | Action |
|---|---|
| Track 1–4 | Play that track within the current playlist |
| ↑ Scroll up | Move the list up one track |
| ↓ Scroll down | Move the list down one track |

## Updating

Replace the files in `spotify_panel` with the new ones. Keep your `config.json`.

## Uninstalling

Delete the `spotify_panel` folder and `%LOCALAPPDATA%\iFruitSpotifyPicker`.
