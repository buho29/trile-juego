# Ejecuta un guion en Blender sin ventana y espera a que acabe: bl.ps1 -guion X.py -log L -tope segundos argumentos...
param([string]$guion,[string]$log,[int]$tope=120,[Parameter(ValueFromRemainingArguments)]$resto)
Remove-Item "$log.fin",$log -ErrorAction SilentlyContinue
$t=Get-Date
Start-Process $(if($blender){$blender}else{"$env:LOCALAPPDATA\Microsoft\WindowsApps\blender-launcher.exe"}) -WindowStyle Hidden -ArgumentList (@('--background','--python',"`"$PSScriptRoot\corre.py`"",'--',"`"$guion`"","`"$log`"")+@($resto|Where-Object{$_}|ForEach-Object{"`"$_`""}))
while(-not(Test-Path "$log.fin") -and ((Get-Date)-$t).TotalSeconds -lt $tope){Start-Sleep -Milliseconds 300}
Get-Content $log -Encoding utf8 -ErrorAction SilentlyContinue
"[{0}] {1:N1}s" -f $(if(Test-Path "$log.fin"){Get-Content "$log.fin"}else{'SIN ACABAR'}),((Get-Date)-$t).TotalSeconds
