'use client';

import { useState } from 'react';
import { Play, Pause, Plus, ArrowRight, Clock, Activity, Music, RefreshCw, ExternalLink } from 'lucide-react';

interface Track {
  id: string;
  name: string;
  artist: string;
  album: string;
  albumArt: string;
  duration_ms: number;
  bpm: number;
  key: string;
  energy: number;
  preview_url?: string;
  spotify_uri?: string;
}

interface TransitionNote {
  from_track: string;
  to_track: string;
  cue_point: string;
  bpm_diff: number;
  advice: string;
}

interface Playlist {
  id: string;
  name: string;
  tracks: Track[];
  transition_notes: TransitionNote[];
  total_duration_ms: number;
  created_at: string;
}

interface PlaylistViewProps {
  playlist: Playlist;
  onPushToSpotify: () => void;
  onNewPlaylist: () => void;
}

function formatDuration(ms: number): string {
  const minutes = Math.floor(ms / 60000);
  const seconds = Math.floor((ms % 60000) / 1000);
  return `${minutes}:${seconds.toString().padStart(2, '0')}`;
}

export function PlaylistView({ playlist, onPushToSpotify, onNewPlaylist }: PlaylistViewProps) {
  const [currentTrack, setCurrentTrack] = useState<Track | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);

  // Auto-generate playlist name based on event type if not set
  const playlistName = playlist.name || 'AI Generated Playlist';

  return (
    <div className="space-y-6">
      {/* Playlist Header */}
      <div className="bg-gradient-to-r from-spotify-green/20 via-spotify-gray/10 to-transparent rounded-2xl p-6 border border-white/10">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold mb-2">{playlistName}</h2>
            <div className="flex flex-wrap items-center gap-4 text-sm text-spotify-light">
              <span className="flex items-center gap-1">
                <Music className="w-4 h-4" />
                {playlist.tracks.length} tracks
              </span>
              <span className="flex items-center gap-1">
                <Clock className="w-4 h-4" />
                {formatDuration(playlist.total_duration_ms)}
              </span>
              <span className="flex items-center gap-1">
                <Activity className="w-4 h-4" />
                AI-powered transitions
              </span>
            </div>
          </div>
          <div className="flex gap-3">
            <button
              onClick={onNewPlaylist}
              className="flex items-center gap-2 px-4 py-2 bg-white/10 hover:bg-white/20 rounded-lg transition-colors"
            >
              <RefreshCw className="w-4 h-4" />
              New Playlist
            </button>
            <button
              onClick={onPushToSpotify}
              className="flex items-center gap-2 px-6 py-2 bg-spotify-green hover:bg-[#1ed760] text-black font-semibold rounded-lg transition-colors"
            >
              <Plus className="w-4 h-4" />
              Push to Spotify
            </button>
          </div>
        </div>
      </div>

      {/* Track List */}
      <div className="bg-spotify-gray/5 rounded-2xl overflow-hidden border border-white/10">
        {playlist.tracks.map((track, index) => (
          <div 
            key={track.id}
            className={`group flex items-center gap-4 p-4 border-b border-white/5 hover:bg-white/5 transition-colors ${
              currentTrack?.id === track.id ? 'bg-spotify-green/10' : ''
            }`}
          >
            {/* Track Number / Play Button */}
            <div className="w-8 text-center">
              <button
                onClick={() => {
                  if (currentTrack?.id === track.id) {
                    setIsPlaying(!isPlaying);
                  } else {
                    setCurrentTrack(track);
                    setIsPlaying(true);
                  }
                }}
                className="w-8 h-8 flex items-center justify-center"
              >
                {currentTrack?.id === track.id && isPlaying ? (
                  <Pause className="w-5 h-5 text-spotify-green" />
                ) : (
                  <span className="text-spotify-light group-hover:text-spotify-green font-mono">
                    {index + 1}
                  </span>
                )}
              </button>
            </div>

            {/* Album Art */}
            <img
              src={track.albumArt}
              alt={track.album}
              className="w-12 h-12 rounded-lg shadow-lg"
            />

            {/* Track Info */}
            <div className="flex-1 min-w-0">
              <h3 className="font-semibold truncate group-hover:text-spotify-green transition-colors">
                {track.name}
              </h3>
              <p className="text-sm text-spotify-light truncate">{track.artist}</p>
            </div>

            {/* BPM & Key */}
            <div className="flex items-center gap-4 text-sm">
              <div className="flex items-center gap-1 text-spotify-light">
                <Activity className="w-4 h-4" />
                <span className="font-mono">{track.bpm}</span>
              </div>
              <div className="w-10 h-8 flex items-center justify-center bg-white/10 rounded-lg font-mono text-sm">
                {track.key}
              </div>
              <div className="w-16 text-right text-spotify-light">
                {formatDuration(track.duration_ms)}
              </div>
            </div>

            {/* Transition Advice */}
            {index < playlist.tracks.length - 1 && (
              <TransitionNoteBadge 
                transition={playlist.transition_notes[index]} 
              />
            )}
          </div>
        ))}
      </div>

      {/* Transition Guide */}
      {playlist.transition_notes.length > 0 && (
        <div className="bg-blue-500/10 border border-blue-500/30 rounded-xl p-6">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <ArrowRight className="w-5 h-5 text-blue-400" />
            Transition Guide
          </h3>
          <div className="space-y-3">
            {playlist.transition_notes.slice(0, 3).map((t, i) => (
              <div 
                key={i}
                className="flex items-start gap-4 text-sm bg-white/5 rounded-lg p-3"
              >
                <ArrowRight className="w-4 h-4 text-spotify-green mt-0.5 shrink-0" />
                <p className="text-spotify-light">
                  {t.advice}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Footer */}
      <div className="text-center text-sm text-spotify-light">
        <p>Generated on {new Date(playlist.created_at).toLocaleDateString()}</p>
      </div>
    </div>
  );
}

function TransitionNoteBadge({ transition }: { transition: TransitionNote }) {
  return (
    <div 
      className="w-48 p-2 bg-gradient-to-r from-purple-500/20 to-blue-500/20 rounded-lg border border-purple-500/30 hidden xl:block"
      title={transition.advice}
    >
      <p className="text-xs text-purple-300 line-clamp-2">
        {transition.cue_point}: {transition.advice}
      </p>
    </div>
  );
}