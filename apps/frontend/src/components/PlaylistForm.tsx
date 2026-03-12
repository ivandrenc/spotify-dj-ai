'use client';

import { useState } from 'react';
import { Sparkles, Clock, Zap } from 'lucide-react';

interface PlaylistFormProps {
  onGenerate: (eventType: string, duration: number, energy: number) => void;
  isLoading: boolean;
}

const EVENT_TYPES = [
  { value: 'reggaeton party', label: '🔥 Reggaeton Party' },
  { value: 'chill evening', label: '🌙 Chill Evening' },
  { value: 'house vibes', label: '💃 House Vibes' },
  { value: 'workout session', label: '💪 Workout Session' },
  { value: 'study session', label: '📚 Study Session' },
  { value: 'cocktail hour', label: '🍸 Cocktail Hour' },
  { value: 'romantic dinner', label: '💕 Romantic Dinner' },
  { value: 'road trip', label: '🛣️ Road Trip' },
  { value: 'birthday bash', label: '🎂 Birthday Bash' },
  { value: 'techno set', label: '⚡ Techno Set' },
];

export function PlaylistForm({ onGenerate, isLoading }: PlaylistFormProps) {
  const [eventType, setEventType] = useState('');
  const [duration, setDuration] = useState(60);
  const [energy, setEnergy] = useState(5);
  const [customEvent, setCustomEvent] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const type = customEvent || eventType;
    if (!type) return;
    onGenerate(type, duration, energy);
  };

  return (
    <div className="bg-spotify-gray/10 backdrop-blur-sm rounded-2xl p-8 border border-white/10">
      <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
        <Sparkles className="w-6 h-6 text-spotify-green" />
        Create Your Playlist
      </h2>

      <form onSubmit={handleSubmit} className="space-y-8">
        {/* Event Type */}
        <div>
          <label className="block text-sm font-medium mb-3 text-spotify-light">
            What's the occasion?
          </label>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
            {EVENT_TYPES.map((type) => (
              <button
                key={type.value}
                type="button"
                onClick={() => {
                  setEventType(type.value);
                  setCustomEvent('');
                }}
                className={`p-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                  eventType === type.value && !customEvent
                    ? 'bg-spotify-green text-black shadow-lg shadow-green-900/30'
                    : 'bg-white/5 hover:bg-white/10 text-spotify-light hover:text-white'
                }`}
              >
                {type.label}
              </button>
            ))}
          </div>
          
          {/* Custom Event */}
          <div className="mt-4">
            <input
              type="text"
              placeholder="Or type your own... (e.g., 'Latin night')"
              value={customEvent}
              onChange={(e) => {
                setCustomEvent(e.target.value);
                setEventType('');
              }}
              className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white placeholder-spotify-light/50 focus:outline-none focus:border-spotify-green/50 transition-colors"
            />
          </div>
        </div>

        {/* Duration */}
        <div>
          <label className="block text-sm font-medium mb-3 text-spotify-light flex items-center gap-2">
            <Clock className="w-4 h-4" />
            How long should the playlist be?
          </label>
          <div className="flex items-center gap-4">
            <input
              type="range"
              min="15"
              max="240"
              step="15"
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              className="flex-1 h-2 bg-white/20 rounded-full appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-6 [&::-webkit-slider-thumb]:h-6 [&::-webkit-slider-thumb]:bg-spotify-green [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:cursor-pointer [&::-webkit-slider-thumb]:shadow-lg"
            />
            <span className="text-xl font-semibold min-w-[80px] text-right">
              {Math.floor(duration / 60)}h {duration % 60 > 0 ? `${duration % 60}m` : ''}
            </span>
          </div>
        </div>

        {/* Energy Level */}
        <div>
          <label className="block text-sm font-medium mb-3 text-spotify-light flex items-center gap-2">
            <Zap className="w-4 h-4" />
            Energy Level: <span className="text-white font-semibold">{energy}/10</span>
          </label>
          <div className="flex items-center gap-4">
            <span className="text-spotify-light text-sm">Chill</span>
            <input
              type="range"
              min="1"
              max="10"
              step="1"
              value={energy}
              onChange={(e) => setEnergy(Number(e.target.value))}
              className="flex-1 h-2 bg-white/20 rounded-full appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-6 [&::-webkit-slider-thumb]:h-6 [&::-webkit-slider-thumb]:bg-gradient-to-r [&::-webkit-slider-thumb]:from-blue-400 [&::-webkit-slider-thumb]:to-spotify-green [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:cursor-pointer [&::-webkit-slider-thumb]:shadow-lg"
            />
            <span className="text-spotify-light text-sm">Intense</span>
          </div>
          
          {/* Energy Preview */}
          <div className="mt-3 flex gap-1">
            {Array.from({ length: 10 }).map((_, i) => (
              <div
                key={i}
                className={`h-2 flex-1 rounded-full transition-colors ${
                  i < energy ? 'bg-spotify-green' : 'bg-white/20'
                }`}
              />
            ))}
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={isLoading || (!eventType && !customEvent)}
          className="w-full bg-spotify-green hover:bg-[#1ed760] disabled:bg-white/10 disabled:cursor-not-allowed text-black font-semibold py-4 rounded-xl transition-all duration-300 transform hover:scale-[1.02] active:scale-[0.98] flex items-center justify-center gap-2"
        >
          {isLoading ? (
            <>
              <div className="w-5 h-5 border-2 border-black border-t-transparent rounded-full animate-spin" />
              Generating Playlist...
            </>
          ) : (
            <>
              <Sparkles className="w-5 h-5" />
              Generate Playlist
            </>
          )}
        </button>
      </form>
    </div>
  );
}