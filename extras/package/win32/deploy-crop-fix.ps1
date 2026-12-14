[CmdletBinding()]
param(
    [string]$PackageDirectory = $PSScriptRoot,
    [string]$DeploymentPath = (Join-Path $env:LOCALAPPDATA 'Programs\VLC-3.0.24-CropFix')
)
$ErrorActionPreference = 'Stop'
$PackageDirectory = [IO.Path]::GetFullPath($PackageDirectory)
$DeploymentPath = [IO.Path]::GetFullPath($DeploymentPath)
foreach ($requiredFile in @('vlc.exe', 'libvlccore.dll', 'skins\aurora-dark.vlt', 'aurora-dark.ico', 'Sync-AuroraToolbar.ps1')) {
    if (!(Test-Path -LiteralPath (Join-Path $PackageDirectory $requiredFile))) {
        throw "Missing package file: $requiredFile. Extract the complete ZIP first."
    }
}
$running = @(Get-Process -Name vlc -ErrorAction SilentlyContinue | Where-Object {
    $_.Path -eq (Join-Path $DeploymentPath 'vlc.exe')
})
if ($running.Count) { throw 'Close this crop-fix deployment before updating it. Other VLC installations can stay open.' }
if ($PackageDirectory -ne $DeploymentPath) {
    New-Item -ItemType Directory -Force -Path $DeploymentPath | Out-Null
    foreach ($item in Get-ChildItem -LiteralPath $PackageDirectory -Force) {
        # Retain this deployment's preferences, including first-run consent.
        if ($item.Name -eq 'portable') { continue }
        Copy-Item -LiteralPath $item.FullName -Destination $DeploymentPath -Recurse -Force
    }
}
$portableDirectory = Join-Path $DeploymentPath 'portable'
New-Item -ItemType Directory -Force -Path $portableDirectory | Out-Null
$configPath = Join-Path $portableDirectory 'vlcrc'
if (!(Test-Path -LiteralPath $configPath)) {
    [IO.File]::WriteAllText($configPath, "# Portable crop-fix preferences.`nintf=qt`nqt-dark-palette=1`none-instance=0`none-instance-when-started-from-file=0`nqt-video-autoresize=0`n", [Text.UTF8Encoding]::new($false))
}
& (Join-Path $DeploymentPath 'Sync-AuroraToolbar.ps1') -SkinPath (Join-Path $DeploymentPath 'skins\aurora-dark.vlt') -QtSettingsPath (Join-Path $portableDirectory 'vlc\vlc-qt-interface.ini')
& (Join-Path $DeploymentPath 'vlc-cache-gen.exe') (Join-Path $DeploymentPath 'plugins')
if ($LASTEXITCODE -ne 0) { throw "Plugin-cache generation failed: $LASTEXITCODE" }
$desktopDirectory = [Environment]::GetFolderPath('Desktop')
$startMenuDirectory = Join-Path ([Environment]::GetFolderPath('Programs')) 'VLC Crop Subtitle Fix'
New-Item -ItemType Directory -Force -Path $startMenuDirectory | Out-Null
$shell = New-Object -ComObject WScript.Shell
$commonArguments = '--no-one-instance --no-one-instance-when-started-from-file --qt-dark-palette'
$shortcuts = @(
    @{Name='VLC 3.0.24 Crop Fix'; Arguments="$commonArguments --intf=qt"; Icon='vlc.exe'; Description='VLC 3.0.24 crop subtitle fix - original layout, native dark palette'},
    @{Name='VLC Aurora Dark'; Arguments=($commonArguments + ' --intf=skins2 --skins2-last="' + (Join-Path $DeploymentPath 'skins\aurora-dark.vlt') + '"'); Icon='vlc.exe'; Description='VLC 3.0.24 crop subtitle fix - Aurora Dark skin and hover lighting'}
)
foreach ($directory in @($desktopDirectory, $startMenuDirectory)) {
    foreach ($definition in $shortcuts) {
        $shortcut = $shell.CreateShortcut((Join-Path $directory ($definition.Name + '.lnk')))
        $shortcut.TargetPath = Join-Path $DeploymentPath 'vlc.exe'
        $shortcut.Arguments = $definition.Arguments
        $shortcut.WorkingDirectory = $DeploymentPath
        $shortcut.IconLocation = (Join-Path $DeploymentPath $definition.Icon) + ',0'
        $shortcut.Description = $definition.Description
        $shortcut.Save()
    }
}
[ordered]@{
    version='3.0.24'
    deployment=$DeploymentPath
    desktopShortcuts=@($shortcuts | ForEach-Object {Join-Path $desktopDirectory ($_.Name+'.lnk')})
    defenderExclusionsAdded=$false
} | ConvertTo-Json | Write-Output
