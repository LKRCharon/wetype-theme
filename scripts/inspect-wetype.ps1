# Read-only inventory for a local WeType installation. No elevation required.
[CmdletBinding()]
param([string]$InstallDir)
$ErrorActionPreference = 'Stop'
if (!$InstallDir) {
    $keys = @(
        'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WeType',
        'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\WeType',
        'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WeType'
    )
    $locations = @(foreach ($key in $keys) {
        $item = Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue
        if ($item.InstallLocation) { $item.InstallLocation.Trim('"') }
    })
    $locations = @($locations | Sort-Object -Unique)
    if ($locations.Count -ne 1) { throw 'Specify -InstallDir with the WeType program directory.' }
    $InstallDir = $locations[0]
}
$root = Get-Item -LiteralPath $InstallDir
if (!$root.PSIsContainer -or $root.FullName -eq $root.PSDrive.Root -or
    ($root.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Choose a local program directory (not a drive root or link).'
}
$raw = & py -3.12 (Join-Path $PSScriptRoot 'wetype_windows.py') $root.FullName
$scanExit = $LASTEXITCODE
if (!$raw) { throw 'Inventory failed. Check Python 3.12 and the source checkout.' }
$report = ($raw -join [Environment]::NewLine) | ConvertFrom-Json
foreach ($entry in $report.files.PSObject.Properties) {
    $file = $entry.Value
    if (!$file.architecture) { continue }
    $path = Join-Path $root.FullName $entry.Name
    $version = [Diagnostics.FileVersionInfo]::GetVersionInfo($path)
    $status = 'Unknown'
    try {
        $status = (Get-AuthenticodeSignature -LiteralPath $path).Status.ToString()
    } catch {
        $status = 'CheckFailed'
    }
    $file | Add-Member -NotePropertyName productVersion -NotePropertyValue $version.ProductVersion
    $file | Add-Member -NotePropertyName signatureStatus -NotePropertyValue $status
}
$report | ConvertTo-Json -Depth 10
exit $scanExit
