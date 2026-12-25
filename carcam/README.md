# BMW-CAM films

With BMW-CAM fitted, a pick-up plays one of nine films from the back seat. The
nine that come with the game are jokes drawn by `tools/carcam.py`.

To play your own film instead of joke N (1 to 9), put its frames in
`carcam/film-N/` and generate the game again:

- **Frames:** PNG files, played in name order (`01.png`, `02.png`, ...). At most
  48. However many there are, they are spread over the film's four seconds.
- **Size:** 260 x 200, or the same shape larger. The whole picture is the
  camera's window. The original's sprite 1295 has its origin at the middle.
- **See-through parts** show the car behind: the rear window and the seats, in
  the fabric the player bought. Films 1 to 8 play behind the front seats and
  film 9 in front of them, as in the original.
- **Caption:** the text in `caption.txt`, if there is one, goes beside `[rec]`.
  Two lines of about 26 letters fit.
