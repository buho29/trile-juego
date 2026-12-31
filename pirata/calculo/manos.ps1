# Resuelve los agarres: coger el vaso y cerrar la mano con la bola (con la misma muñeca), manos en la mesa y el paso intermedio.
# Tarda unos minutos y cambia algo cada vez: por eso el resultado va guardado en r/. Después hay que mirar r/h_*.jpg y repasar los caminos (caminos.ps1)
param([int]$comienzos=24,[int]$vueltas=350)
. "$PSScriptRoot\entorno.ps1"
$j=foreach($l in 'Right','Left'){Start-Job{param($p,$d,$l,$c,$v)$env:PYTHONUTF8='1';Set-Location $d;& $p conjunto.py $l $c $v}-ArgumentList $py,$PSScriptRoot,$l,$comienzos,$vueltas};$j|Wait-Job|Receive-Job;$j|Remove-Job -Force
& $py mesa.py
# La derecha enseñaba la bola entre el anular y el meñique. miradas_Right.json lo saca pruebas/miradas.mjs del juego
Remove-Item r\conj_Right_0.json -ErrorAction SilentlyContinue;& $py tapa.py Right 420 16 170
& $py mesa_puno.py;& $py recoge.py
& $py utileria.py
foreach($n in 'cj_Right','cj_Left','pm','ta_Right'){& "$PSScriptRoot\v.ps1" $n 4}
