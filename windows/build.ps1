$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$palette = Get-Content -Raw -Encoding UTF8 ../themes/theme-palettes.js
$data = ($palette -replace '^\s*window\.WETYPE_THEME_PRESETS\s*=\s*','' -replace ';\s*$','') | ConvertFrom-Json
$blue = $data.macBlue.nativeCandidate
$pink = $data.rosePink.nativeCandidate
foreach ($color in @($blue, $pink)) {
    if ($color -notmatch '^#[0-9a-fA-F]{6}$') { throw "Invalid palette" }
}
New-Item -ItemType Directory -Force ../dist | Out-Null
"namespace WeTypeTheme { static class Shared { public const int Blue=0x$($blue.Substring(1)), Pink=0x$($pink.Substring(1)); } }" | Set-Content -Encoding ASCII ../dist/Shared.cs
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$flags = @('/nologo','/platform:x64','/optimize+','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','WeTypeTheme.cs','../dist/Shared.cs')
& $csc @flags /out:../dist/wetype-theme.exe
if ($LASTEXITCODE) { throw "Compilation failed" }
& $csc @flags /main:WeTypeTheme.Tests /out:../dist/tests.exe tests/OverlayTests.cs
if ($LASTEXITCODE) { throw "Test compilation failed" }
& ../dist/tests.exe
if ($LASTEXITCODE) { throw "Overlay tests failed" }
& ../dist/wetype-theme.exe --help
if ($LASTEXITCODE) { throw "CLI check failed" }
