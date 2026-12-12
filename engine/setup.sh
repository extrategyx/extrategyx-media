#!/bin/bash
# Prepara un workspace nuevo para renderizar videos de Princesa.
set -e
cd "$(dirname "$0")"
pip install -q --break-system-packages pillow numpy cairosvg 2>/dev/null || true
F=/usr/share/fonts/truetype/google-fonts
if [ ! -f $F/Poppins-Bold.ttf ]; then sudo mkdir -p $F 2>/dev/null || mkdir -p $F; cp fonts/*.ttf $F/ ; fi
mkdir -p in
which ffmpeg >/dev/null || (apt-get install -y -qq ffmpeg || sudo apt-get install -y -qq ffmpeg)
echo "listo: motor en $(pwd)"
