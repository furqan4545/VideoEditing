#!/bin/bash
# sounds.sh : copy the real recordings into snd/ from the sfx-cloud library (skill sfx-cloud). Put your own files there instead if you like:
# snd/rain.wav  snd/thunder.wav  snd/room.wav  snd/city.wav  snd/car.wav
cd "$(dirname "$0")/.."; mkdir -p snd; C="$HOME/Music/SFX/cloud/sounds"; [ -d "$C" ] || sfx-cloud mount >/dev/null 2>&1 || true
get() { [ -e "snd/$1.wav" ] || cp "$C/$2" "snd/$1.wav" 2>/dev/null || echo "missing snd/$1.wav (the mix leaves it out)"; }
get rain "sonniss-gdc-2026/Jake Fielding - Interior Wind Rain and Storms/RAINInt_Heavy Rain on Window,  Constant _JF_INT Storm.wav" &
get thunder "sonniss-gdc-2024/Bolt - Backyard Rain & Thunder - Suburban Rain Recordings/RAIN_Distant Thunder and Rain Long Thunderstorm C_BOLT_BackyardRain_UsiPro.wav" &
get room "sonniss-gdc-2024/Jake Fielding - Chamber of Shadows - Morgue Room Tones/AMBRoom_Morgue Reception Room Tone, Fan, Movement_JF_Morgue Tones_02.wav" &
get city "sonniss-gdc-2024/InMotionAudio - Manchester Ambience/AMBUrbn_CityAmbience07_InMotionAudio_ManchesterAmbience.wav" &
get car "sonniss-gdc-2024/Dramatic Cat - Audi Q2/VEHCar_Audi Q2 EXTERIOR Pass By Slow Decelerating Then Accelerating MSD_DRCA_AUQ2_MKH8040 MKH30.wav" & wait
