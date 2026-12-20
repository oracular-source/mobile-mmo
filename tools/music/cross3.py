"""Crossroads, three 1-minute options in the Toy Box sound (MUS6 round 2, owner Dec 19 01:28: draft 1 was "a little bit too sad for
the crossroads"; the graveyard must feel like a clear step into ominous, the first "I have something to worry about" place; go back to
the earlier crossroads songs, which had the area's feeling, now with our signature sound; a minute at a time, three options).
All three use Hearth After Dark's tune (tools/music/weird.py cross, tools/music/zone1.py crossroads): the walker's song.
  A Hearth:    the tune as it was, its own modal chords (E minor, D minor, C, B-flat): wistful, a little mysterious
  B Roadside:  folk-bright, the same tune over G, F, C, B-flat (the old 'mixolydian' sound): warm with a touch of mystery
  C Campfire:  homey, the tune in plain G major, a little slower, the celesta singing it like someone humming by Old Wick's fire
  python3 tools/music/cross3.py   -> out/music/bank/crossroads-1min-a.mp3, -b, -c
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
from bank import Mix, bars, produce, level, save, OUT

T = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:3 | B4:1 E5:1 G5:1 | A5:1.5 G5:.5 F5:1 | E5:1 G5:1 E5:1 | D5:2.5 r:.5'
T2 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:2.5 r:.5 | B4:1 E5:1 G5:1 | F5:1.5 E5:.5 C5:1 | D5:1 C5:1 A4:1 | G4:2.5 r:.5'
THREAD = 'E5:.5 D5:.5 C5:1 A4:1 | r:3 | E5:.5 D5:.5 C5:1 A4:1 | B4:3' # the town's four notes, whistled quick
TAKES_D = dict(T='D5:1 G5:1 B5:1 | A5:1.5 G5:.5 E5:1 | D5:2 E5:1 | G5:3 | E5:1 G5:1 C6:1 | B5:1.5 A5:.5 G5:1 | F5:1 A5:1 F5:1 | D5:2.5 r:.5',
              T2='B4:1 D5:1 G5:1 | E5:2 D5:1 | C5:1 E5:1 A5:1 | G5:3 | E5:1 D5:1 B4:1 | C5:1.5 B4:.5 A4:1 | D5:1 C5:1 A4:1 | G4:2.5 r:.5',
              END='D5:1 G5:1 B5:1 | A5:1.5 G5:.5 E5:1 | G5:3') # Roadside's new tune (take d)
TAKES = {
    'a': dict(bpm=105, chime=76, sharp=False, land='E5:3', pulse=(82.4, 110), # Hearth: the old chords
              I='E2 B2 E3 G3 | D3 A3 D4 F4 | C3 G3 C4 E4 | E2 B2 E3 G3',
              A='E2 B2 E3 G3 | D3 A3 D4 F4 | C3 G3 C4 E4 | Bb2 F3 Bb3 D4 | E2 B2 E3 G3 | F2 C3 F3 A3 | A2 E3 A3 C4 | G2 D3 Bb3 D4',
              A2='E2 B2 E3 G3 | D3 A3 D4 F4 | C3 G3 C4 E4 | Bb2 F3 Bb3 D4 | E2 B2 E3 G3 | F2 C3 F3 A3 | D3 A3 C4 F#4 | E2 B2 E3 G3',
              B='A2 E3 A3 C4 | E2 B2 E3 G3 | A2 E3 A3 C4 | E2 B2 E3 G3'),
    'b': dict(bpm=112, chime=79, sharp=False, land='G5:3', pulse=(98.0, 110), # Roadside: G with the flat seventh, folk-bright
              I='G2 D3 B3 D4 | F2 C3 A3 C4 | C3 G3 C4 E4 | G2 D3 B3 D4',
              A='G2 D3 B3 D4 | F2 C3 A3 C4 | C3 G3 C4 E4 | Bb2 F3 Bb3 D4 | E2 B2 E3 G3 | F2 C3 F3 A3 | C3 G3 C4 E4 | G2 D3 B3 D4',
              A2='G2 D3 B3 D4 | F2 C3 A3 C4 | C3 G3 C4 E4 | Bb2 F3 Bb3 D4 | E2 B2 E3 G3 | F2 C3 F3 A3 | D3 A3 C4 F#4 | G2 D3 B3 D4',
              B='A2 E3 A3 C4 | E2 B2 E3 G3 | F2 C3 A3 C4 | G2 D3 B3 D4'),
    # owner, Dec 19 01:43-01:46: "roadside, happier, more leafy"; and no shared notes between areas (the old tune and the town's
    # four notes repeat): a new tune of its own, G major with the folk F, chirps of celesta up high like birds in the leaves
    'd': dict(bpm=116, chime=79, sharp=False, land='G5:3', pulse=(98.0, 130.8), birds=True,
              T='D5:1 G5:1 B5:1 | A5:1.5 G5:.5 E5:1 | D5:2 E5:1 | G5:3 | E5:1 G5:1 C6:1 | B5:1.5 A5:.5 G5:1 | F5:1 A5:1 F5:1 | D5:2.5 r:.5',
              T2='B4:1 D5:1 G5:1 | E5:2 D5:1 | C5:1 E5:1 A5:1 | G5:3 | E5:1 D5:1 B4:1 | C5:1.5 B4:.5 A4:1 | D5:1 C5:1 A4:1 | G4:2.5 r:.5',
              BR='E5:.5 G5:.5 C6:1 G5:1 | D5:.5 G5:.5 B5:2 | C5:.5 F5:.5 A5:1 F5:1 | F#5:.5 A5:.5 D6:2',
              END='D5:1 G5:1 B5:1 | A5:1.5 G5:.5 E5:1 | G5:3',
              I='G2 D3 B3 D4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4',
              A='G2 D3 B3 D4 | A2 E3 A3 C4 | G2 D3 B3 D4 | E2 B2 E3 G3 | C3 G3 C4 E4 | E2 B2 E3 G3 | F2 C3 A3 C4 | D3 A3 D4 F#4',
              A2='G2 D3 B3 D4 | C3 G3 C4 E4 | A2 E3 A3 C4 | G2 D3 B3 D4 | E2 B2 E3 G3 | A2 E3 A3 C4 | D3 A3 C4 F#4 | G2 D3 B3 D4',
              B='C3 G3 C4 E4 | G2 D3 B3 D4 | F2 C3 A3 C4 | D3 A3 D4 F#4',
              ENDC='G2 D3 B3 D4 | A2 E3 A3 C4 | D3 A3 D4 F#4 | G2 D3 B3 D4'),
    # owner, Dec 19 01:58: Roadside's new tune was "really fancy, like Disney"; keep it middle ground, ominous. So: E Dorian, the
    # old folk mode (minor, but its raised sixth keeps it from sounding sad), one dark borrowed chord (C) and a B major turn home;
    # played plain (no turns on long notes), lower (running notes and glass an octave down), one bird each time, 108 bpm
    'e': dict(bpm=108, chime=76, sharp=False, land='E5:3', pulse=(82.4, 82.4), birds=1, orn=False, low=True,
              T='B4:1 E5:1 F#5:1 | G5:2 F#5:1 | E5:1 D5:1 E5:1 | B4:3 | A4:1 C#5:1 E5:1 | D5:1.5 C#5:.5 B4:1 | A4:1 B4:1 D5:1 | E5:2.5 r:.5',
              T2='G5:1 F#5:1 E5:1 | D5:2 B4:1 | C#5:1 E5:1 A5:1 | G5:3 | F#5:1 E5:1 D5:1 | E5:1.5 D5:.5 B4:1 | A4:1 B4:1 G4:1 | E4:2.5 r:.5',
              BR='B4:1 r:2 | A4:1 r:2 | G4:1 F#4:1 E4:1 | r:3',
              END='B4:1 E5:1 F#5:1 | G5:2 F#5:1 | E5:3',
              I='E2 B2 E3 G3 | A2 E3 A3 C#4 | E2 B2 E3 G3 | B2 F#3 B3 D#4',
              A='E2 B2 E3 G3 | G2 D3 B3 D4 | A2 E3 A3 C#4 | E2 B2 E3 G3 | A2 E3 A3 C#4 | D3 A3 D4 F#4 | B2 F#3 B3 D4 | E2 B2 E3 G3',
              A2='E2 B2 E3 G3 | G2 D3 B3 D4 | A2 E3 A3 C#4 | E2 B2 E3 G3 | D3 A3 D4 F#4 | E2 B2 E3 G3 | C3 G3 C4 E4 | E2 B2 E3 G3',
              B='E2 B2 E3 G3 | A2 E3 A3 C#4 | C3 G3 C4 E4 | B2 F#3 B3 D#4',
              ENDC='E2 B2 E3 G3 | G2 D3 B3 D4 | C3 G3 C4 E4 | E2 B2 E3 G3'),
    'c': dict(bpm=100, chime=79, sharp=True, land='G5:3', pulse=(98.0, 110), # Campfire: plain G major, F sharp in the tune
              I='G2 D3 B3 D4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4',
              A='G2 D3 B3 D4 | D3 A3 D4 F#4 | C3 G3 C4 E4 | G2 D3 B3 D4 | E2 B2 E3 G3 | D3 A3 D4 F#4 | C3 G3 C4 E4 | D3 A3 D4 F#4',
              A2='G2 D3 B3 D4 | D3 A3 D4 F#4 | C3 G3 C4 E4 | G2 D3 B3 D4 | E2 B2 E3 G3 | C3 G3 C4 E4 | D3 A3 C4 F#4 | G2 D3 B3 D4',
              B='A2 E3 A3 C4 | E2 B2 E3 G3 | C3 G3 C4 E4 | D3 A3 D4 F#4'),
    # middle-ground trials (owner, Dec 19 01:58 "ABC trials on this"): e above is A; f = B, the Roadside tune toned down (plain, low,
    # minor chords under it); g = C, a new walking tune in A minor, the darkest of the three
    'f': dict(bpm=112, chime=79, sharp=False, land='G5:3', pulse=(82.4, 82.4), birds=1, orn=False, low=True,
              T=TAKES_D['T'], T2=TAKES_D['T2'], BR='E5:1 r:2 | D5:1 r:2 | C5:1 B4:1 A4:1 | r:3', END=TAKES_D['END'],
              I='E2 B2 E3 G3 | A2 E3 A3 C4 | E2 B2 E3 G3 | D3 A3 D4 F#4',
              A='E2 B2 E3 G3 | A2 E3 A3 C4 | G2 D3 B3 D4 | E2 B2 E3 G3 | C3 G3 C4 E4 | E2 B2 E3 G3 | F2 C3 A3 C4 | D3 A3 D4 F#4',
              A2='E2 B2 E3 G3 | C3 G3 C4 E4 | A2 E3 A3 C4 | E2 B2 E3 G3 | E2 B2 E3 G3 | A2 E3 A3 C4 | D3 A3 C4 F#4 | G2 D3 B3 D4',
              B='A2 E3 A3 C4 | G2 D3 B3 D4 | F2 C3 A3 C4 | D3 A3 D4 F#4',
              ENDC='E2 B2 E3 G3 | A2 E3 A3 C4 | D3 A3 D4 F#4 | G2 D3 B3 D4'),
    'g': dict(bpm=100, chime=76, sharp=False, land='A4:3', pulse=(55.0, 82.4), birds=1, orn=False, low=True,
              T='E5:1 A5:1 G5:1 | E5:2 D5:1 | C5:1 D5:1 E5:1 | A4:3 | C5:1 E5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:1 C5:1 B4:1 | A4:2.5 r:.5',
              T2='A5:1 G5:1 E5:1 | D5:2 E5:1 | F5:1 E5:1 D5:1 | E5:3 | A4:1 C5:1 E5:1 | D5:1 C5:1 B4:1 | C5:1 B4:1 G#4:1 | A4:2.5 r:.5',
              BR='E5:1 r:2 | D5:1 r:2 | C5:1 B4:1 A4:1 | r:3', END='E5:1 A5:1 G5:1 | E5:2 D5:1 | A4:3',
              I='A2 E3 A3 C4 | F2 C3 A3 C4 | A2 E3 A3 C4 | E2 B2 G#3 D4',
              A='A2 E3 A3 C4 | C3 G3 C4 E4 | A2 E3 A3 C4 | F2 C3 A3 C4 | C3 G3 C4 E4 | D3 A3 D4 F4 | E2 B2 G#3 D4 | A2 E3 A3 C4',
              A2='A2 E3 A3 C4 | G2 D3 B3 D4 | D3 A3 D4 F4 | E2 B2 E3 G3 | A2 E3 A3 C4 | G2 D3 B3 D4 | E2 B2 G#3 D4 | A2 E3 A3 C4',
              B='A2 E3 A3 C4 | G2 D3 B3 D4 | F2 C3 A3 C4 | E2 B2 G#3 D4',
              ENDC='A2 E3 A3 C4 | C3 G3 C4 E4 | E2 B2 G#3 D4 | A2 E3 A3 C4'),
    # ---- Town 1, three 1-minute samples (owner, Dec 19 02:26: crossroads passed, "next area, 3 1 minute samples"). The safe place:
    # warmer than the crossroads, homey (his Dec 15 mood), plain and low like the crossroads (no fancy turns), its own notes.
    'ta': dict(name='town', bpm=96, chime=79, sharp=False, land='G4:3', pulse=(98.0, 82.4), birds=1, orn=False, low=True, # Hearthside
              T='G4:1 B4:1 D5:1 | C5:2 B4:1 | A4:1 B4:1 C5:1 | D5:3 | E5:1 D5:1 B4:1 | C5:1.5 B4:.5 A4:1 | B4:1 A4:1 F#4:1 | G4:2.5 r:.5',
              T2='D5:1 E5:1 G5:1 | F#5:2 E5:1 | D5:1 C5:1 B4:1 | A4:3 | B4:1 C5:1 D5:1 | E5:1.5 D5:.5 C5:1 | B4:1 A4:1 F#4:1 | G4:2.5 r:.5',
              BR='B4:1 r:2 | C5:1 r:2 | D5:1 C5:1 A4:1 | r:3', END='G4:1 B4:1 D5:1 | C5:1 A4:1 F#4:1 | G4:3',
              I='G2 D3 B3 D4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4',
              A='G2 D3 B3 D4 | C3 G3 C4 E4 | A2 E3 A3 C4 | D3 A3 D4 F#4 | E2 B2 E3 G3 | C3 G3 C4 E4 | D3 A3 C4 F#4 | G2 D3 B3 D4',
              A2='G2 D3 B3 D4 | D3 A3 D4 F#4 | G2 D3 B3 D4 | D3 A3 D4 F#4 | G2 D3 B3 D4 | C3 G3 C4 E4 | D3 A3 C4 F#4 | G2 D3 B3 D4',
              B='E2 B2 E3 G3 | A2 E3 A3 C4 | C3 G3 C4 E4 | D3 A3 D4 F#4',
              ENDC='G2 D3 B3 D4 | C3 G3 C4 E4 | D3 A3 D4 F#4 | G2 D3 B3 D4'),
    'tb': dict(name='town', bpm=112, chime=74, sharp=False, land='D5:3', pulse=(73.4, 98.0), birds=1, orn=False, low=True, # Market
              T='A4:1 D5:1 F#5:1 | E5:1 D5:1 C5:1 | D5:2 A4:1 | B4:3 | G4:1 B4:1 D5:1 | C5:1.5 B4:.5 A4:1 | B4:1 C5:1 E5:1 | D5:2.5 r:.5',
              T2='F#5:1 E5:1 D5:1 | C5:2 E5:1 | D5:1 B4:1 G4:1 | A4:3 | B4:1 D5:1 G5:1 | F#5:1.5 E5:.5 D5:1 | C5:1 B4:1 A4:1 | D5:2.5 r:.5',
              BR='D5:.5 E5:.5 F#5:1 r:1 | C5:.5 D5:.5 E5:1 r:1 | B4:.5 C5:.5 D5:1 r:1 | A4:3', END='A4:1 D5:1 F#5:1 | E5:1 C5:1 A4:1 | D5:3',
              I='D3 A3 D4 F#4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4',
              A='D3 A3 D4 F#4 | C3 G3 C4 E4 | D3 A3 D4 F#4 | G2 D3 B3 D4 | G2 D3 B3 D4 | A2 E3 A3 C4 | C3 G3 C4 E4 | D3 A3 D4 F#4',
              A2='D3 A3 D4 F#4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4 | G2 D3 B3 D4 | D3 A3 D4 F#4 | A2 E3 A3 C4 | D3 A3 D4 F#4',
              B='D3 A3 D4 F#4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4',
              ENDC='D3 A3 D4 F#4 | C3 G3 C4 E4 | A2 E3 A3 C4 | D3 A3 D4 F#4'),
    'tc': dict(name='town', bpm=100, chime=77, sharp=False, land='F4:3', pulse=(87.3, 73.4), birds=0, orn=False, low=True, # Lantern dusk
              T='A4:1 C5:1 F5:1 | E5:2 C5:1 | D5:1 E5:1 F5:1 | C5:3 | D5:1 F5:1 Bb5:1 | A5:1.5 G5:.5 F5:1 | G5:1 E5:1 C5:1 | F5:2.5 r:.5',
              T2='C5:1 D5:1 F5:1 | A5:2 G5:1 | F5:1 D5:1 Bb4:1 | C5:3 | A4:1 C5:1 F5:1 | G5:1.5 F5:.5 E5:1 | D5:1 C5:1 E5:1 | F5:2.5 r:.5',
              BR='A4:1 r:2 | G4:1 r:2 | F4:1 E4:1 D4:1 | r:3', END='A4:1 C5:1 F5:1 | E5:1 D5:1 G4:1 | F4:3',
              I='F2 C3 A3 C4 | D3 A3 D4 F4 | Bb2 F3 D4 F4 | C3 G3 Bb3 E4',
              A='F2 C3 A3 C4 | C3 G3 C4 E4 | D3 A3 D4 F4 | A2 E3 A3 C4 | Bb2 F3 D4 F4 | F2 C3 A3 C4 | C3 G3 C4 E4 | F2 C3 A3 C4',
              A2='F2 C3 A3 C4 | D3 A3 D4 F4 | Bb2 F3 D4 F4 | A2 E3 A3 C4 | F2 C3 A3 C4 | C3 G3 C4 E4 | C3 G3 Bb3 E4 | F2 C3 A3 C4',
              B='D3 A3 D4 F4 | A2 E3 A3 C4 | Bb2 F3 D4 F4 | C3 G3 Bb3 E4',
              ENDC='F2 C3 A3 C4 | C3 G3 C4 E4 | C3 G3 Bb3 E4 | F2 C3 A3 C4'),
    # ---- The rat tunnel, three 1-minute samples (owner, Dec 19 16:25: town in, "move to the next one"). Under the crossroads, Gnawbone's
    # den: a step down from the road, dank and noticed on the way in, but not the graveyard's dread; plain and low, no birds, own notes.
    'ua': dict(name='tunnel', bpm=92, chime=64, sharp=False, land='E4:3', pulse=(82.4, 61.7), birds=0, orn=False, low=True, # Drip
              T='B4:1 E5:1 G5:1 | F#5:2 E5:1 | D5:1 E5:1 F#5:1 | B4:3 | C5:1 E5:1 A5:1 | G5:1.5 F#5:.5 E5:1 | F#5:1 D#5:1 B4:1 | E5:2.5 r:.5',
              T2='G5:1 F#5:1 E5:1 | D5:2 B4:1 | C5:1 D5:1 E5:1 | A4:3 | B4:1 C5:1 D5:1 | E5:1.5 D5:.5 C5:1 | B4:1 A4:1 F#4:1 | E4:2.5 r:.5',
              BR='E5:1 r:2 | D#5:1 r:2 | E5:1 G5:1 C5:1 | r:3', END='B4:1 E5:1 G5:1 | F#5:1 D#5:1 B4:1 | E5:3',
              I='E2 B2 E3 G3 | C3 G3 C4 E4 | A2 E3 A3 C4 | B2 F#3 D#4 F#4',
              A='E2 B2 E3 G3 | B2 F#3 B3 D4 | D3 A3 D4 F#4 | E2 B2 E3 G3 | A2 E3 A3 C4 | E2 B2 E3 G3 | B2 F#3 D#4 F#4 | E2 B2 E3 G3',
              A2='E2 B2 E3 G3 | G2 D3 B3 D4 | C3 G3 C4 E4 | A2 E3 A3 C4 | G2 D3 B3 D4 | C3 G3 C4 E4 | B2 F#3 D#4 A4 | E2 B2 E3 G3',
              B='E2 B2 E3 G3 | B2 F#3 D#4 F#4 | C3 G3 C4 E4 | B2 F#3 D#4 A4',
              ENDC='E2 B2 E3 G3 | B2 F#3 D#4 A4 | E2 B2 E3 G3 | E2 B2 E3 G3'),
    'ub': dict(name='tunnel', bpm=120, chime=71, sharp=False, land='B4:3', pulse=(61.7, 92.5), birds=0, orn=False, low=True, # Scurry
              T='F#5:.5 E5:.5 D5:1 B4:1 | C#5:.5 D5:.5 E5:2 | D5:.5 C#5:.5 B4:1 F#4:1 | B4:3 | G5:.5 F#5:.5 E5:1 B4:1 | F#5:.5 E5:.5 D5:2 | E5:.5 D5:.5 C#5:1 A#4:1 | B4:2.5 r:.5',
              T2='D5:.5 E5:.5 F#5:1 A5:1 | G5:.5 F#5:.5 E5:2 | C#5:.5 D5:.5 E5:1 G5:1 | F#5:3 | B4:.5 C#5:.5 D5:1 F#5:1 | E5:.5 D5:.5 C#5:2 | D5:.5 C#5:.5 B4:1 A#4:1 | B4:2.5 r:.5',
              BR='B4:.5 D5:.5 F#5:.5 r:1.5 | A#4:.5 C#5:.5 F#5:.5 r:1.5 | B4:.5 D5:.5 G5:.5 r:1.5 | F#5:3', END='F#5:.5 E5:.5 D5:1 B4:1 | C#5:1 A#4:1 F#4:1 | B4:3',
              I='B2 F#3 B3 D4 | G2 D3 B3 D4 | E2 B2 E3 G3 | F#2 C#3 A#3 E4',
              A='B2 F#3 B3 D4 | A2 E3 A3 C#4 | B2 F#3 B3 D4 | B2 F#3 B3 D4 | E2 B2 E3 G3 | B2 F#3 B3 D4 | F#2 C#3 A#3 E4 | B2 F#3 B3 D4',
              A2='D3 A3 D4 F#4 | A2 E3 A3 C#4 | A2 E3 G3 C#4 | B2 F#3 B3 D4 | B2 F#3 B3 D4 | F#2 C#3 A#3 E4 | F#2 C#3 A#3 E4 | B2 F#3 B3 D4',
              B='B2 F#3 B3 D4 | F#2 C#3 A#3 E4 | G2 D3 B3 D4 | F#2 C#3 A#3 E4',
              ENDC='B2 F#3 B3 D4 | F#2 C#3 A#3 E4 | B2 F#3 B3 D4 | B2 F#3 B3 D4'),
    'uc': dict(name='tunnel', bpm=104, chime=60, sharp=False, land='C5:3', pulse=(65.4, 49.0), birds=0, orn=False, low=True, # Deep lantern
              T='G4:1 C5:1 Eb5:1 | D5:2 C5:1 | Bb4:1 C5:1 D5:1 | G4:3 | Ab4:1 C5:1 F5:1 | Eb5:1.5 D5:.5 C5:1 | D5:1 B4:1 G4:1 | C5:2.5 r:.5',
              T2='Eb5:1 F5:1 G5:1 | Ab5:2 G5:1 | F5:1 Eb5:1 D5:1 | Eb5:3 | C5:1 D5:1 Eb5:1 | F5:1.5 Eb5:.5 D5:1 | G5:1 D5:1 B4:1 | C5:2.5 r:.5',
              BR='G4:1 r:2 | Ab4:1 r:2 | G4:1 F4:1 D4:1 | r:3', END='G4:1 C5:1 Eb5:1 | D5:1 B4:1 G4:1 | C5:3',
              I='C3 G3 C4 Eb4 | Ab2 Eb3 Ab3 C4 | F2 C3 F3 Ab3 | G2 D3 G3 B3',
              A='C3 G3 C4 Eb4 | G2 D3 G3 B3 | Bb2 F3 Bb3 D4 | C3 G3 C4 Eb4 | F2 C3 F3 Ab3 | C3 G3 C4 Eb4 | G2 D3 G3 B3 | C3 G3 C4 Eb4',
              A2='C3 G3 C4 Eb4 | F2 C3 F3 Ab3 | Bb2 F3 Bb3 D4 | Eb3 Bb3 Eb4 G4 | Ab2 Eb3 Ab3 C4 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | C3 G3 C4 Eb4',
              B='C3 G3 C4 Eb4 | F2 C3 F3 Ab3 | G2 D3 G3 B3 | G2 D3 G3 B3',
              ENDC='C3 G3 C4 Eb4 | G2 D3 G3 B3 | C3 G3 C4 Eb4 | C3 G3 C4 Eb4'),
    # ---- Wolfwood, three 1-minute samples, the first with no waltz (owner, Dec 19 22:28: "getting sick of the waltz", "starting to feel
    # a little bit samey": keep the vibe, change the chords and the beat). Four beats a bar, each its own groove and its own chord moves.
    'wa': dict(name='wolfwood', beats=4, groove='walk', bpm=100, chime=62, sharp=False, land='D5:4', pulse=(73.4, 98.0), birds=0, orn=False, low=True, # Pine walk: D with the raised sixth (B natural over G)
              T='D5:1 F5:1 A5:1.5 G5:.5 | B4:1 D5:1 G5:2 | F5:1 E5:.5 D5:.5 A4:2 | G4:1 C5:1 E5:2 | F5:1 D5:1 Bb4:1.5 C5:.5 | E5:1 G5:1 C5:2 | D5:1 B4:1 G4:1 A4:1 | D5:3 r:1',
              T2='D5:1 F5:1 Bb5:2 | A5:.5 G5:.5 E5:1 C5:2 | D5:1 F5:1 A5:2 | G5:.5 E5:.5 C5:1 A4:2 | B4:1 D5:1 G5:1.5 F5:.5 | F5:2 D5:2 | E5:1 C5:1 G4:1 E5:1 | D5:3 r:1',
              BR='A5:1 r:3 | B5:1 r:1 G5:1 r:1 | F5:1 r:3 | E5:2 G5:2', END='D5:1 F5:1 A5:1.5 G5:.5 | B4:1 D5:1 G5:2 | C5:1 E5:1 G4:2 | D5:4',
              I='D3 A3 D4 F4 | G2 D3 B3 D4 | D3 A3 D4 F4 | C3 G3 C4 E4',
              A='D3 A3 D4 F4 | G2 D3 B3 D4 | D3 A3 D4 F4 | C3 G3 C4 E4 | Bb2 F3 Bb3 D4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F4',
              A2='Bb2 F3 Bb3 D4 | C3 G3 C4 E4 | D3 A3 D4 F4 | A2 E3 A3 C4 | G2 D3 B3 D4 | Bb2 F3 Bb3 D4 | C3 G3 C4 E4 | D3 A3 D4 F4',
              B='D3 A3 D4 F4 | G2 D3 B3 D4 | Bb2 F3 Bb3 D4 | C3 G3 C4 E4',
              ENDC='D3 A3 D4 F4 | G2 D3 B3 D4 | C3 G3 C4 E4 | D3 A3 D4 F4'),
    'wb': dict(name='wolfwood', beats=4, groove='drive', bpm=112, chime=64, sharp=False, land='E5:4', pulse=(82.4, 65.4), birds=0, orn=False, low=True, # On the trail: E minor, the four-chord loop with no pull home
              T='B4:.5 E5:.5 G5:1 F#5:.5 E5:.5 B4:1 | C5:.5 E5:.5 G5:1 E5:2 | D5:.5 G5:.5 B5:1 A5:.5 G5:.5 D5:1 | F#5:2 A5:1 F#5:1 | G5:1 F#5:.5 E5:.5 B4:2 | E5:1 G5:1 C5:2 | A4:.5 C5:.5 E5:1 D5:1 C5:1 | B4:3 r:1',
              T2='E5:1 G5:1 C6:2 | B5:1 A5:.5 G5:.5 D5:2 | F#5:1 A5:1 D5:2 | E5:1 G5:.5 F#5:.5 E5:2 | G5:1 E5:1 C5:2 | D5:1 F#5:1 A5:2 | F#5:1 D5:1 B4:2 | E5:3 r:1',
              BR='E5:.5 G5:.5 B5:1 r:2 | E5:.5 G5:.5 C6:1 r:2 | D5:.5 G5:.5 B5:1 r:2 | D5:.5 F#5:.5 A5:2 r:1',
              END='B4:.5 E5:.5 G5:1 F#5:.5 E5:.5 B4:1 | C5:.5 E5:.5 G5:1 E5:2 | D5:1 F#5:1 A5:2 | E5:4',
              I='E2 B2 E3 G3 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4',
              A='E2 B2 E3 G3 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4 | E2 B2 E3 G3 | C3 G3 C4 E4 | A2 E3 A3 C4 | B2 F#3 B3 D4',
              A2='C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4 | E2 B2 E3 G3 | C3 G3 C4 E4 | D3 A3 D4 F#4 | B2 F#3 B3 D4 | E2 B2 E3 G3',
              B='E2 B2 E3 G3 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4',
              ENDC='E2 B2 E3 G3 | C3 G3 C4 E4 | D3 A3 D4 F#4 | E2 B2 E3 G3'),
    'wc': dict(name='wolfwood', beats=4, groove='half', bpm=88, chime=69, sharp=False, land='A4:4', pulse=(55.0, 58.3), birds=0, orn=False, low=True, # The hollow: A minor leaning on the B-flat just above it, half-time
              T='A4:1 C5:1 E5:2 | F5:1 D5:1 Bb4:2 | C5:1 E5:1 A5:1.5 G5:.5 | B4:2 D5:2 | C5:1 F5:1 A5:2 | Bb5:1 A5:.5 F5:.5 D5:2 | D5:1 B4:1 G4:1 A4:1 | A4:3 r:1',
              T2='A5:1 G5:.5 F5:.5 C5:2 | D5:1 G5:1 B5:2 | A5:1 E5:1 C5:2 | D5:1 F5:1 Bb5:2 | A5:1 F5:1 D5:2 | F5:1 D5:1 Bb4:2 | B4:1 D5:1 G5:1 F5:1 | E5:3 r:1',
              BR='E5:2 r:2 | F5:2 r:2 | E5:1 C5:1 A4:2 | Bb4:2 D5:2', END='A4:1 C5:1 E5:2 | F5:1 D5:1 Bb4:2 | B4:2 D5:2 | A4:4',
              I='A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | A2 E3 A3 C4 | G2 D3 G3 B3',
              A='A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | A2 E3 A3 C4 | G2 D3 G3 B3 | F2 C3 F3 A3 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | A2 E3 A3 C4',
              A2='F2 C3 F3 A3 | G2 D3 G3 B3 | A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | D3 A3 D4 F4 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | A2 E3 A3 C4',
              B='A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | A2 E3 A3 C4 | Bb2 F3 Bb3 D4',
              ENDC='A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | A2 E3 A3 C4'),
}

def take(k):
    o = TAKES[k]; sh = (lambda s: s.replace('F5', 'F#5').replace('F4', 'F#4')) if o['sharp'] else (lambda s: s)
    full.BEATS = o.get('beats', 3); full.GROOVE = o.get('groove', 'waltz') # 4 beats from Wolfwood on
    full.spb = 60 / o['bpm']; full.bar = bar = full.BEATS * full.spb; spb = full.spb
    full.M = M = Mix(120); marks = {'breaks': [], 'pulse': o['pulse']}; P = full.P
    I, A, A2, B = (bars(o[x]) for x in ('I', 'A', 'A2', 'B'))
    TT, TT2, BRK = o.get('T', T), o.get('T2', T2), o.get('BR', THREAD)
    OR = o.get('orn', True); UP = 24 if o.get('low') else 12; HG = -12 if o.get('low') else 12
    def birds(t0, n): # two or three quick high celesta notes falling, like a bird in the trees; soft, panned wide
        for k in range(n):
            tt = t0 + k * 2.3 * bar + (k % 2) * spb; hi = (98, 95, 93)[k % 3]
            for j, m in enumerate((hi, hi - 3, hi - 5)[:2 + k % 2]): M.play(tt + j * .09, P['arp2'], m - 12, .12, .09, (-.7, .7)[k % 2], .5)
    t = .3
    # intro, 4 bars: running notes, a low pluck, one chime
    full.arp(t, I, P['arp'], .3, .3, UP)
    if o.get('birds'): birds(t + bar, 1 if o['birds'] == 1 else 2)
    for i, c in enumerate(full.nums(I)): M.play(t + i * bar, P['bass'], c[0] - (12 if c[0] >= 45 else 0), spb, .35 * bank.BASSV, -.15, .3)
    M.play(t, P['bell'], o['chime'], 3, .15, -.4, .6); full.fill(t + 3 * bar); t += 4 * bar
    # the tune on the music box, the band under it
    full.lead(t, sh(TT), P['lead'], .6, .1, orn=OR); full.oompah(t, A, drum=.22, back=0); t += 8 * bar
    # the tune's second half-answer, glass voice under it, celesta running, the choir in
    full.lead(t, sh(TT2), P['lead'], .56, .1, orn=OR); full.third(t, sh(TT2), P['third'], .22, -.2, A2); full.oompah(t, A2, .38, .14, .24)
    full.arp(t, A2, P['arp2'], .15, -.45, UP); full.pad(t, A2, .035); full.fill(t + 7 * bar); t += 8 * bar
    # a short breath: the town's four notes whistled on the celesta over plucked chords, no drum
    b0 = t
    for i, c in enumerate(full.nums(B)): M.play(t + i * bar, P['bass'], c[0] - (12 if c[0] >= 45 else 0), spb, .33 * bank.BASSV, -.15, .3); M.play(t + i * bar + spb, P['chord'], c[2], spb * .7, .1, .3, .35)
    full.lead(t, BRK, P['arp2'], .5, -.1, orn=False)
    if o.get('birds'): birds(t + spb, 1 if o['birds'] == 1 else 2)
    marks['breaks'].append((b0, t + 4 * bar)); t += 4 * bar
    # home: the tune once more, fuller, the glass an octave up softly, knock on 1 and 3
    full.lead(t, sh(TT), P['lead'], .6, -.1, orn=OR); full.lead(t, sh(TT), P['home'], .22, .2, HG, orn=False); full.oompah(t, A, .4, .15, .26)
    full.arp(t, A, P['arp'], .18, .45, UP); full.pad(t, A, .03); t += 8 * bar
    # ending: the opening phrase, landing home
    full.lead(t, sh(o.get('END', 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | ' + o['land'])), P['lead'], .5); full.oompah(t, bars(o.get('ENDC', o['I'].rsplit('|', 1)[0] + '| ' + o['A2'].split('|')[-1])), .32, .12)
    M.play(t + 3 * bar, P['bell'], o['chime'], 3, .14, -.4, .6); t += 4 * bar
    n = int((t + 3) * bank.SR); M.dry, M.wet, M.n = M.dry[:, :n], M.wet[:, :n], n
    x = M.done(2.2 * bank.ROOM); x = produce(x, marks, bar, .3, round(t / bar + 2)); x = level(x)
    save(x, f"{OUT}/{o.get('name', 'crossroads')}-1min-{k}.mp3", bank.LUFS); print(k, round(x.shape[1] / 44100, 1), 's')

if __name__ == '__main__':
    for k in sys.argv[1:] or 'abc': take(k)
