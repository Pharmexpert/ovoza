# Ovoza server koprigi: deploy\skom\*.sh -> SSH kalit bilan serverda bajariladi, natija *.out
# Faqat kalit bilan (BatchMode), parol soramaydi.
$ErrorActionPreference = 'Continue'
$Dir = Join-Path $PSScriptRoot 'skom'; New-Item -ItemType Directory -Force -Path $Dir | Out-Null
$Srv = 'root@178.218.207.185'
$Ssh = (Get-Command ssh -ErrorAction SilentlyContinue).Source; if (-not $Ssh) { $Ssh = 'C:\Windows\Sysnative\OpenSSH\ssh.exe' }
$Key = Join-Path $env:USERPROFILE '.ssh\id_ed25519'
Write-Host "Ovoza server koprigi ishlayapti: $Dir  (yopish: oynani yoping)"
while ($true) {
  Get-ChildItem -Path $Dir -Filter *.sh -ErrorAction SilentlyContinue | ForEach-Object {
    $f = $_.FullName; $out = [IO.Path]::ChangeExtension($f, '.out'); $tmp = "$out.tmp"
    Write-Host ("{0:HH:mm:ss} {1}" -f (Get-Date), $_.Name)
    $body = [IO.File]::ReadAllText($f) -replace "`r", ''
    $p = New-Object Diagnostics.Process
    $p.StartInfo.FileName = $Ssh
    $p.StartInfo.Arguments = "-o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=30 -i `"$Key`" $Srv bash -s"
    $p.StartInfo.UseShellExecute = $false; $p.StartInfo.RedirectStandardInput = $true
    $p.StartInfo.RedirectStandardOutput = $true; $p.StartInfo.RedirectStandardError = $true
    $p.StartInfo.StandardOutputEncoding = [Text.Encoding]::UTF8; $p.StartInfo.StandardErrorEncoding = [Text.Encoding]::UTF8
    [void]$p.Start(); $p.StandardInput.Write($body); $p.StandardInput.Close()
    $so = $p.StandardOutput.ReadToEndAsync(); $se = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit(1800000)) { $p.Kill() }
    [IO.File]::WriteAllText($tmp, $so.Result + "`n--- stderr:`n" + $se.Result + "`n--- exit: " + $p.ExitCode, [Text.Encoding]::UTF8)
    Remove-Item $f -Force; Move-Item $tmp $out -Force
  }
  Start-Sleep -Seconds 2
}
