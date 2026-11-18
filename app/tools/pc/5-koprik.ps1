# Ovoza telefon koprigi (v3): kom2\*.cmd fayllaridagi adb buyruqlarini bajaradi, natijani *.out ga yozadi.
# Qatorlar: "adb argumentlari" | "sleep MS" | "cdp JS" (WebView DevTools) | "bg adb argumentlari" (fonda, kutmasdan).
# Yopish uchun bu oynani yoping.
$root = $PSScriptRoot; $adb = Join-Path $root 'platform-tools\adb.exe'; $kom = Join-Path $root 'kom2'
$self = $MyInvocation.MyCommand.Path; $selfTime = (Get-Item $self).LastWriteTimeUtc
New-Item -ItemType Directory -Force -Path $kom | Out-Null
Write-Host "Ovoza koprik ishlayapti (v3). Telefon: $((& $adb devices) -join ' ')"
function Cdp([string]$js) {
  try {
    $pkg = 'uz.ovoza.test'
    $procId = ((& $adb shell pidof $pkg) | Out-String).Trim().Split(' ')[0]
    if (-not $procId) { $pkg = 'uz.ovoza'; $procId = ((& $adb shell pidof $pkg) | Out-String).Trim().Split(' ')[0] }
    if (-not $procId) { return 'CDP: ilova ishlamayapti' }
    & $adb forward tcp:9222 "localabstract:webview_devtools_remote_$procId" | Out-Null
    $list = Invoke-RestMethod -Uri 'http://127.0.0.1:9222/json' -TimeoutSec 5
    $page = @($list | Where-Object { $_.type -eq 'page' })[0]
    if (-not $page) { return 'CDP: sahifa topilmadi' }
    $ws = New-Object System.Net.WebSockets.ClientWebSocket
    $ct = [Threading.CancellationToken]::None
    $ws.ConnectAsync([Uri]$page.webSocketDebuggerUrl, $ct).Wait(5000) | Out-Null
    $msg = @{ id = 1; method = 'Runtime.evaluate'; params = @{ expression = $js; returnByValue = $true; awaitPromise = $true } } | ConvertTo-Json -Compress -Depth 5
    $bytes = [Text.Encoding]::UTF8.GetBytes($msg)
    $ws.SendAsync([ArraySegment[byte]]::new($bytes), [Net.WebSockets.WebSocketMessageType]::Text, $true, $ct).Wait(5000) | Out-Null
    $buf = New-Object byte[] 1048576; $sb = New-Object Text.StringBuilder; $deadline = (Get-Date).AddSeconds(60)
    while ((Get-Date) -lt $deadline) {
      $r = $ws.ReceiveAsync([ArraySegment[byte]]::new($buf), $ct); if (-not $r.Wait(60000)) { break }
      [void]$sb.Append([Text.Encoding]::UTF8.GetString($buf, 0, $r.Result.Count))
      if ($r.Result.EndOfMessage) { $t = $sb.ToString(); if ($t -match '"id":1[,}]') { $ws.Dispose(); return $t }; [void]$sb.Clear() }
    }
    $ws.Dispose(); return 'CDP: javob kelmadi'
  } catch { return "CDP xato: $($_.Exception.Message)" }
}
while ($true) {
  if ((Get-Item $self).LastWriteTimeUtc -ne $selfTime) { Write-Host 'yangilandi, qayta ishga tushirilmoqda'; & powershell -NoProfile -ExecutionPolicy Bypass -File $self; exit }
  Get-ChildItem $kom -Filter *.cmd | Sort-Object Name | ForEach-Object {
    $f = $_; $out = [IO.Path]::ChangeExtension($f.FullName, '.out'); $res = New-Object Text.StringBuilder
    foreach ($line in (Get-Content $f.FullName -Encoding UTF8)) {
      $line = $line.Trim(); if (-not $line) { continue }
      if ($line -match '^sleep (\d+)$') { Start-Sleep -Milliseconds ([int]$Matches[1]); continue }
      if ($line.StartsWith('cdp ')) { [void]$res.AppendLine('> cdp'); [void]$res.AppendLine((Cdp $line.Substring(4))); continue }
      if ($line -match '[&|<>^]') { [void]$res.AppendLine("RAD ETILDI: $line"); continue }
      if ($line.StartsWith('bg ')) { Start-Process -FilePath $adb -ArgumentList $line.Substring(3) -WindowStyle Hidden; [void]$res.AppendLine('> bg ' + $line.Substring(3)); continue }
      [void]$res.AppendLine("> adb $line")
      $o = cmd /c "`"$adb`" $line 2>&1"
      [void]$res.AppendLine(($o | Out-String))
    }
    [IO.File]::WriteAllText($out, $res.ToString(), [Text.Encoding]::UTF8)
    Remove-Item $f.FullName -Force
  }
  (Get-Date -Format o) | Out-File (Join-Path $kom 'koprik.alive') -Encoding utf8
  Start-Sleep -Milliseconds 400
}
