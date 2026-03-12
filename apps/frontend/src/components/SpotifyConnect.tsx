'use client';

import { Music2 } from 'lucide-react';

interface SpotifyConnectProps {
  onConnect: () => void;
}

export function SpotifyConnect({ onConnect }: SpotifyConnectProps) {
  return (
    <button
      onClick={onConnect}
      className="group flex items-center gap-3 bg-[#1DB954] hover:bg-[#1ed760] text-black font-semibold px-8 py-4 rounded-full transition-all duration-300 transform hover:scale-105 shadow-lg shadow-green-900/20"
    >
      <Music2 className="w-6 h-6" />
      <span className="text-lg">Connect with Spotify</span>
      <svg
        className="w-5 h-5 opacity-0 group-hover:opacity-100 transition-opacity"
        fill="currentColor"
        viewBox="0 0 24 24"
      >
        <path d="M8 17l10-7-10-7v14zm8-9.5v11l-7-4.5V7l7-4.5z" />
      </svg>
    </button>
  );
}