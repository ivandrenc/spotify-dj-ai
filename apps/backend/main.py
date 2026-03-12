"""FastAPI application for the playlist engine."""
import os
from contextlib import asynccontextmanager
from typing import Optional, List
from dataclasses import dataclass, field

from fastapi import FastAPI, HTTPException, Query, Depends, Cookie
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

from .services.spotify import SpotifyService, sp_service
from .services.transition import (
    TrackFeatures, TransitionNote, 
    optimize_playlist_order, generate_transition_notes
)


@dataclass
class TrackData:
    """Simplified track data from API responses."""
    id: str
    name: str
    artists: List[str]
    album: str
    duration_ms: int
    preview_url: Optional[str]
    external_url: str


@dataclass
class PlaylistRequest(BaseModel):
    """Request to generate a playlist."""
    prompt: str
    num_tracks: int = 10
    energy_flow: str = "smooth"  # smooth, rising, falling, wave


@dataclass
class PlaylistResponse(BaseModel):
    """Playlist generation response."""
    id: str
    name: str
    description: str
    tracks: List[dict]
    transitions: List[dict]
    total_duration_ms: int


@dataclass
class TransitionResponse(BaseModel):
    """Single transition data."""
    from_track: str
    to_track: str
    score: float
    bpm_diff: int
    key_compatible: bool
    energy_change: float
    notes: str


@dataclass
class TrackFeaturesResponse(BaseModel):
    """Track audio features."""
    id: str
    name: str
    bpm: float
    key: str
    energy: float
    danceability: float
    valence: float


# In-memory storage for demo (use Redis/DB in production)
_generated_playlists = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    sp_service.initialize()
    yield
    # Shutdown
    sp_service.close()


app = FastAPI(
    title="Playlist Engine API",
    description="Generate seamless DJ-style playlists with intelligent transitions",
    version="1.0.0",
    lifespan=lifespan
)


def get_spotify_service() -> SpotifyService:
    """Dependency to get Spotify service."""
    return sp_service


@app.get("/")
async def root():
    """API health check."""
    return {"status": "ok", "message": "Playlist Engine API running"}


@app.get("/auth/login")
async def login():
    """
    Redirect to Spotify OAuth login.
    User will be redirected back to /auth/callback with code.
    """
    auth_url = sp_service.get_auth_url()
    return RedirectResponse(url=auth_url)


@app.get("/auth/callback")
async def callback(code: str, state: Optional[str] = None):
    """
    Handle Spotify OAuth callback.
    Returns user info and sets session cookies.
    """
    try:
        token_info = sp_service.get_access_token(code)
        
        # For demo, just return success with user info
        user_info = sp_service.get_current_user()
        
        response = RedirectResponse(url="/docs", status_code=303)
        
        # In production, set JWT/session cookies here
        # response.set_cookie(key="access_token", value=token_info["access_token"])
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Authentication failed: {str(e)}")


@app.get("/auth/me")
async def get_current_user(access_token: Optional[str] = Cookie(None)):
    """Get current authenticated user info."""
    if not access_token:
        # Use demo mode
        return {"id": "demo_user", "display_name": "Demo User", "demo_mode": True}
    
    try:
        user_data = sp_service.get_user_info(access_token)
        return user_data
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@app.post("/playlist/generate", response_model=PlaylistResponse)
async def generate_playlist(
    request: PlaylistRequest,
    access_token: Optional[str] = Cookie(None)
):
    """
    Generate a playlist from a natural language prompt.
    
    - **prompt**: What kind of music/vibe (e.g., "party hits", "chill study music")
    - **num_tracks**: Number of tracks (default 10)
    - **energy_flow**: smooth, rising, falling, or wave
    """
    # Use provided token or demo mode
    token = access_token if access_token else sp_service._demo_token
    
    try:
        # Step 1: Search/generate seed tracks based on prompt
        seed_tracks = sp_service.search_tracks(token, request.prompt, limit=request.num_tracks)
        
        if not seed_tracks:
            raise HTTPException(status_code=404, detail="No tracks found for this prompt")
        
        # Step 2: Get audio features for all tracks
        track_ids = [t["id"] for t in seed_tracks]
        audio_features = sp_service.get_audio_features(token, track_ids)
        
        # Step 3: Build TrackFeatures objects
        tracks_with_features = []
        for track, features in zip(seed_tracks, audio_features):
            if features and "tempo" in features:
                track_features = TrackFeatures(
                    id=track["id"],
                    name=f"{track['name']} - {', '.join(a['name'] for a in track['artists'])}",
                    bpm=features["tempo"],
                    key=features.get("key", 0),
                    key_name=features.get("key_name", "Unknown"),
                    energy=features.get("energy", 0.5),
                    danceability=features.get("danceability", 0.5),
                    valence=features.get("valence", 0.5),
                    loudness=features.get("loudness", 0),
                    duration_ms=track["duration_ms"]
                )
                tracks_with_features.append(track_features)
        
        # Step 4: Build optimal playlist order with transitions
        ordered_tracks, transitions = optimize_playlist_order(tracks_with_features)
        
        # Step 5: Create response
        playlist_id = f"pl_{request.prompt[:20].lower().replace(' ', '_')}"
        
        playlist = {
            "id": playlist_id,
            "name": f"Mix: {request.prompt.title()}",
            "description": f"AI-generated {request.prompt} mix with smooth transitions",
            "tracks": [
                {
                    "id": t.id,
                    "name": t.name,
                    "bpm": t.bpm,
                    "key": t.key_name,
                    "energy": t.energy,
                    "danceability": t.danceability,
                    "duration_ms": t.duration_ms
                }
                for t in ordered_tracks
            ],
            "transitions": [
                {
                    "from_track": trans.from_track,
                    "to_track": trans.to_track,
                    "score": trans.score,
                    "bpm_diff": trans.bpm_diff,
                    "key_compatible": trans.key_compatible,
                    "energy_change": trans.energy_change,
                    "notes": trans.notes
                }
                for trans in transitions
            ],
            "total_duration_ms": sum(t.duration_ms for t in ordered_tracks)
        }
        
        # Store for retrieval
        _generated_playlists[playlist_id] = playlist
        
        return PlaylistResponse(**playlist)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/playlist/{playlist_id}", response_model=PlaylistResponse)
async def get_playlist(playlist_id: str):
    """Get a previously generated playlist with all transition data."""
    if playlist_id not in _generated_playlists:
        raise HTTPException(status_code=404, detail="Playlist not found")
    
    return PlaylistResponse(**_generated_playlists[playlist_id])


@app.get("/tracks/{track_id}/features", response_model=TrackFeaturesResponse)
async def get_track_features(
    track_id: str,
    access_token: Optional[str] = Cookie(None)
):
    """Get audio features for a specific track."""
    token = access_token if access_token else sp_service._demo_token
    
    try:
        features = sp_service.get_track_features(token, track_id)
        
        if not features:
            raise HTTPException(status_code=404, detail="Track not found")
        
        return TrackFeaturesResponse(
            id=features["id"],
            name=features["name"],
            bpm=features["tempo"],
            key=features.get("key_name", "Unknown"),
            energy=features.get("energy", 0.5),
            danceability=features.get("danceability", 0.5),
            valence=features.get("valence", 0.5)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/playlist/transition")
async def calculate_transition(
    from_track_id: str,
    to_track_id: str,
    access_token: Optional[str] = Cookie(None)
):
    """
    Calculate transition compatibility between two specific tracks.
    """
    token = access_token if access_token else sp_service._demo_token
    
    try:
        # Get audio features for both tracks
        features = sp_service.get_audio_features(token, [from_track_id, to_track_id])
        
        if len(features) < 2 or not features[0] or not features[1]:
            raise HTTPException(status_code=404, detail="Could not find features for one or both tracks")
        
        f1, f2 = features[0], features[1]
        
        track1 = TrackFeatures(
            id=f1["id"],
            name=f1.get("name", "Unknown"),
            bpm=f1["tempo"],
            key=f1.get("key", 0),
            key_name=f1.get("key_name", "Unknown"),
            energy=f1.get("energy", 0.5),
            danceability=f1.get("danceability", 0.5),
            valence=f1.get("valence", 0.5),
            loudness=f1.get("loudness", 0),
            duration_ms=0
        )
        
        track2 = TrackFeatures(
            id=f2["id"],
            name=f2.get("name", "Unknown"),
            bpm=f2["tempo"],
            key=f2.get("key", 0),
            key_name=f2.get("key_name", "Unknown"),
            energy=f2.get("energy", 0.5),
            danceability=f2.get("danceability", 0.5),
            valence=f2.get("valence", 0.5),
            loudness=f2.get("loudness", 0),
            duration_ms=0
        )
        
        transition = generate_transition_notes(track1, track2)
        
        return {
            "from_track": transition.from_track,
            "to_track": transition.to_track,
            "score": transition.score,
            "bpm_diff": transition.bpm_diff,
            "key_compatible": transition.key_compatible,
            "energy_change": transition.energy_change,
            "notes": transition.notes
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/test/mix-demo")
async def demo_mix():
    """
    Demo endpoint showing a pre-generated mix without authentication.
    Useful for testing the transition algorithm.
    """
    # Create a demo mix with sample data
    demo_tracks = [
        TrackFeatures(
            id="1", name="Summer Vibes - DJ Sample", bpm=120, key=0, key_name="C major",
            energy=0.6, danceability=0.8, valence=0.7, loudness=-5, duration_ms=180000
        ),
        TrackFeatures(
            id="2", name="Deep House Dreams", bpm=124, key=7, key_name="G major",
            energy=0.7, danceability=0.9, valence=0.6, loudness=-4, duration_ms=210000
        ),
        TrackFeatures(
            id="3", name="Progressive Energy", bpm=128, key=9, key_name="A major",
            energy=0.85, danceability=0.8, valence=0.7, loudness=-3, duration_ms=200000
        ),
        TrackFeatures(
            id="4", name="Peak Time Anthem", bpm=130, key=5, key_name="F major",
            energy=0.95, danceability=0.85, valence=0.8, loudness=-2, duration_ms=240000
        ),
        TrackFeatures(
            id="5", name="Cool Down Session", bpm=118, key=2, key_name="D major",
            energy=0.4, danceability=0.6, valence=0.5, loudness=-6, duration_ms=230000
        ),
    ]
    
    ordered, transitions = optimize_playlist_order(demo_tracks)
    
    return {
        "id": "demo_mix",
        "name": "Demo DJ Mix",
        "description": "Sample playlist demonstrating the transition algorithm",
        "tracks": [
            {
                "id": t.id,
                "name": t.name,
                "bpm": t.bpm,
                "key": t.key_name,
                "energy": t.energy,
                "danceability": t.danceability,
                "duration_ms": t.duration_ms
            }
            for t in ordered
        ],
        "transitions": [
            {
                "from_track": trans.from_track,
                "to_track": trans.to_track,
                "score": trans.score,
                "bpm_diff": trans.bpm_diff,
                "key_compatible": trans.key_compatible,
                "energy_change": trans.energy_change,
                "notes": trans.notes
            }
            for trans in transitions
        ],
        "total_duration_ms": sum(t.duration_ms for t in ordered)
    }