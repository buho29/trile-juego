# Empaqueta el pirata y le hace fotos dentro del juego: foto.ps1 pruebas/g_rostro.js nombre columnas -> r/h_<nombre>.jpg
param([string]$g,[string]$n,[int]$c=3,[int]$p=9530)
. "$PSScriptRoot\entorno.ps1"
node ..\..\juego\empaquetar.js|Out-Null;node pruebas/lanza.mjs pirata medio pruebas/fotos.mjs . $p $n $g;& $py hoja.py "h_$n" $c $n
