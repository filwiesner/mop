# The film and the pictures

What the film about `mop` and the pictures in `docs/images` are made of. `mop` itself doesn't need any of this.

| Folder | What's in it |
|---|---|
| `film/` | The film, written in [Blood](https://github.com/anomalyco/blood) with [Bloodshot](https://github.com/anomalyco/bloodshot). [The storyboard](film/storyboard.md) says what happens when |
| `film/tools/` | Python that makes the humming and the mazes |
| `graphics/` | The pictures: the film's drawing code in Python, writing SVG |
| `fonts/` | [Young Serif](https://github.com/noirblancrouge/YoungSerif) and [IBM Plex Mono](https://github.com/IBM/plex), both under the SIL Open Font License |

Don't add the finished film or other big files: `mop` clones this repository to get the rules, so everyone would download
them.

## Pictures

```sh
uv run media/graphics/make.py                 # all of them
uv run media/graphics/make.py how-it-works    # or only one
```

This needs [uv](https://docs.astral.sh/uv/). `moving` is the GIF. `social-preview.png` stays in `graphics/`, because it has to be
uploaded in the repository's settings on GitHub. Words, positions, alt texts and which words get a marker are in `make.py`.

The paper is part of each picture and has round corners, so one file works on GitHub's light and dark themes.

## Film

```sh
media/film/render.sh mop.mp4
```

This needs a Mac, uv and `ffmpeg`. The first time, it also downloads Bloodshot to `~/.cache/mop-film`. It ends with a check for
flashing, because some people can't watch that.

| To change | Look at |
|---|---|
| Words, when they show, and which are key words | `captions()` in `script.blood`. `WORDS` and `BIG_WORDS` are how big they are |
| Last line | `TAGLINE` in `script.blood` |
| Length of a shot | The constants at the top of `script.blood`. The notes in `tools/voices.py` and the chords in `score.blood` have to move too |
| What the voices hum | `tools/voices.py`. It also writes `tune.blood`, which the mop bobs to, and prints `OFF` for what's not on the beat |
| Chords and wood | `score.blood` |
| Keyboard, thuds, and how loud everything is | `sound.blood` |
| Colours, and how much the lines shiver | `ink.blood` |
| The mop | `creature.blood` |
| Rule and code | `LINES` and `code()` in `main.blood`. The loops in `reach()` count letters, so they have to move too |
| Compose and SwiftUI examples | `examples.blood` |
| The mazes | `maze.blood`, from `tools/maze.py`, and `field.blood`, from `tools/field.py` |
