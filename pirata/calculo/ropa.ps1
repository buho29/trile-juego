# La ropa: del cuerpo generado al tronco, las piernas y las mangas, aligeradas y con sus texturas. Lo que no depende de lo demás va a la vez.  -tronco: solo el tronco, desde la correa
param([switch]$tronco)
. "$PSScriptRoot\entorno.ps1"
$S=$PSScriptRoot
if(-not $tronco){& $py web_cuerpo.py;& $py ropa.py | Select-Object -Last 1;& $py ropa_junta.py}
& $py correa.py
function Alavez([object[]]$q){$j=$q|ForEach-Object{Start-Job{param($S,$g)Set-Location $S;. "$S\entorno.ps1";Invoke-Expression $g} -ArgumentList $S,$_};$j|Wait-Job -Timeout 100|Receive-Job;$j|Remove-Job -Force}
$q='Blender aligera.py al1 80 "$S\r\ro_tronco_l.npz" "$S\r\li_tronco.npz" 26000','Blender aligera.py al2 80 "$S\r\ro_parche4.npz" "$S\r\li_parche.npz" 1600'
if(-not $tronco){$q+='Blender aligera.py al3 80 "$S\r\ro_piernas.npz" "$S\r\li_piernas.npz" 4200;Blender desdobla.py de2 60 "$S\r\li_piernas.npz" "$S\r\ho_piernas.npz" .003;& $py hornea_np.py r/ro_piernas.npz r/ho_piernas.npz r/ho_piernas 1024;& $py colores.py','& $py mangas.py'}
Alavez $q
& $py ropa_reparte.py;& $py cartas.py r/li_ropa.npz r/ca_ropa.npz 160;Blender desdobla_z.py de1 60 "$S\r\ca_ropa.npz" "$S\r\ho_tronco.npz" .0022;& $py viste.py
