export LD_LIBRARY_PATH=/opt/bambustudio/bin LC_ALL=C
S(){ o=$1;p=$2;shift 2; mkdir -p /tmp/$o /w/out; cd /tmp/$o; /opt/bambustudio/bin/bambu-studio --load-settings "/w/cfg/makine.json;/w/cfg/$p.json" --load-filaments /w/cfg/petg.json --curr-bed-type "Textured PEI Plate" --arrange 1 --ensure-on-bed --slice 0 --debug 2 --outputdir /w/out --export-3mf $o.3mf "$@" > /w/out/$o.log 2>&1; echo $o $?; }
M=/w/1_DENEME_PETG/model; S deneme standart $M/D1*.stl $M/D2*.stl &
M=/w/2_BAS_PETG/model; S kasnak guclu --clone-objects "2,2,6" $M/T06*.stl $M/T07*.stl $M/F11*.stl &
wait
