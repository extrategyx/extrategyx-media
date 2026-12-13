set -e
V=/home/claude/extrategyx-media/videos
ENC="-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 44100 -ac 2"
still(){ ffmpeg -y -loglevel error -framerate 30 -i $1 -f lavfi -i anullsrc=r=44100:cl=stereo -vf "format=yuv420p,loop=-1:1,trim=duration=$2,fade=in:0:10" -t $2 $ENC $3.tmp.mp4 && mv $3.tmp.mp4 $3; }
still intro.png 4 c0.mp4
i=1
for fn in princesa-001-precio-9900 princesa-003-cafe-mediano princesa-007-menu-sin-signo princesa-016-plato-caro-ancla princesa-017-mermeladas; do
 ffmpeg -y -loglevel error -i p$i.png -i $V/$fn.mp4 -filter_complex "[1:v]scale=608:1080,setsar=1[v];[0:v][v]overlay=656:0,format=yuv420p,fade=in:0:8[o]" -map "[o]" -map 1:a $ENC -shortest c$i.tmp.mp4 && mv c$i.tmp.mp4 c$i.mp4
 i=$((i+1))
done
still outro.png 6 c6.mp4
printf "file c%s.mp4\n" 1 2 3 4 5 > mid.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i mid.txt -c copy mid.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 mid.mp4)
python3 $(dirname $0)/topos.py $D topos.mp4
ffmpeg -y -loglevel error -i mid.mp4 -i topos.mp4 -filter_complex "[0:v][1:v]overlay=1264:0:shortest=1,format=yuv420p[o]" -map "[o]" -map 0:a $ENC mid2.tmp.mp4 && mv mid2.tmp.mp4 mid2.mp4
printf "file %s\n" c0.mp4 mid2.mp4 c6.mp4 > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy recop.tmp.mp4 && mv recop.tmp.mp4 recopilacion-01-psicologia-precios.mp4
for i in 0 1 2 3 4 5 6; do ffprobe -v error -show_entries format=duration -of csv=p=0 c$i.mp4; done
