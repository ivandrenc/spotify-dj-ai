// Shared types for Spotify DJ AI

export interface Track {
  id: string;
  name: string;
  artist: string;
  album: string;
  albumArt: string;
  duration_ms: number;
  bpm: number;
  key: string; // e.g., "4A", "11B"
  energy: number; // 0-1
  preview_url?: string;
  spotify_uri?: string;
}

export interface TransitionNote {
  from_track: string;
  to_track: string;
  cue_point: string; // e.g., "2:30", "end of current track"
  bpm_diff: number;
  advice: string; // e.g., "Cue crossfade at 2:30, +4 BPM"
}

export interface Playlist {
  id: string;
  name: string;
  tracks: Track[];
  transition_notes: TransitionNote[];
  total_duration_ms: number;
  created_at: string;
}

export interface GeneratePlaylistRequest {
  event_type: string; // e.g., "reggaeton party", "chill evening"
  duration_minutes: number;
  energy_level: number; // 1-10
  spotify_user_id?: string;
}

export interface GeneratePlaylistResponse {
  playlist: Playlist;
  message: string;
}

export interface SpotifyAuthUrl {
  url: string;
}

export interface User {
  id: string;
  display_name: string;
  email: string;
  images: { url: string }[];
  country: string;
}

export interface ApiError {
  error: string;
  message: string;
}