# Sound

`tools/swf_sounds.py` cuts the original's own sounds from the SWF into
`assets/generated/audio/`, and the scripts start them where the original did.
Everything in the SWF is MP3. Event sounds are decoded and trimmed to the exact
samples Flash played (`SeekSamples` and the sample count), because an MP3 has
silence in front that would leave a gap in every loop. The two streamed tracks
stay MP3.

| clip | SWF | started by | here |
|---|---|---|---|
| `music-title` | 60 | root 20; clip 606 on the map and level-complete frames | title, map |
| `welcome` | main timeline stream, frames 20-192 | plays along | title |
| `arrival` | 179, with the fade its `StartSound` carries | root 756 | "Bhaias Verksted" |
| `music-garage` | 221 | root 721 looped; root 523 once | workshop, GAME OVER |
| `register` | 394 | 425, when `oldMoney > penge` | every purchase and repair |
| `horn-1/2/3` | 887, 888, 889 | 890 (BÅT-HORN), 1328 (H) | opening BÅT-HORN, buying one, H |
| `drive-away` | 875 stream, frames 2-51 | JA! on the KJØR! dialog | the same |
| `music-drive` | 1329 | 1330 at root 806 | the drive |
| `greeting`, `cousin` | 1131, 1079 | 1133 frame 2, 1081 frames 15 and 44 | Z |
| `pick-up`, `girl-in`, `girl-no` | 1324, 1135, 1148 | 1325 frame 2, 1149 | X |
| `gold`, `condom` | 1305, 974 | 1306/1308 frame 2, 975 frame 2 | picking one up |
| `burnout` | 971 | 972 frame 15 | B |
| `crash` | 1158 | 1159, the cars' `boom` frames, 1311 | mopeds, cars, the end |
| `splat` | 1006, with its envelope | 1007 frame 2 | cousin, girl, pedestrian |

- **The woofer is audible.** Clip 1330 plays the drive's music under a 57%
  envelope until a woofer is fitted, and in full after that.
- `stopAllSounds` runs on START, on the way to the map, into a drive and out of
  one; `Audio.stop_all()` is called at the same places.
- **In a browser the title is silent until it is touched**, as every page is.
  The first touch starts the welcome over, so it is heard from the top.
- Not used, because nothing reachable plays them: 449 (an instructions page
  animation the title does not play) and 741 (the Danish bimmerkort page).
