# Rehace pirata.blend. Con -juego, además, cambia a Barbabola en barbabola_completo.blend (se pierde lo que se le haya cambiado ahí a mano, menos los materiales) y lo lleva al juego. Sin opciones, solo monta lo ya calculado (basta con Blender). Con -datos, repasa antes los pesos del cuello y de la cabeza,
# el esqueleto, los movimientos, las manos y los materiales; con -todo, también el cuerpo de MPFB, los brazos, la ropa, la cabeza y el cuello (unos minutos)
param([switch]$todo,[switch]$datos,[switch]$juego)
. "$PSScriptRoot\entorno.ps1"
if($todo){
  Blender base.py baseB 90 "$PSScriptRoot\r\cfgB.json" baseB;Blender web_lee.py web_lee 100 cuerpo sonrisa risa|Select-Object -Last 1;& $py web_prep.py
  $cabeza=Start-Job{param($S)& "$S\cabeza.ps1" -todo}-ArgumentList $PSScriptRoot      # no depende de lo demás: va a la vez
  & $py mano_datos.py;& $py retarget.py;& $py codos.py;& $py brazo_malla.py;& $py brazos_color.py
  & "$PSScriptRoot\ropa.ps1";$cabeza|Wait-Job -Timeout 300|Receive-Job;$cabeza|Remove-Job -Force
  & "$PSScriptRoot\cuello.ps1"
}elseif($datos){& $py cuello.py une}
if($datos -or $todo){& $py datos.py;& $py piezas.py}
Blender montar.py montar 120 "$PSScriptRoot\r" "$PSScriptRoot\..\pirata.blend"|Select-Object -Last 3
if($juego){Blender ../completo.py completo 120 trae pirata --exporta|Select-Object -Last 3}
