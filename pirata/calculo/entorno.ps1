# Lo único que depende del equipo: el Python con numpy, scipy y torch (aquí, el de ComfyUI) y cómo se abre Blender
$py="$env:LOCALAPPDATA\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe"
$blender="$env:LOCALAPPDATA\Microsoft\WindowsApps\blender-launcher.exe"
$env:PYTHONUTF8='1'
function Blender([string]$guion,[string]$log,[int]$tope){& "$PSScriptRoot\bl.ps1" -guion "$PSScriptRoot\$guion" -log "$PSScriptRoot\r\$log.log" -tope $tope @args}
Set-Location $PSScriptRoot
