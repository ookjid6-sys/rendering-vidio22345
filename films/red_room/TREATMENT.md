# RED ROOM - Treatment
Style: documentary horror, 3D low-poly, camera-evidence look (REC + timecode, scanlines, grain, static). 106 s, 1080x1920 (YouTube Shorts 9:16), 30 fps. Indonesian narration (red_room.wav, 105.52 s) with burned-in subtitles.

## Arc
Hook (title + static) -> legend (dark room, user seen from behind) -> messages multiply and the screen turns red -> the red room with a chair and a moving camera -> 'WE KNOW YOU ARE WATCHING.' -> the PC freezes -> three knocks -> the door ajar, nobody there -> a figure sits in the chair -> it has his face.

## Shots
| time | shot | note |
|---|---|---|
| 0-3.6 | push into a dead monitor full of static, title RED ROOM | hook |
| 3.6-14.1 | wide from the back corner, slow dolly in | the legend page, a red thumbnail |
| 14.1-25.9 | over the shoulder, normal browsing | first notification at 22.4 |
| 25.9-46.4 | creeping push, message windows multiply | screen floods red 41.6-46.4 |
| 46.4-63.4 | screen fills frame: red room, chair, swaying camera | sway starts 54.5 |
| 63.4-76 | text WE KNOW YOU ARE WATCHING, close-attempts, freeze at 72.84 | |
| 76-88.5 | front shot of his face, three knocks 81.3/82.85/84.4 | he swivels at 85.5 |
| 88.56-92.1 | POV to the door, it creaks open, empty hallway | music gated to near silence 89.3-90.9 |
| 92.1-101.7 | back over the shoulder, a silhouette fades onto the chair | riser + heartbeat accelerating |
| 101.7-105.5 | jump-cut: the face on screen is his face, then smile, hard cut to black | |

## Sound (all synthesized, tools.py)
Computer hum bed (50 Hz + fan), radio static bursts (title, red flood, text, freeze, finale), door knocks, notification pings, mouse clicks, door creak, heartbeat 58->150 bpm, risers, sub-boom hit at 101.7. Dark ambient (D minor b9 pad, sub drone, dissonant shimmer, wind, growl) whose level curve climbs toward the ending; ducked under narration; cut to silence at 105.5.

## Narration
Put the audio at films/red_room/vo/red_room.wav. build.sh repairs the WAV header, tools.py places it at t=0 (timing in timeline.js was measured from the file).
