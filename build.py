"""Build pietfleur.png (1 px/codel) and pietfleur_art.png (6 px/codel) using pietlib."""

from __future__ import annotations

from pathlib import Path

from pietlib import (
    Widget,
    add,
    decorate_mondrian,
    dup,
    emit_char,
    emit_from_alphabet,
    emit_hex_from_entropy,
    emit_newline,
    emit_str,
    finalize_program,
    lookup_char,
    out_char,
    out_num,
    over,
    pop,
    push_const,
    read_num,
    repeat_loop,
    roll,
    seq,
    split_entropy,
    swap,
    switch_case,
    wrap_widgets,
    write_png,
)

# Soft phonology from tcsenpai/keyfleur
SOFT_CONS = "flmnrschv"
VOWELS = "aeiouy"


def emit_syllable(uppercase: bool = False) -> Widget:
    """Stack: [..., r] -> [..., r // 54], emitting one consonant + vowel syllable."""
    return seq(
        split_entropy(len(SOFT_CONS)),
        emit_from_alphabet(SOFT_CONS, uppercase=uppercase),
        split_entropy(len(VOWELS)),
        emit_from_alphabet(VOWELS, uppercase=False),
    )


def emit_and_stash_char(alphabet: str, uppercase: bool = False) -> Widget:
    """Stack: [..., r] -> [..., ch, r // len(alphabet)], printing `ch` and stashing it below `r`."""
    return seq(
        split_entropy(len(alphabet)),
        lookup_char(alphabet, uppercase=uppercase),
        dup(),
        out_char(),
        swap(),
    )


def emit_and_stash_syllable(uppercase: bool = False) -> Widget:
    """Stack: [..., r] -> [..., c, v, r // 54], printing syllable and stashing both chars below `r`."""
    return seq(
        emit_and_stash_char(SOFT_CONS, uppercase=uppercase),
        emit_and_stash_char(VOWELS, uppercase=False),
    )


def mode_sigil() -> Widget:
    """Mode 1 (sigil): kf_<CapSyl><Syl><Syl>-<NNN>-<CapSyl><Syl>-<xxxx>"""
    return wrap_widgets(
        [
            read_num(),
            read_num(),
            swap(),
            emit_str("kf_"),
            emit_syllable(uppercase=True),
            emit_syllable(),
            emit_syllable(),
            emit_char("-"),
            swap(),
            split_entropy(900),
            push_const(100),
            add(),
            out_num(),
            emit_char("-"),
            swap(),
            emit_syllable(uppercase=True),
            emit_syllable(),
            pop(),
            emit_char("-"),
            emit_hex_from_entropy(4),
            emit_newline(),
        ],
        max_row_width=90,
    )


def mode_quartz() -> Widget:
    """Mode 2 (quartz): kf_<CapSyl><Syl><NN>.<NN><revSyl><revCapSyl>"""
    return wrap_widgets(
        [
            read_num(),
            read_num(),
            split_entropy(90),
            swap(),
            pop(),
            push_const(10),
            add(),
            swap(),
            emit_str("kf_"),
            emit_and_stash_syllable(uppercase=True),
            emit_and_stash_syllable(uppercase=False),
            pop(),
            roll(5, 4),
            dup(),
            out_num(),
            emit_char("."),
            out_num(),
            out_char(),
            out_char(),
            out_char(),
            out_char(),
            emit_newline(),
        ],
        max_row_width=90,
    )


def mode_lace() -> Widget:
    """Mode 3 (lace): kf_<syl><syl><syl>-<rev(syl3)>-<xxxx>"""
    return wrap_widgets(
        [
            read_num(),
            read_num(),
            swap(),
            emit_str("kf_"),
            emit_and_stash_syllable(uppercase=False),
            emit_and_stash_syllable(uppercase=False),
            emit_and_stash_syllable(uppercase=False),
            pop(),
            emit_char("-"),
            out_char(),
            out_char(),
            out_char(),
            out_char(),
            out_char(),
            out_char(),
            emit_char("-"),
            emit_hex_from_entropy(4),
            emit_newline(),
        ],
        max_row_width=90,
    )


def mode_mantra() -> Widget:
    """Mode 4 (mantra): kf_<Word1>-<Word1>-<Word2>-<xxxx>"""
    return wrap_widgets(
        [
            read_num(),
            read_num(),
            swap(),
            emit_str("kf_"),
            emit_and_stash_syllable(uppercase=True),
            emit_and_stash_syllable(uppercase=False),
            roll(5, 1),
            emit_char("-"),
            roll(4, 3), out_char(),
            roll(3, 2), out_char(),
            swap(), out_char(),
            out_char(),
            emit_char("-"),
            emit_syllable(uppercase=True),
            emit_syllable(),
            pop(),
            emit_char("-"),
            emit_hex_from_entropy(4),
            emit_newline(),
        ],
        max_row_width=90,
    )


def build_pietfleur() -> Widget:
    """Build the full pietfleur widget."""
    per_key = seq(
        over(),
        switch_case(
            [
                (1, mode_sigil()),
                (2, mode_quartz()),
                (3, mode_lace()),
                (4, mode_mantra()),
            ],
            default_w=mode_sigil(),
        ),
    )

    return seq(
        read_num(),
        read_num(),
        repeat_loop(per_key),
        pop(),
    )


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    grid = finalize_program(build_pietfleur())
    art_grid = decorate_mondrian(grid, palette="mondrian", seed=42, color_prob=0.45)

    raw_png = out_dir / "pietfleur.png"
    art_png = out_dir / "pietfleur_art.png"

    write_png(grid, raw_png, codel_size=1)
    write_png(art_grid, art_png, codel_size=6)

    h = len(grid)
    w = len(grid[0])
    print(f"Built {raw_png.name}: {w}x{h} codels (1 px/codel)")
    print(f"Built {art_png.name}: {w * 6}x{h * 6} px (6 px/codel, Mondrian-decorated)")


if __name__ == "__main__":
    main()
