"""Spotify API integration using Spotipy."""
import os
from typing import List, Dict, Optional
from urllib.parse import urlencode
import base64

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import httpx


class SpotifyService:
    """Service for Spotify API interactions."""
    
    def __init__(self):
        self._client_id = os.getenv("SPOTIFY_CLIENT_ID", "")
        self._client_secret = os.getenv("SPOTIFY_CLIENT_SECRET", "")
        self._redirect_uri = os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8000/auth/callback")
        self._scopes = [
            "user-read-private",
            "user-read-email", 
            "user-top-read",
            "user-library-read",
            "playlist-read-private",
            "playlist-modify-public",
            "playlist-modify-private"
        ]
        self._demo_token: Optional[str] = None
        self._demo_mode = not (self._client_id and self._client_secret)
        
    def initialize(self):
        """Initialize the service."""
        if self._demo_mode:
            print("Running in demo mode - set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET for full functionality")
            self._demo_token = self._get_demo_token()
    
    def close(self):
        """Cleanup resources."""
        pass
    
    def _get_demo_token(self) -> str:
        """Get demo token for testing without real auth."""
        # Return a placeholder for demo mode
        return "demo_token"
    
    def get_auth_url(self) -> str:
        """Generate Spotify OAuth URL."""
        params = {
            "client_id": self._client_id,
            "response_type": "code",
            "redirect_uri": self._redirect_uri,
            "scope": " ".join(self._scopes),
            "show_dialog": "true"
        }
        return f"https://accounts.spotify.com/authorize?{urlencode(params)}"
    
    def get_access_token(self, code: str) -> Dict:
        """Exchange authorization code for access token."""
        if self._demo_mode:
            return {"access_token": "demo_token", "token_type": "Bearer"}
        
        auth_header = base64.b64encode(
            f"{self._client_id}:{self._client_secret}".encode()
        ).decode()
        
        async def _do_token_exchange():
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://accounts.spotify.com/api/token",
                    data={
                        "grant_type": "authorization_code",
                        "code": code,
                        "redirect_uri": self._redirect_uri
                    },
                    headers={"Authorization": f"Basic {auth_header}"}
                )
                return response.json()
        
        # For sync usage with Spotipy
        oauth = SpotifyOAuth(
            client_id=self._client_id,
            client_secret=self._client_secret,
            redirect_uri=self._redirect_uri,
            scope=" ".join(self._scopes)
        )
        
        token_info = oauth.get_access_token(code)
        return token_info
    
    def get_current_user(self, access_token: Optional[str] = None) -> Dict:
        """Get current user's profile info."""
        if self._demo_mode:
            return {
                "id": "demo_user_123",
                "display_name": "Demo User",
                "email": "demo@example.com",
                "country": "US"
            }
        
        sp = spotipy.Spotify(auth=access_token)
        user = sp.current_user()
        return {
            "id": user["id"],
            "display_name": user["display_name"],
            "email": user.get("email"),
            "country": user.get("country")
        }
    
    def get_user_info(self, access_token: str) -> Dict:
        """Get user info (alias for get_current_user)."""
        return self.get_current_user(access_token)
    
    def search_tracks(
        self, 
        access_token: str, 
        query: str, 
        limit: int = 20
    ) -> List[Dict]:
        """Search for tracks matching a query."""
        if self._demo_mode:
            return self._get_demo_tracks(limit)
        
        sp = spotipy.Spotify(auth=access_token)
        results = sp.search(q=query, type="track", limit=limit)
        
        tracks = []
        for item in results["tracks"]["items"]:
            tracks.append({
                "id": item["id"],
                "name": item["name"],
                "artists": [{"name": a["name"], "id": a["id"]} for a in item["artists"]],
                "album": item["album"]["name"],
                "duration_ms": item["duration_ms"],
                "preview_url": item["preview_url"],
                "external_url": item["external_urls"]["spotify"],
                "uri": item["uri"]
            })
        
        return tracks
    
    def _get_demo_tracks(self, limit: int) -> List[Dict]:
        """Generate demo tracks for testing."""
        genres = ["electronic", "house", "techno", "pop", "rock"]
        demo_tracks = []
        
        for i in range(min(limit, 20)):
            genre = genres[i % len(genres)]
            demo_tracks.append({
                "id": f"demo_track_{i}",
                "name": f"Demo {genre.title()} Track {i+1}",
                "artists": [{"name": f"DJ Sample", "id": "demo_artist_1"}],
                "album": f"{genre.title()} Compilation",
                "duration_ms": 180000 + (i * 10000),
                "preview_url": None,
                "external_url": "https://open.spotify.com",
                "uri": f"spotify:track:demo:{i}"
            })
        
        return demo_tracks
    
    def get_audio_features(
        self, 
        access_token: str, 
        track_ids: List[str]
    ) -> List[Optional[Dict]]:
        """Get audio features for multiple tracks."""
        if self._demo_mode:
            return self._get_demo_features(track_ids)
        
        if not track_ids:
            return []
        
        sp = spotipy.Spotify(auth=access_token)
        
        # Batch in groups of 100 (API limit)
        all_features = []
        for i in range(0, len(track_ids), 100):
            batch = track_ids[i:i+100]
            features = sp.audio_features(batch)
            all_features.extend(features)
        
        return all_features
    
    def get_track_features(self, access_token: str, track_id: str) -> Optional[Dict]:
        """Get audio features for a single track."""
        results = self.get_audio_features(access_token, [track_id])
        return results[0] if results else None
    
    def _get_demo_features(self, track_ids: List[str]) -> List[Optional[Dict]]:
        """Generate demo audio features."""
        import random
        
        features = []
        key_names = [
            "C major", "C# major", "D major", "D# major", "E major",
            "F major", "F# major", "G major", "G# major", "A major",
            "A# major", "B major", "C minor", "C# minor", "D minor",
            "D# minor", "E minor", "F minor", "F# minor", "G minor",
            "G# minor", "A minor", "A# minor", "B minor"
        ]
        
        for i, track_id in enumerate(track_ids):
            if track_id.startswith("demo_track_"):
                # Realistic demo values
                features.append({
                    "id": track_id,
                    "tempo": 110 + random.randint(-10, 25),
                    "key": random.randint(0, 11),
                    "key_name": random.choice(key_names),
                    "mode": random.randint(0, 1),
                    "energy": round(random.uniform(0.4, 0.95), 3),
                    "danceability": round(random.uniform(0.5, 0.9), 3),
                    "valence": round(random.uniform(0.3, 0.85), 3),
                    "loudness": round(random.uniform(-12, -3), 2),
                    "speechiness": round(random.uniform(0, 0.3), 3),
                    "acousticness": round(random.uniform(0, 0.5), 3),
                    "instrumentalness": round(random.uniform(0, 0.7), 3),
                    "liveness": round(random.uniform(0, 0.3), 3),
                    "duration_ms": 180000 + (i * 10000)
                })
            else:
                features.append(None)
        
        return features
    
    def get_user_top_tracks(
        self, 
        access_token: str, 
        time_range: str = "medium_term",
        limit: int = 50
    ) -> List[Dict]:
        """Get user's top tracks."""
        if self._demo_mode:
            return self._get_demo_tracks(limit)
        
        sp = spotipy.Spotify(auth=access_token)
        results = sp.current_user_top_tracks(time_range=time_range, limit=limit)
        
        tracks = []
        for item in results["items"]:
            tracks.append({
                "id": item["id"],
                "name": item["name"],
                "artists": [{"name": a["name"], "id": a["id"]} for a in item["artists"]],
                "album": item["album"]["name"],
                "duration_ms": item["duration_ms"],
                "preview_url": item["preview_url"],
                "external_url": item["external_urls"]["spotify"],
                "uri": item["uri"]
            })
        
        return tracks


# Global service instance
sp_service = SpotifyService()