# NEXA MUSIC 0.1.0 (Android)

Native Android MVP for local audio playback.

- Application ID: `com.nexa.music`
- Version: `0.1.0` (versionCode 1)
- Minimum Android: 6.0 (API 23)
- Target SDK: 35
- Playback: AndroidX Media3 / ExoPlayer + MediaSessionService
- Local files: Android system document picker; user-selected read access only.
- Original audio files are not moved, renamed, edited, or deleted.

First build scope: select multiple local audio files, enqueue, play/pause, previous/next, and background media session. Authorized downloads, playlists, artwork, and persistent library are intentionally deferred until this base build is validated.

This project is separate from the existing HTML beta; the HTML prototype remains unchanged.
