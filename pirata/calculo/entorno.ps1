# Lo único que depende del equipo: el Python con numpy, scipy y torch (aquí, el de ComfyUI) y cómo se abre Blender
$py="$env:LOCALAPPDATA\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe"
$blender="$env:LOCALAPPDATA\Microsoft\WindowsApps\blender-launcher.exe"
$env:PYTHONUTF8='1'
function Blender([string]$guion,[string]$log,[int]$tope){& "$PSScriptRoot\bl.ps1" -guion "$PSScriptRoot\$guion" -log "$PSScriptRoot\r\$log.log" -tope $tope @args}
$S=$PSScriptRoot
# Varias órdenes a la vez, cada una en su proceso; espera a que acaben todas
function Alavez([string[]]$q){$j=$q|ForEach-Object{Start-Job{param($S,$g). "$S\entorno.ps1";Invoke-Expression $g} -ArgumentList $S,$_};$j|Wait-Job -Timeout 200|Receive-Job;$j|Remove-Job -Force}
Set-Location $PSScriptRoot
