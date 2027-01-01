# Despliega h/piel, hornea los pases y pinta -> h/uv.npz, h/p_*.npy, h/t*.png
$d='trabajo'; $py="$env:LOCALAPPDATA\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe"; $env:PYTHONUTF8='1'; $env:ALTA='h/alta'; $env:CARPETA='h/'; Set-Location $d
& "$d\bl.ps1" -guion "$d\cartas2.py" -log "$d\h\uv.log" -tope 80 h/piel h/uv 80 | Where-Object { $_ -match 'zonas|ERROR|Error|OK|ACABAR' }
$j = "a h/uv 4096 color","b h/uv 4096 pos","c h/uv 4096 nor varios","e h/uv 4096 P N T" | ForEach-Object { Start-Job { param($d,$s) $env:ALTA='h/alta'; $env:CARPETA='h/'; $a=$s -split ' '; & "$d\bl.ps1" -guion "$d\pases.py" -log "$d\h\pase_$($a[0]).log" -tope 90 @($a[1..($a.Count-1)]) } -ArgumentList $d,$_ }
$j | Wait-Job -Timeout 95 | Receive-Job | Where-Object { $_ -match 'ERROR|Error|OK|ACABAR' }; $j | Remove-Job -Force
& $py pinta.py h/uv h/t 2048
