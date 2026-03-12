"""Transition algorithm for DJ-style playlist mixing."""
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import math


class Key(Enum):
    """Musical keys using Camelot wheel notation."""
    C_MAJOR = ("C", "major")
    A_MINOR = ("A", "minor")
    F_MAJOR = ("F", "major")
    D_MINOR = ("D", "minor")
    G_MAJOR = ("G", "major")
    E_MINOR = ("E", "minor")
    D_MAJOR = ("D", "major")
    B_MINOR = ("B", "minor")
    A_MAJOR = ("A", "major")
    F_MINOR = ("F", "minor")
    E_MAJOR = ("E", "major")
    C_MINOR = ("C", "minor")
    
    def __init__(self, root: str, quality: str):
        self.root = root
        self.quality = quality


# Camelot wheel transitions (compatible key pairs)
HARMONIC_COMPATIBLE = {
    # Same key
    Key.C_MAJOR: [Key.C_MAJOR, Key.A_MINOR],
    Key.A_MINOR: [Key.C_MAJOR, Key.A_MINOR],
    
    # Perfect 5th / dominant
    Key.G_MAJOR: [Key.G_MAJOR, Key.E_MINOR, Key.C_MAJOR, Key.A_MINOR],
    Key.E_MINOR: [Key.E_MINOR, Key.C_MAJOR, Key.G_MAJOR],
    
    # Relative minor/major
    Key.C_MAJOR: [Key.C_MAJOR, Key.A_MINOR],
    Key.A_MINOR: [Key.A_MINOR, Key.C_MAJOR],
    
    # Flat 5 / sharp 4
    Key.F_MINOR: [Key.F_MINOR, Key.C_MINOR, Key.G_MINOR, Key.D_FLAT_MAJOR],
    Key.C_MINOR: [Key.C_MINOR, Key.G_MINOR, Key.F_MINOR],
    
    # Common transitions
    Key.D_MAJOR: [Key.D_MAJOR, Key.B_MINOR, Key.A_MAJOR, Key.F_SHARP_MINOR],
    Key.B_MINOR: [Key.B_MINOR, Key.D_MAJOR, Key.F_SHARP_MINOR],
}


@dataclass
class TrackFeatures:
    """Audio features for a track."""
    id: str
    name: str
    bpm: float
    key: int  # 0-11 (C, C#, D, D#, E, F, F#, G, G#, A, A#, B)
    key_name: str
    energy: float  # 0.0 - 1.0
    danceability: float  # 0.0 - 1.0
    valence: float  # 0.0 - 1.0 (mood: sad to happy)
    loudness: float  # -60 to 0 dB
    duration_ms: int


@dataclass
class TransitionNote:
    """Notes about a transition between two tracks."""
    from_track: str
    to_track: str
    score: float  # 0.0 - 1.0
    bpm_diff: int
    key_compatible: bool
    energy_change: float
    notes: str


def calculate_bpm_compatibility(bpm1: float, bpm2: float) -> Tuple[float, int]:
    """
    Calculate BPM compatibility score and difference.
    Returns (score 0-1, difference in BPM).
    """
    bpm_diff = abs(bpm1 - bpm2)
    
    # Perfect transitions: exact match, double/half speed
    if bpm_diff < 2:
        return 1.0, int(bpm_diff)
    
    # Check for harmonic mixing (double/half speed compatibility)
    bpm_ratio = max(bpm1, bpm2) / min(bpm1, bpm2)
    
    # Double/half tempo (DJ standard)
    if 1.9 <= bpm_ratio <= 2.1:
        return 0.9, int(bpm_diff)
    
    # Triple/quadrupole
    if 2.9 <= bpm_ratio <= 3.1:
        return 0.8, int(bpm_diff)
    
    # Sub-harmonic
    if 0.45 <= bpm_ratio <= 0.55:
        return 0.7, int(bpm_diff)
    
    # Near-miss compatible (within 3-5 BPM)
    if bpm_diff < 5:
        return 0.7, int(bpm_diff)
    
    # Compatible regions
    if bpm_diff < 10:
        return 0.5, int(bpm_diff)
    
    # Incompatible
    return 0.1, int(bpm_diff)


def key_to_camelot(key_num: int, mode: int) -> Optional[str]:
    """
    Convert Spotify key/mode to Camelot notation.
    key_num: 0-11 (C, C#, D, D#, E, F, F#, G, G#, A, A#, B)
    mode: 1 for major, 0 for minor
    """
    if not (0 <= key_num <= 11):
        return None
    
    camelot_map = {
        (0, 1): "8B",   # C major
        (0, 0): "8A",   # C minor
        (1, 1): "9B",   # C# major
        (1, 0): "3A",   # C# minor
        (2, 1): "10B",  # D major
        (2, 0): "10A",  # D minor
        (3, 1): "4B",   # D# major (actuallyEb)
        (3, 0): "11A",  # D# minor
        (4, 1): "5B",   # E major
        (4, 0): "12A",  # E minor
        (5, 1): "12B",  # F major
        (5, 0): "1A",   # F minor
        (6, 1): "2B",   # F# major (Gb)
        (6, 0): "2A",   # F# minor
        (7, 1): "3B",   # G major
        (7, 0): "9A",   # G minor
        (8, 1): "4B",   # G# major (Ab)
        (8, 0): "11A",  # G# minor
        (9, 1): "5B",   # A major
        (9, 0): "12A",  # A minor
        (10, 1): "6B",  # A# major (Bb)
        (10, 0): "2A",  # A# minor
        (11, 1): "7B",  # B major
        (11, 0): "3A",  # B minor
    }
    
    return camelot_map.get((key_num, mode), None)


def is_harmonic_compatible(key1_num: int, mode1: int, key2_num: int, mode2: int) -> bool:
    """Check if two tracks are harmonically compatible."""
    key1_camelot = key_to_camelot(key1_num, mode1)
    key2_camelot = key_to_camelot(key2_num, mode2)
    
    if not key1_camelot or not key2_camelot:
        return False
    
    # Same key
    if key1_camelot == key2_camelot:
        return True
    
    # Camelot wheel neighbors (±1 hour)
    key1_num_cam = int(key1_camelot[:-1])
    key2_num_cam = int(key2_camelot[:-1])
    
    # Same number (parallel minor/major)
    if key1_num_cam == key2_num_cam:
        return True
    
    # Clockwise (+1 hour) - compatible key
    if (key1_num_cam % 12) + 1 == key2_num_cam:
        return True
    
    # Counter-clockwise (-1 hour) - compatible key
    if (key1_num_cam - 2) % 12 + 1 == key2_num_cam:
        return True
    
    return False


def calculate_transition_score(track1: TrackFeatures, track2: TrackFeatures) -> float:
    """
    Calculate overall transition compatibility score.
    Returns 0.0 - 1.0 where 1.0 is perfect mix.
    """
    if not track1 or not track2:
        return 0.0
    
    # BPM compatibility (40% weight)
    bpm_score, _ = calculate_bpm_compatibility(track1.bpm, track2.bpm)
    bpm_weight = 0.4
    
    # Key compatibility (30% weight)
    key_score = 1.0 if is_harmonic_compatible(
        track1.key, 1 if "major" in track1.key_name.lower() else 0,
        track2.key, 1 if "major" in track2.key_name.lower() else 0
    ) else 0.0
    
    if key_score == 0.0:
        # Try to get mode from key name
        key_score = 1.0 if is_harmonic_compatible(
            track1.key, 1, track2.key, 1
        ) else 0.3  # Partial credit for any key match
    key_weight = 0.3
    
    # Energy flow (20% weight)
    energy_diff = abs(track1.energy - track2.energy)
    energy_score = max(0.0, 1.0 - energy_diff * 2)  # Prefer gradual energy changes
    energy_weight = 0.2
    
    # Danceability complement (10% weight)
    dance_diff = abs(track1.danceability - track2.danceability)
    dance_score = max(0.0, 1.0 - dance_diff * 2)
    dance_weight = 0.1
    
    total_score = (
        bpm_score * bpm_weight +
        key_score * key_weight +
        energy_score * energy_weight +
        dance_score * dance_weight
    )
    
    return round(total_score, 3)


def generate_transition_notes(track1: TrackFeatures, track2: TrackFeatures) -> TransitionNote:
    """Generate detailed notes about a transition."""
    bpm_compat, bpm_diff = calculate_bpm_compatibility(track1.bpm, track2.bpm)
    
    key1_mode = 1 if "major" in track1.key_name.lower() else 0
    key2_mode = 1 if "major" in track2.key_name.lower() else 0
    key_compatible = is_harmonic_compatible(track1.key, key1_mode, track2.key, key2_mode)
    
    notes = []
    
    # BPM notes
    if bpm_compat >= 0.9:
        notes.append(f"Perfect tempo match ({round(track1.bpm)} → {round(track2.bpm)} BPM)")
    elif bpm_compat >= 0.7:
        notes.append(f"Compatible tempo ({bpm_diff} BPM difference)")
    else:
        notes.append(f"Tempo adjustment needed ({bpm_diff} BPM difference)")
    
    # Key notes
    if key_compatible:
        notes.append("Harmonic mixing compatible")
    else:
        notes.append("Key clash warning - fast mix recommended")
    
    # Energy notes
    energy_change = track2.energy - track1.energy
    if energy_change > 0.2:
        notes.append("Energy build-up")
    elif energy_change < -0.2:
        notes.append("Energy drop")
    else:
        notes.append("Smooth energy flow")
    
    return TransitionNote(
        from_track=track1.name,
        to_track=track2.name,
        score=calculate_transition_score(track1, track2),
        bpm_diff=bpm_diff,
        key_compatible=key_compatible,
        energy_change=round(energy_change, 3),
        notes=" | ".join(notes)
    )


def build_optimal_order(tracks: List[TrackFeatures], energy_flow: str = "smooth") -> List[TrackFeatures]:
    """
    Build optimal playlist order based on energy flow preference.
    
    energy_flow options:
    - "rising": Start low energy, build to high
    - "falling": Start high energy, drop to low
    - "wave": Up and down energy pattern
    - "smooth": Minimize energy changes between tracks
    """
    if not tracks:
        return []
    
    if len(tracks) <= 2:
        return tracks
    
    sorted_tracks = sorted(tracks, key=lambda t: t.energy)
    
    if energy_flow == "rising":
        # Simple ascending energy
        return sorted_tracks
    
    elif energy_flow == "falling":
        # Descending energy
        return list(reversed(sorted_tracks))
    
    elif energy_flow == "wave":
        # Peak in middle: low → high → low
        mid = len(sorted_tracks) // 2
        return sorted_tracks[:mid][::-1] + sorted_tracks[mid:]
    
    else:  # "smooth" - greedy approach
        result = [sorted_tracks[0]]  # Start with lowest energy
        remaining = sorted_tracks[1:]
        
        while remaining:
            current = result[-1]
            best_next = None
            best_score = -1
            
            for track in remaining:
                score = 1.0 - abs(track.energy - current.energy)
                # Tie-breaker: BPM compatibility
                bpm_score, _ = calculate_bpm_compatibility(current.bpm, track.bpm)
                score = score * 0.7 + bpm_score * 0.3
                
                if score > best_score:
                    best_score = score
                    best_next = track
            
            if best_next:
                result.append(best_next)
                remaining.remove(best_next)
            else:
                break
        
        return result


def optimize_playlist_order(tracks: List[TrackFeatures]) -> Tuple[List[TrackFeatures], List[TransitionNote]]:
    """
    Find the optimal playlist ordering using a greedy approach.
    Returns ordered tracks and all transition notes.
    """
    if not tracks:
        return [], []
    
    # First, organize by energy for better base flow
    ordered = build_optimal_order(tracks, energy_flow="smooth")
    
    # Generate transition notes for each pair
    transitions = []
    for i in range(len(ordered) - 1):
        note = generate_transition_notes(ordered[i], ordered[i + 1])
        transitions.append(note)
    
    # Try to improve ordering for better transitions
    improved = ordered
    best_total_score = sum(t.score for t in transitions)
    
    # Simple 2-opt improvement
    for i in range(1, len(improved) - 1):
        for j in range(i + 1, len(improved)):
            if j == i + 1:
                continue
            
            # Swap test
            test_order = improved[:i] + improved[i:j][::-1] + improved[j:]
            test_transitions = []
            for k in range(len(test_order) - 1):
                test_transitions.append(generate_transition_notes(test_order[k], test_order[k + 1]))
            
            test_score = sum(t.score for t in test_transitions)
            
            if test_score > best_total_score:
                improved = test_order
                best_total_score = test_score
                transitions = test_transitions
    
    return improved, transitions