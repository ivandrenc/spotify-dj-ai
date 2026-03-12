'use client';

import { useState, useEffect } from 'react';
import { Music } from 'lucide-react';
import { getSpotifyAuthUrl, getCurrentUser, logout } from '@/lib/api';
import { SpotifyConnect } from './SpotifyConnect';
import { PlaylistForm } from './PlaylistForm';
import { PlaylistView } from './PlaylistView';

interface User {
  id: string;
  display_name: string;
  email: string;
  images: { url: string }[];
  country: string;
}

export function HomePage() {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [playlist, setPlaylist] = useState<any>(null);
  const [isGenerating, setIsGenerating] = useState(false);

  useEffect(() => {
    checkAuth();
  }, []);

  async function checkAuth() {
    try {
      const userData = await getCurrentUser();
      setUser(userData);
    } catch (error) {
      console.error('Auth check failed:', error);
    } finally {
      setIsLoading(false);
    }
  }

  async function handleConnect() {
    try {
      const url = await getSpotifyAuthUrl();
      window.location.href = url;
    } catch (error) {
      console.error('Failed to get auth URL:', error);
    }
  }

  async function handleLogout() {
    try {
      await logout();
      setUser(null);
    } catch (error) {
      console.error('Logout failed:', error);
    }
  }

  async function handleGeneratePlaylist(eventType: string, duration: number, energy: number) {
    setIsGenerating(true);
    try {
      const response = await generatePlaylist(eventType, duration, energy);
      setPlaylist(response.playlist);
    } catch (error) {
      console.error('Failed to generate playlist:', error);
      alert('Failed to generate playlist. Please try again.');
    } finally {
      setIsGenerating(false);
    }
  }

  async function handlePushToSpotify() {
    if (!playlist) return;
    
    try {
      await pushToSpotify(playlist.id);
      alert('Playlist pushed to Spotify!');
    } catch (error) {
      console.error('Failed to push to Spotify:', error);
      alert('Failed to push to Spotify. Please try again.');
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-spotify-dark via-black to-spotify-dark">
      {/* Header */}
      <header className="flex items-center justify-between p-6 backdrop-blur-sm bg-black/30 sticky top-0 z-50">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full spotify-gradient flex items-center justify-center">
            <Music className="w-6 h-6 text-black" />
          </div>
          <h1 className="text-xl font-bold tracking-wide">Spotify DJ AI</h1>
        </div>
        
        {user && (
          <div className="flex items-center gap-4">
            {user.images?.[0] && (
              <img 
                src={user.images[0].url} 
                alt={user.display_name}
                className="w-8 h-8 rounded-full"
              />
            )}
            <span className="text-sm text-spotify-light hidden sm:inline">
              {user.display_name}
            </span>
            <button
              onClick={handleLogout}
              className="text-xs text-spotify-light hover:text-white transition-colors"
            >
              Logout
            </button>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8 max-w-4xl">
        {!isLoading && (
          <>
            {!user ? (
              <div className="flex flex-col items-center justify-center py-20">
                <h2 className="text-4xl font-bold text-center mb-4">
                  AI-Powered DJ Playlist Generator
                </h2>
                <p className="text-spotify-light text-center mb-8 max-w-md">
                  Connect your Spotify account and let AI create the perfect 
                  playlist for your event with smart transitions.
                </p>
                <SpotifyConnect onConnect={handleConnect} />
              </div>
            ) : (
              <div className="space-y-8">
                {/* Welcome */}
                <div className="text-center">
                  <p className="text-spotify-light">
                    Welcome back, <span className="text-white font-medium">{user.display_name}</span>!
                    Let's create something amazing.
                  </p>
                </div>

                {/* Form */}
                {!playlist && (
                  <PlaylistForm 
                    onGenerate={handleGeneratePlaylist}
                    isLoading={isGenerating}
                  />
                )}

                {/* Playlist View */}
                {playlist && (
                  <PlaylistView 
                    playlist={playlist}
                    onPushToSpotify={handlePushToSpotify}
                    onNewPlaylist={() => setPlaylist(null)}
                  />
                )}
              </div>
            )}
          </>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center py-20">
            <div className="w-12 h-12 border-2 border-spotify-green border-t-transparent rounded-full animate-spin" />
          </div>
        )}
      </main>
    </div>
  );
}

// Add generatePlaylist and pushToSpotify imports
import { generatePlaylist, pushToSpotify } from '@/lib/api';