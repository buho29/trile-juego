# Dibuja r/<nombre>_t.json con Blender (en la CPU) y junta las fotos en r/h_<nombre>.jpg: v.ps1 nombre columnas
param([string]$n,[int]$c=3,[int]$tope=100)
. "$PSScriptRoot\entorno.ps1"
Blender visor.py "visor_$n" $tope "$PSScriptRoot\r\$($n)_t.json"|Select-Object -Last 1;& $py hoja.py "h_$n" $c $n
