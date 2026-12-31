# El cuello y la camisa del busto, puestos sobre la ropa y cosidos a la cabeza; y la ropa, ya con ellos encima, aligerada y pintada. Después de ropa.ps1 y cabeza.ps1
. "$PSScriptRoot\entorno.ps1"
& $py cuello.py separa
Alavez 'Blender aligera.py al1 80 "$S\r\ro_tronco_q.npz" "$S\r\li_tronco.npz" 25500','Blender aligera.py al2 80 "$S\r\ro_parche5.npz" "$S\r\li_parche.npz" 1900','Blender aligera.py al4 80 "$S\r\ro_relleno.npz" "$S\r\li_relleno.npz" 420',"Blender aligera.py al5 80 `"`$S\r\li_cuello0.npz`" `"`$S\r\li_cuello1.npz`" 6750 '0' 4;& `$py cuello.py cose;& `$py cartas.py r/li_cuello.npz r/ca_cuello.npz 90;Blender desdobla_z.py de3 60 `"`$S\r\ca_cuello.npz`" `"`$S\r\ho_cuello.npz`" .004"
& $py ropa_reparte.py;& $py cartas.py r/li_ropa.npz r/ca_ropa.npz 160;Blender desdobla_z.py de1 60 "$S\r\ca_ropa.npz" "$S\r\ho_tronco.npz" .0022
Alavez '& $py viste.py','& $py cuello.py viste','& $py cuello.py une'
