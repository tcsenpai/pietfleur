# pietfleur

A poetic API key generator inspired by [keyfleur](https://github.com/tcsenpai/keyfleur), compiled into an executable [Piet](https://www.dangermouse.net/esoteric/piet.html) image using [pietlib](https://github.com/tcsenpai/pietlib).

![pietfleur runnable Piet program](pietfleur_art.png)

*Yes, this image is the actual program.*

## Why external entropy

Piet is deterministic and has no clock, syscalls, or RNG. Instead of building a weak PRNG inside Piet, `pietfleur` reads fresh 30-bit unsigned integers from `stdin` (supplied by `/dev/urandom` via `od` in `pietfleur.sh`), giving each generated key 60 bits of OS CSPRNG entropy.

## Modes

| Mode | Name | Example |
| --- | --- | --- |
| `1` | `sigil` | `kf_Fovahu-862-Hynu-44b9` |
| `2` | `quartz` | `kf_Refi41.41ifeR` |
| `3` | `lace` | `kf_suhory-yrohus-dc44` |
| `4` | `mantra` | `kf_Nivu-Nivu-Nufo-18a8` |

All modes use keyfleur's soft syllable set (`flmnrschv` + `aeiouy`). Palindromes in `quartz` and `lace` are built directly on Piet's LIFO stack.

## Usage

You need [`npiet`](https://github.com/gleitz/npiet) (or [`pietcc`](https://github.com/pwang00/pietcc)) installed on your `PATH`.

Run with real OS entropy via the wrapper script:

```bash
./pietfleur.sh --mode sigil --count 3
./pietfleur.sh --mode quartz --count 3
./pietfleur.sh --mode lace --count 3
./pietfleur.sh --mode mantra --count 3
```

Or pipe integers directly into `pietfleur.png` (`<mode>`, `<count>`, then two non-negative 30-bit integers per key, newline-separated):

```bash
printf "1\n1\n123456789\n987654321\n" | npiet -q pietfleur.png
# kf_Fymula-721-Lose-1beb

# The upscaled version runs too:
printf "2\n1\n123456789\n987654321\n" | npiet -q pietfleur_art.png
# kf_Fymu91.91umyF

# Works with pietcc as well:
printf "4\n1\n123456789\n987654321\n" | pietcc -s 1 -i pietfleur.png
# kf_Fymu-Fymu-Lalo-1b86
```

## Rebuilding the PNG

`build.py` pulls [`pietlib`](https://github.com/tcsenpai/pietlib) (`v0.4.0`) and regenerates both `pietfleur.png` (1 px/codel, fused linear strips) and `pietfleur_art.png` (6 px/codel, dead zones decorated with `pietlib.art.decorate_mondrian`):

```bash
uv run python build.py
```

Run tests:

```bash
uv run python -m unittest discover -s tests -v
```

## License

MIT
