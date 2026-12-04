param(
    [Parameter(Mandatory = $true)][string]$Installer,
    [Parameter(Mandatory = $true)][string]$Version,
    [switch]$Reinstall
)
$ErrorActionPreference = 'Stop'
# Explicit maintainer acceptance test: installs locally; -Reinstall also uninstalls.
$candidate = (Resolve-Path -LiteralPath $Installer).Path
if ([IO.Path]::GetFileName($candidate) -ne "xCAL-Community-Setup-$Version.exe") {
    throw 'Select the exact versioned Community installer.'
}
$expectedHash = ((Get-Content -LiteralPath "$candidate.sha256" -Raw).Trim() -split '\s+')[0]
$candidateHash = (Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant()
if ($candidateHash -ne $expectedHash) { throw 'Installer checksum does not match the build output.' }
$appDir = [IO.Path]::GetFullPath((Join-Path $env:LOCALAPPDATA 'Programs\xCAL Community'))
$dataDir = [IO.Path]::GetFullPath((Join-Path $env:LOCALAPPDATA 'xCAL-community'))
$appExe = Join-Path $appDir 'xCAL Community.exe'
if (Get-Process | Where-Object { $_.Path -eq $appExe }) { throw 'Close Community before testing installation.' }
$evidenceDir = Join-Path $dataDir ('installer-tests\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $evidenceDir -Force | Out-Null
$marker = Join-Path $dataDir 'installer-acceptance-preserve.txt'
if (Test-Path -LiteralPath $marker) { throw 'An acceptance marker already exists; inspect the earlier test first.' }
$markerText = [Guid]::NewGuid().ToString()
[IO.File]::WriteAllText($marker, $markerText)
$uninstallKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{7D519E09-CC65-45DE-A10B-CC83446E60F1}_is1'

function Assert-Preserved {
    if (-not (Test-Path -LiteralPath $marker) -or [IO.File]::ReadAllText($marker) -ne $markerText) {
        throw 'Installer did not preserve the user-data marker.'
    }
}

function Test-Installed {
    if (-not (Test-Path -LiteralPath $appExe)) { throw 'Installed executable is missing.' }
    $registration = Get-ItemProperty -LiteralPath $uninstallKey
    if ($registration.DisplayVersion -ne $Version -or
        [IO.Path]::GetFullPath($registration.InstallLocation).TrimEnd('\') -ne $appDir) {
        throw 'Community version or install directory registration is wrong.'
    }
    $smoke = Start-Process -FilePath $appExe -ArgumentList '--smoke-test --expect-oauth-client' -WindowStyle Hidden -PassThru
    if (-not $smoke.WaitForExit(45000)) { throw 'Installed application smoke test timed out.' }
    if ($smoke.ExitCode -ne 0) { throw "Installed application smoke test failed: $($smoke.ExitCode)" }
    Assert-Preserved
}

function Install-Candidate([string]$label) {
    $log = Join-Path $evidenceDir "$label.log"
    $process = Start-Process -FilePath $candidate -ArgumentList @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', "/LOG=`"$log`"") -WindowStyle Hidden -PassThru
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) { throw "Installer failed: $($process.ExitCode). See $log" }
    Test-Installed
    Write-Output "$label passed: registered version $Version, separate install directory, bundled client, isolated startup/shutdown, preserved user-data marker."
}

$oldRegistration = Get-ItemProperty -LiteralPath $uninstallKey -ErrorAction SilentlyContinue
$oldVersion = $oldRegistration.DisplayVersion
Install-Candidate 'upgrade'
if ($Reinstall) {
    $uninstaller = Join-Path $appDir 'unins000.exe'
    if (-not (Test-Path -LiteralPath $uninstaller)) { throw 'Community uninstaller is missing.' }
    $log = Join-Path $evidenceDir 'uninstall.log'
    $process = Start-Process -FilePath $uninstaller -ArgumentList @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', "/LOG=`"$log`"") -WindowStyle Hidden -PassThru
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) { throw "Community uninstall failed: $($process.ExitCode)" }
    if (Test-Path -LiteralPath $appExe) { throw 'Community executable remains after uninstall.' }
    if (Test-Path -LiteralPath $uninstallKey) { throw 'Community uninstall registration remains.' }
    Assert-Preserved
    Write-Output 'Uninstall passed: executable/registration removed and user-data marker preserved.'
    Install-Candidate 'fresh-install'
}
$summary = [ordered]@{
    tested_at = (Get-Date).ToString('o')
    windows = [Environment]::OSVersion.VersionString
    previous_version = $oldVersion
    installed_version = $Version
    installer = $candidate
    sha256 = (Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant()
    install_directory = $appDir
    signature_status = (Get-AuthenticodeSignature -LiteralPath $candidate).Status.ToString()
    upgrade = 'passed'
    reinstall = [bool]$Reinstall
    installed_smoke = 'passed'
    user_data_marker_preserved = $true
    live_google_sign_in = 'not tested'
    evidence_directory = $evidenceDir
}
$summary | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $evidenceDir 'result.json') -Encoding UTF8
# Only the test-created plain-text marker is removed; no workspace is deleted.
Remove-Item -LiteralPath $marker
$summary | ConvertTo-Json
