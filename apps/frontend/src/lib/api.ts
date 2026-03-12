const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3001';

export async function getSpotifyAuthUrl(): Promise<string> {
  const res = await fetch(`${API_URL}/auth/spotify/url`, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
    },
  });
  
  if (!res.ok) {
    throw new Error('Failed to get Spotify auth URL');
  }
  
  const data = await res.json();
  return data.url;
}

export async function getCurrentUser(): Promise<any> {
  const res = await fetch(`${API_URL}/auth/spotify/user`, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
    },
  });
  
  if (!res.ok) {
    return null;
  }
  
  return res.json();
}

export async function generatePlaylist(
  eventType: string,
  durationMinutes: number,
  energyLevel: number
): Promise<any> {
  const res = await fetch(`${API_URL}/api/generate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      event_type: eventType,
      duration_minutes: durationMinutes,
      energy_level: energyLevel,
    }),
  });
  
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.message || 'Failed to generate playlist');
  }
  
  return res.json();
}

export async function pushToSpotify(playlistId: string): Promise<any> {
  const res = await fetch(`${API_URL}/api/push-to-spotify`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      playlist_id: playlistId,
    }),
  });
  
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.message || 'Failed to push to Spotify');
  }
  
  return res.json();
}

export async function logout(): Promise<void> {
  await fetch(`${API_URL}/auth/logout`, {
    method: 'POST',
  });
}