# Rehace loro.blend desde el modelo tal como salió de Triverse (loro_triverse.glb): lo arregla, lo aligera, le abre los ojos, le pinta la textura y le pone huesos. Tarda unos minutos; lo intermedio queda en trabajo/.
# Con -monta, solo lo último (el catalejo, la percha, los huesos y los materiales), con lo que ya haya en trabajo/. Para llevarlo al juego: ../../completo.py trae loro --exporta
param([switch]$monta)
. "$PSScriptRoot\..\..\calculo\entorno.ps1"; Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force "$PSScriptRoot\trabajo" | Out-Null
function Paso([string]$q){                                # varias órdenes a la vez, separadas por ;. Las que empiezan por b, en Blender
  $j=$q -split ';'|ForEach-Object{$_.Trim()}|ForEach-Object{Start-Job{param($d,$q)
    . "$d\..\..\calculo\entorno.ps1";Set-Location $d;$a=$q -split ' ';$t=Get-Date
    if($a[0] -eq 'b'){$n=($a[1..9]|Where-Object{$_}) -join '_' -replace '[^\w]','_';$r=& "$d\..\..\calculo\bl.ps1" -guion "$d\$($a[1]).py" -log "$d\trabajo\$n.log" -tope 170 @($a[2..9]|Where-Object{$_});if($r[-1] -notmatch '^\[OK\]'){$r|Select-Object -Last 12}}
    else{$r=& $py "$d\$($a[0]).py" @($a[1..9]|Where-Object{$_}) 2>&1;if($LASTEXITCODE){$r|Select-Object -Last 12}}
    '{0,-26} {1,5:N0} s'-f $q,((Get-Date)-$t).TotalSeconds}-ArgumentList $PSScriptRoot,$_}
  $r=$j|Wait-Job|Receive-Job;$j|Remove-Job -Force;$r
  if($r -match '^\[(ERROR|SIN ACABAR)\]|^Traceback'){throw "no ha salido: $q"}}
if(-not $monta){
  Paso 'b lee'
  Paso 'suelda'
  Paso 'ojos;prepara'
  Paso 'b alta;b forma 8600 5200 2200'
  Paso 'b cuencas'
  Paso 'b cartas piel uv 80;pesos'
  Paso 'b pases uv 4096 color;b pases uv 4096 pos;b pases uv 4096 nor varios;b pases uv 4096 P N T'
  Paso 'pinta uv t 2048'
  Paso 'retoca'
}
Paso 'b enseres'
Paso 'b monta'
