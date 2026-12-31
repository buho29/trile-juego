# La cabeza: sale de los dos bustos de arte/web (el que sonríe y el que ríe), con el ojo y la boca abiertos de verdad. Sin -todo, solo la textura y las piezas
param([switch]$todo)
. "$PSScriptRoot\entorno.ps1"
$S=$PSScriptRoot
if($todo){
  & $py refs.py;& $py web_cabeza.py;& $py web_corta.py;& $py web_zonas.py
  Blender aligera_z.py wz 110 "$S\r\wz_sonrisa.npz" "$S\r\wl_sonrisa.npz" 14000 5600 4600 4400 7000|Select-Object -Last 2
  & $py web_risa.py;& $py web_gestos.py
}
& $py web_reparte.py
& $py cartas.py r/wcab.npz r/wcar.npz 160;Blender desdobla_z.py uvw 100 "$S\r\wcar.npz" "$S\r\uv_wcabeza.npz" .003
Blender aligera.py al_lengua 60 "$S\r\dt_lengua.npz" "$S\r\dl_lengua.npz" 600 '0' 3|Select-Object -First 1
& $py ojo.py;& $py web_piezas.py
