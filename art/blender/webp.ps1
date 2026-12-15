$ff=python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"
foreach($f in Get-ChildItem '.qa/sahne/render/*.png'){
 $k=$f.BaseName.Split('_')[-1]
 $vf=switch($k){
 'ufuk' {'scale=2304:1296'}
 'zemin' {'crop=2688:384:0:1128'}
 'on' {'crop=2688:768:0:744'}
 'vadi' {'crop=2688:1152:0:360'}
 default {'format=rgba'}
 }
 $q=if($k -eq 'ufuk'){86}else{90}
 & $ff -y -loglevel error -i $f.FullName -vf $vf -c:v libwebp -compression_level 5 -quality $q ("img/sahne/"+$f.BaseName+".webp")
 if($LASTEXITCODE -ne 0){exit 1}
}