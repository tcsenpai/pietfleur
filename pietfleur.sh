#!/usr/bin/env sh
# pietfleur.sh — Feed real OS cryptographic entropy (/dev/urandom) into pietfleur.png
# Usage: ./pietfleur.sh [--mode sigil|quartz|lace|mantra] [--count N] [--engine npiet|native]

set -eu

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
MODE_NAME="sigil"
COUNT=1
ENGINE="auto"

while [ "$#" -gt 0 ]; do
    case "$1" in
        --mode|-m)
            MODE_NAME="$2"
            shift 2
            ;;
        --count|-c)
            COUNT="$2"
            shift 2
            ;;
        --engine|-e)
            ENGINE="$2"
            shift 2
            ;;
        --help|-h)
            echo "Usage: $0 [--mode sigil|quartz|lace|mantra] [--count N] [--engine auto|npiet|native]"
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            exit 1
            ;;
    esac
done

case "$MODE_NAME" in
    sigil|1)  MODE=1 ;;
    quartz|2) MODE=2 ;;
    lace|3)   MODE=3 ;;
    mantra|4) MODE=4 ;;
    *)
        echo "Invalid mode: $MODE_NAME (use sigil, quartz, lace, or mantra)" >&2
        exit 1
        ;;
esac

# Generate 2 * COUNT fresh 30-bit unsigned integers from /dev/urandom (60 bits CSPRNG entropy/key)
NUM_INTS=$((COUNT * 2))
NUM_BYTES=$((NUM_INTS * 4))

gen_input() {
    printf '%s\n%s\n' "$MODE" "$COUNT"
    if [ "$NUM_BYTES" -gt 0 ]; then
        # Read uint32 values from /dev/urandom and mask to 30 bits (< 2^30) so always positive & overflow-free
        od -An -tu4 -N "$NUM_BYTES" /dev/urandom | awk '{ for (i=1; i<=NF; i++) printf "%d\n", ($i % 1073741824) }'
    fi
}

if [ "$ENGINE" = "auto" ]; then
    if [ -x "$SCRIPT_DIR/pietfleur" ]; then
        ENGINE="native"
    else
        ENGINE="npiet"
    fi
fi

case "$ENGINE" in
    npiet)
        gen_input | npiet -q "$SCRIPT_DIR/pietfleur.png"
        ;;
    native)
        if [ ! -x "$SCRIPT_DIR/pietfleur" ]; then
            pietcc "$SCRIPT_DIR/pietfleur.png" -o "$SCRIPT_DIR/pietfleur" >/dev/null
        fi
        gen_input | "$SCRIPT_DIR/pietfleur" | sed -e 's/Enter number: //g' -e '/^Stack /d'
        ;;
    *)
        echo "Invalid engine: $ENGINE (use auto, npiet, or native)" >&2
        exit 1
        ;;
esac
