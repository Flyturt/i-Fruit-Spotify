# Troubleshooting

| Problem | Fix |
|---|---|
| “Add your Spotify Client ID to config.json” | Create `config.json` (setup step 4). Check it isn’t saved as `config.json.txt`. |
| Browser shows a redirect URI error | The dashboard URI must be exactly `http://127.0.0.1:8765/callback`. |
| Login was cancelled or failed and won’t reopen | Fully close and restart the app. |
| Port 8765 error | Close the program using that port, then restart the app. |
| “Spotify is not playing a playlist” | Play a playlist, not an album, Liked Songs or a single track. |
| 403 error | Check Premium, that your account is allowed on the Spotify app, and that you have access to the playlist. |
| 404 or no active device | Start playback in Spotify, then try again. |
| Rate limit message | Close the app, wait for the time shown, then reopen. |
| “Layout unavailable” | Update the iFruit host. |
| Sign in again from scratch | Close the app, delete `%LOCALAPPDATA%\iFruitSpotifyPicker\tokens.json`, reopen. |

Long playlists need several requests per refresh, so button presses may respond a little slowly.
