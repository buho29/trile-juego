# La ropa, 1: del cuerpo generado al tronco denso, con la correa entera y sin las puntas de su cuello; las piernas y las mangas, ya acabadas. Sigue cuello.ps1
. "$PSScriptRoot\entorno.ps1"
& $py web_cuerpo.py;& $py ropa.py | Select-Object -Last 1;& $py ropa_junta.py
Alavez '& $py correa.py','Blender aligera.py al3 80 "$S\r\ro_piernas.npz" "$S\r\li_piernas.npz" 4200;Blender desdobla.py de2 60 "$S\r\li_piernas.npz" "$S\r\ho_piernas.npz" .003;& $py hornea_np.py r/ro_piernas.npz r/ho_piernas.npz r/ho_piernas 1024;& $py colores.py','& $py mangas.py'
