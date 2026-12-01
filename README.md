# ethanmixter.github.io

Static GitHub Pages landing page for Ethan Mixter.

## FPS Chess

Run `python3 -m http.server 8000` from this directory, then open
http://localhost:8000/fps-chess/ in a desktop browser.

You play White against the computer. Click a piece and a highlighted square to
move. Captures start a duel: click to enter, use WASD to move, aim with the mouse,
and left-click to shoot. Escape pauses combat.

This prototype uses simplified chess rules (no check, castling, en passant,
promotion, or match-ending king capture). Reload to start over. Internet access
is required for the Three.js, Tailwind CSS, and Font Awesome CDN assets.

The game is a static page at `fps-chess/index.html`, ready for GitHub Pages.

## Kepler Drift

A space colony tycoon at `kepler-drift/index.html`. It opens with an animated story
(Earth falls to pirates and Brian Wilson escapes in his homemade ship), then you mine,
build stations, balance power and fight pirate raids from a 3D turret. Serve it over
HTTP (GitHub Pages or `python3 -m http.server`); opening the file directly won't load
the 3D models. Internet access is required for the Three.js CDN and Google Fonts.
The models and art were made in Blender; `models/`, `tex/` and `sprites/` hold the exports.

### Kepler Drift online saves (optional)

Progress always saves in the browser. With Firebase switched on, players also get
**short save codes** (10 characters, like `7KQ2M-XRH4P`) and **Sign in with Google**.
Without it, the game falls back to long save codes that hold the whole save.

1. At https://console.firebase.google.com create a project (Analytics can be off).
2. Project settings → Your apps → add a **Web** app. Copy `apiKey`, `authDomain`,
   `projectId` and `appId` into `kepler-drift/firebase-config.js`.
3. Build → Authentication → Get started → Sign-in method → enable **Google**.
4. Authentication → Settings → Authorized domains → add `ethanmixter.com`
   (and `ethanmixter.github.io`).
5. Build → Firestore Database → Create database (production mode), then set Rules to:

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /saves/{uid} {
      allow read, write: if request.auth != null && request.auth.uid == uid;
    }
    match /codes/{code} {
      allow get: if true;
      allow create: if code.size() == 10
        && request.resource.data.keys().hasOnly(['s', 't'])
        && request.resource.data.s is string
        && request.resource.data.s.size() < 60000;
    }
  }
}
```

Each Google player's save is stored at `saves/{their uid}` and only they can read or
write it. Each short code is a snapshot stored at `codes/{CODE}`: anyone who types the
code can load it, nobody can change or delete it, and codes can't be listed.
