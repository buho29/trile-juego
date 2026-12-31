# Afina por dónde van las manos vacías de un vaso a otro (r/forma.json) y cómo recoge la bola la izquierda (r/pesca.json). Luego, rehaz.ps1 -datos
param([int]$segundos=50,[double]$paso=.07,[int]$semilla=1)
. "$PSScriptRoot\entorno.ps1"
node opt/copia.mjs;$env:SIG="$paso";node opt/ronda.mjs ../../juego/assets/pirata.glb $segundos 1 $semilla libre,cruza,mesa,doble 2
