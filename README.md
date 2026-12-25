# Mujaffa Remaster

A modern remaster/reimplementation of the Norwegian Mujaffa game, built as a
standalone [Sindri Engine](https://github.com/vardirhq/sindri2) project.

The project is currently in **parity-first** development: behaviour from the
Norwegian 1.6 SWF is recovered and reproduced before presentation is redesigned.
The original SWF is reference material and must never be copied into exported
builds.

## Graphics

Open **Innstillinger → Grafikk** on the title screen. The game remembers
your choice on this device.

- **Remastret** (default) adds an illustrated workshop, a stock blue BMW
  and a scrolling street in Grønland. The showroom, arrival and other
  districts retain their original environments.
- **Klassisk** uses the original artwork throughout the game.

Both modes share the same controls, purchases and driving rules. Custom paint
and visible upgrades switch the car to its original layered artwork so your
changes stay visible. The illustrated street and workshop remain in place.

## Development model

Keep the two repositories as sibling checkouts:

```text
workspace/
├── sindri2/
└── mujaffa-remaster/
```

Open the project from the Sindri checkout with:

```bash
cd sindri2
cargo run --package sindri-editor -- ../mujaffa-build
```

The project root is defined by `sindri.toml`; the editor discovers
`main.scene.json`, project-local assets, Decay scripts and future Weave styles
from that root.

## What is playable

The whole 2003 game plays from start to end, with its own art and sounds cut
from the SWF:

- the title with Mujaffa's welcome, and the instructions;
- the workshop with all thirteen categories, the showroom, and repairs;
- the route map and all three levels, then GAME OVER or the status screen;
- a highscore list, kept on the player's own device.

In the drive: arrow keys steer, `Z` greets the cousin, `X` picks up the girl, `H`
is the horn and `B` a burn-out. On a phone one finger steers, and taps on the
cousin, the girl or the BMW do the same as `Z`, `X` and `H`; a double tap is `B`.

`docs/drive.md` lists what differs from version 1.6 and what is left out, and
`docs/sound.md` where each sound comes from.

## Building it

The repository holds the source, not the generated game. This makes a playable
project in another folder (Python with `cairosvg` and Pillow, and `ffmpeg`):

```bash
tools/generate_runtime.sh ../mujaffa-build
```

Open that folder in the editor, or export it as the Pages workflow does.

## Engine pin

`.sindri-engine` contains the exact Sindri commit this project was last verified
against. This is deliberately a development pin, not a semver compatibility
promise.

CI checks out that revision independently and verifies that the external project
can still be exported by Sindri without living inside the engine repository.

## Web build

`main` is exported through Sindri and deployed to GitHub Pages. Pull requests
build the same browser payload without deploying it, including a guard that
fails if a `.swf` reference file enters the exported artifact.

## Reference material

`mujaffa_3juni_2003.swf` is currently kept in the repository as parity reference
material while the project is young. It is not an authored Sindri asset and is
explicitly excluded from distributable exports.
