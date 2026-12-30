#!/usr/bin/env bash
# Ali's standard audio settings for a generated / cloned voice (approved 29 Nov 2026, reference:
# downloads/voices/ali-fish-drama3/STANDARD_take3_final_tight.wav, "this is my standard").
#   1. MelBand-Roformer mono de-reverb (anvuew, 913 MB, ~/.local/share/voice-clean; downloads on first use)
#   2. chains/tight.txt: high-pass 70, soft expander (room tail out), body at 120/230 Hz, -2.5 dB at 450 Hz,
#      presence 3.2 kHz, air 11 kHz, de-esser, 3:1 compressor
#   3. one plain gain to -16 LUFS (limiter at -1.5 dBFS), mono 48 kHz
#   --mic (every real mic / camera take, always, since 30 Nov 2026; picked 29 Nov, "B"): no de-reverb (a real mic
#      is already dry), chains/mic_thick.txt instead: gentle expander, +6 dB at 105 Hz and +3 at 180 (thickness),
#      -4.5 at 400 (box), -3 at 900 (honk), -4.5 at 4.5 kHz (thin bite), +2 air shelf, de-esser, 4:1 compressor.
#      Reference: downloads/voices/mic-test-2026-11-29/STANDARD_mic_thick_B.wav. (Matching the Drama 3 standard's
#      tone instead sounded boxy: never copy the generated voice's EQ onto a real mic.)
#   --camera (THE DEFAULT for every video Ali gives: phone / camera takes, IMG_*.MOV; rule 9 Dec 2026, reel 59): the
#      "AI Studio" finish on his real voice = the AI de-reverb (step 1) + chains/tight.txt, the same finish his AI voice
#      gets. Reel 59: --mic left an iPhone room take reading as "a man talking in a room with echo, recorded on a phone"
#      (earshot z 3.2, room tail 2.2 s, noise floor -30 dBFS); --camera gave z 2.5, "clean dry studio voice" 96%,
#      tail 0.87 s, the closest match to his Drama 3 voice. Output is 5 ms late like --mic: shift it back.
# Usage: studio_voice.sh IN OUT [--camera] [--natural] [--no-dereverb] [--mic]
set -euo pipefail
[ $# -ge 2 ] || { echo "usage: $0 IN OUT [--camera] [--natural] [--no-dereverb] [--mic]" >&2; exit 2; }
IN=$1; OUT=$2; shift 2
HERE="$(cd "$(dirname "$0")" && pwd)"; VC="$HOME/.local/share/voice-clean"
CHAIN="$HERE/chains/tight.txt"; DEREVERB=1; MIC=0
for a in "$@"; do case $a in --camera) MIC=0; DEREVERB=1; CHAIN="$HERE/chains/tight.txt";; --natural) CHAIN="$HERE/chains/natural.txt";; --no-dereverb) DEREVERB=0;; --mic) MIC=1; DEREVERB=0; CHAIN="$HERE/chains/mic_thick.txt";; *) echo "unknown $a" >&2; exit 2;; esac; done
[ -x "$VC/.venv/bin/audio-separator" ] || { echo "voice-clean missing: run ./setup.sh" >&2; exit 1; }
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
# Mono first (the de-reverb model is mono-only: a stereo file came out silent), then bring the input to -22.6 LUFS,
# the level the chain was tuned on (the standard's take 3): a quieter real mic file made the expander chop.
CH=$(ffprobe -v error -select_streams a:0 -show_entries stream=channels -of csv=p=0 "$IN")
MIX="-ac 1"
if [ "$CH" = 2 ]; then   # a mic on one channel only (Ali's 29 Nov mic test: right channel silent) -> take the live one
  lv(){ ffmpeg -nostats -hide_banner -i "$IN" -af "pan=mono|c0=c$1,ebur128" -f null - 2>&1 | sed -n '/Summary/,$p' | grep -oE "I: +-?[0-9.]+" | grep -oE "\-?[0-9.]+"; }
  L0=$(lv 0); L1=$(lv 1)
  MIX=$(python3 -c "a,b=$L0,$L1; print('-af pan=mono|c0=c0' if a-b>20 else '-af pan=mono|c0=c1' if b-a>20 else '-ac 1')")
  echo "stereo input: left $L0 / right $L1 LUFS -> $MIX"
fi
ffmpeg -v error -y -i "$IN" $MIX -c:a pcm_s16le "$TMP/mono.wav"
I0=$(ffmpeg -nostats -hide_banner -i "$TMP/mono.wav" -af ebur128 -f null - 2>&1 | sed -n '/Summary/,$p' | grep -oE "I: +-?[0-9.]+" | grep -oE "\-?[0-9.]+")
G0=$(python3 -c "g=-22.6-($I0); print(0 if abs(g)<0.15 else round(g,2))")
if [ "$G0" = 0 ]; then mv "$TMP/mono.wav" "$TMP/in.wav"
else ffmpeg -v error -y -i "$TMP/mono.wav" -af "volume=${G0}dB" -c:a pcm_f32le "$TMP/in.wav"; fi   # float: no clipping, no limiter delay
echo "input $I0 LUFS -> gain $G0 dB to -22.6"
SRC="$TMP/in.wav"
if [ $DEREVERB = 1 ]; then
  "$VC/.venv/bin/audio-separator" "$SRC" -m dereverb_mel_band_roformer_mono_anvuew.ckpt \
    --model_file_dir "$VC/models" --output_dir "$TMP" --output_format WAV >"$TMP/sep.log" 2>&1 \
    || { tail -20 "$TMP/sep.log" >&2; exit 1; }
  SRC=$(ls "$TMP"/*"(noreverb)"*.wav)
fi
ffmpeg -v error -y -i "$SRC" -af "$(cat "$CHAIN")" -ar 48000 -ac 1 "$TMP/chain.wav"
I=$(ffmpeg -nostats -hide_banner -i "$TMP/chain.wav" -af ebur128 -f null - 2>&1 | sed -n '/Summary/,$p' | grep -oE "I: +-?[0-9.]+" | grep -oE "\-?[0-9.]+")
G=$(python3 -c "print(round(-16-($I),2))")
ffmpeg -v error -y -i "$TMP/chain.wav" -af "volume=${G}dB,alimiter=limit=0.84:level=false" "$OUT"
ffmpeg -nostats -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep -E " I:|Peak:" | tr -s ' ' | tr '\n' ' '; echo
"$VC/.venv/bin/python" "$HERE/tail_drop.py" "$OUT"
