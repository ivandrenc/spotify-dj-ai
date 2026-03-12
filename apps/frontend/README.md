# Spotify DJ AI - Frontend

Next.js 14+ frontend for the AI-powered playlist generator.

## Setup

```bash
# Install dependencies
npm install

# Copy environment variables
cp .env.example .env.local

# Start development server
npm run dev
```

## Features

- 🎵 **Spotify Connect** - OAuth authentication with Spotify
- 📝 **Playlist Form** - Configure event type, duration, and energy level
- 🎛️ **Playlist View** - Browse tracks with BPM, key, and transition notes
- 🚀 **Push to Spotify** - Save your AI-generated playlist

## Tech Stack

- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- Lucide React (icons)

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:3001` |