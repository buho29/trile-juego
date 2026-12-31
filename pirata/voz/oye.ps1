param($d)
Add-Type -AssemblyName System.Speech
$l = Get-Content "$d\lista.txt" -Encoding UTF8 | ForEach-Object { $p = $_ -split "`t"; [pscustomobject]@{ n = [int]$p[0]; t = $p[2] } }
$si = Get-Content "$d\cuales.txt" | ForEach-Object { [int]$_ }
$es = [Globalization.CultureInfo]'es-ES'
$r = New-Object System.Speech.Recognition.SpeechRecognitionEngine $es
$c = New-Object System.Speech.Recognition.Choices; $c.Add([string[]]($l.t | Select-Object -Unique))
$g = New-Object System.Speech.Recognition.GrammarBuilder; $g.Culture = $es; $g.Append($c)
$r.LoadGrammar((New-Object System.Speech.Recognition.Grammar $g))
$r.UpdateRecognizerSetting('CFGConfidenceRejectionThreshold', 0)
foreach ($x in $l | Where-Object { $si -contains $_.n }) {
  if ($d -match 'helena') { $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SelectVoice('Microsoft Helena Desktop'); $s.SetOutputToWaveFile("$d\$($x.n).wav"); $s.Speak($x.t); $s.Dispose() }
  $r.SetInputToWaveFile("$d\$($x.n).wav")
  $o = $r.Recognize([TimeSpan]::FromSeconds(8))
  $t = if ($o) { $o.Text } else { '' }
  "{0}`t{1}`t{2}`t{3}`t{4}" -f $x.n, [int]($t -eq $x.t), $(if ($o) { $o.Confidence.ToString('0.000') } else { '0' }), $x.t, $t
}
