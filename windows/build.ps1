$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$palette = Get-Content -Raw -Encoding UTF8 ../themes/theme-palettes.js
$data = ($palette -replace '^\s*window\.WETYPE_THEME_PRESETS\s*=\s*','' -replace ';\s*$','') | ConvertFrom-Json
$entries = foreach ($prop in $data.PSObject.Properties) {
    if ($prop.Name -eq 'svgCounts') { continue }
    $id = $prop.Name
    $main = $prop.Value.nativeCandidate
    $dark = $prop.Value.appearanceSelectedBackgroundDark
    if ($id -cnotmatch '^[a-z][a-zA-Z0-9]{2,23}$' -or $id -eq 'systemAccent') { throw "Invalid theme id" }
    foreach ($color in @($main, $dark)) {
        if ($color -notmatch '^#[0-9a-fA-F]{6}$') { throw "Invalid palette" }
    }
    '{"' + $id + '", new int[]{0x' + $main.Substring(1) + ',0x' + $dark.Substring(1) + '}}'
}
New-Item -ItemType Directory -Force ../dist | Out-Null
@"
using System.Collections.Generic;
namespace WeTypeTheme {
    static class Shared {
        public static readonly Dictionary<string,int[]> Colors = new Dictionary<string,int[]> {
            $($entries -join ",")
        };
    }
}
"@ | Set-Content -Encoding ASCII ..\dist\Shared.cs
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$flags = @('/nologo','/platform:x64','/optimize+','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','WeTypeTheme.cs','..\dist\Shared.cs')
& $csc /out:..\dist\wetype-theme.exe @flags
if ($LASTEXITCODE) { throw "Compilation failed" }
& $csc /main:WeTypeTheme.Tests /out:..\dist\tests.exe @flags tests\OverlayTests.cs
if ($LASTEXITCODE) { throw "Test compilation failed" }
& ..\dist\tests.exe
if ($LASTEXITCODE) { throw "Overlay tests failed" }
& ..\dist\wetype-theme.exe --help
if ($LASTEXITCODE) { throw "CLI check failed" }
