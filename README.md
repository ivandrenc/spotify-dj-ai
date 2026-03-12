# 🎧 Spotify DJ AI

AI-powered playlist curator with smart transitions for parties.

## Features

- 🎵 **Spotify Connect** - OAuth login
- 🤖 **AI Playlist Generation** - Describe your event ("reggaeton party, 3 hours, high energy")
- 🎚️ **Smart Transitions** - BPM matching, key compatibility, energy flow
- 📋 **Transition Notes** - Cues for manual mixing

## Quick Start

### Backend (FastAPI)
```bash
cd apps/backend
pip install -r requirements.txt
export SPOTIFY_CLIENT_ID=your_id
export SPOTIFY_CLIENT_SECRET=your_secret
uvicorn main:app --reload
```

### Frontend (Next.js)
```bash
cd apps/frontend
cp .env.example .env.local
npm run dev
```

## Stack

- **Backend**: FastAPI, Spotipy, custom transition algorithm
- **Frontend**: Next.js 14+, Tailwind CSS
- **Shared**: TypeScript types

## Demo Mode

Run backend without Spotify credentials to see the demo playlist.

## License

MIT
