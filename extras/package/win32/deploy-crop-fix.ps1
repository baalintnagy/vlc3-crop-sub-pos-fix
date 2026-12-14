[CmdletBinding()]
param(
    [string]$PackageDirectory=$PSScriptRoot,
    [string]$DeploymentPath=(Join-Path $env:LOCALAPPDATA 'Programs\VLC-3.0.24-CropFix-NativeDark-Test'),
    [string]$SettingsSource=''
)
$ErrorActionPreference='Stop'
$PackageDirectory=[IO.Path]::GetFullPath($PackageDirectory)
$DeploymentPath=[IO.Path]::GetFullPath($DeploymentPath)
foreach ($file in @('vlc.exe','libvlccore.dll','plugins\gui\libqt_plugin.dll')) {
    if (!(Test-Path -LiteralPath (Join-Path $PackageDirectory $file))) {throw "Missing package file: $file. Extract the complete ZIP first."}
}
if (@(Get-Process -Name vlc -ErrorAction SilentlyContinue|Where-Object {$_.Path -eq (Join-Path $DeploymentPath 'vlc.exe')}).Count) {
    throw 'Close this native-dark test deployment before updating it. Other VLC installations can stay open.'
}
if ($PackageDirectory -ne $DeploymentPath) {
    New-Item -ItemType Directory -Force $DeploymentPath|Out-Null
    foreach ($item in Get-ChildItem -LiteralPath $PackageDirectory -Force) {
        if ($item.Name -eq 'portable') {continue}
        Copy-Item -LiteralPath $item.FullName -Destination $DeploymentPath -Recurse -Force
    }
}
$portable=Join-Path $DeploymentPath 'portable'
$qtDirectory=Join-Path $portable 'vlc'
$config=Join-Path $portable 'vlcrc'
$qtConfig=Join-Path $qtDirectory 'vlc-qt-interface.ini'
$hasProfile=Test-Path -LiteralPath $config
if ($hasProfile) {
    $backup=Join-Path $DeploymentPath ('settings-backups\'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
    New-Item -ItemType Directory -Force $backup|Out-Null
    Copy-Item -LiteralPath $portable -Destination (Join-Path $backup 'portable') -Recurse
}
New-Item -ItemType Directory -Force $qtDirectory|Out-Null
if (!$hasProfile) {
    if (!$SettingsSource) {
        $existing=Join-Path $env:LOCALAPPDATA 'Programs\VLC-3.0.24-CropFix\portable'
        $SettingsSource=if (Test-Path -LiteralPath (Join-Path $existing 'vlcrc')) {$existing} else {Join-Path $env:APPDATA 'vlc'}
    }
    if (Test-Path -LiteralPath (Join-Path $SettingsSource 'vlcrc')) {Copy-Item -LiteralPath (Join-Path $SettingsSource 'vlcrc') -Destination $config}
    foreach ($candidate in @((Join-Path $SettingsSource 'vlc\vlc-qt-interface.ini'),(Join-Path $SettingsSource 'vlc-qt-interface.ini'))) {
        if (Test-Path -LiteralPath $candidate) {Copy-Item -LiteralPath $candidate -Destination $qtConfig;break}
    }
}
$content=if (Test-Path -LiteralPath $config) {[IO.File]::ReadAllText($config)} else {"# Native Qt dark test preferences.`n"}
function Set-VlcPreference([string]$text,[string]$key,[string]$value) {
    $pattern='(?m)^#?'+[regex]::Escape($key)+'=[^\r\n]*'
    $replacement=$key+'='+$value
    if ([regex]::IsMatch($text,$pattern)) {return [regex]::Replace($text,$pattern,[Text.RegularExpressions.MatchEvaluator]{param($match)$replacement})}
    return $text+"`n[main]`n"+$replacement+"`n"
}
foreach ($pair in @(@('intf','qt'),@('qt-dark-palette','1'),@('one-instance','0'),@('one-instance-when-started-from-file','0'))) {
    $content=Set-VlcPreference $content $pair[0] $pair[1]
}
[IO.File]::WriteAllText($config,$content,[Text.UTF8Encoding]::new($false))
# Use Qt's actual style engine: menus, Effects/Filters and native fullscreen
# controls share the palette, toolbar editor, widget bindings and settings.
$lines=[Collections.Generic.List[string]]::new()
$section='';$foundStyle=$false;$foundMain=$false
if (Test-Path -LiteralPath $qtConfig) {
    foreach ($line in [IO.File]::ReadAllLines($qtConfig)) {
        if ($line -match '^\[(.*)\]$') {
            if ($section -eq 'MainWindow' -and !$foundStyle) {$lines.Add('QtStyle=Fusion');$foundStyle=$true}
            $section=$Matches[1]
            if ($section -eq 'MainWindow') {$foundMain=$true}
        }
        if ($section -eq 'MainWindow' -and $line -match '^QtStyle=') {$lines.Add('QtStyle=Fusion');$foundStyle=$true}
        else {$lines.Add($line)}
    }
}
if (!$foundMain) {$lines.Add('[MainWindow]')}
if (!$foundStyle) {$lines.Add('QtStyle=Fusion')}
[IO.File]::WriteAllText($qtConfig,($lines -join "`n")+"`n",[Text.UTF8Encoding]::new($false))
& (Join-Path $DeploymentPath 'vlc-cache-gen.exe') (Join-Path $DeploymentPath 'plugins')
if ($LASTEXITCODE -ne 0) {throw 'Plugin registration failed.'}
$desktop=[Environment]::GetFolderPath('Desktop')
$startMenu=Join-Path ([Environment]::GetFolderPath('Programs')) 'VLC Crop Subtitle Fix'
New-Item -ItemType Directory -Force $startMenu|Out-Null
$shortcutBackup=Join-Path $DeploymentPath ('shortcut-backups\'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
$shell=New-Object -ComObject WScript.Shell
foreach ($directory in @($desktop,$startMenu)) {
    $backupLabel=if ($directory -eq $desktop) {'Desktop'} else {'StartMenu'}
    foreach ($name in @('VLC 3.0.24 Crop Fix','VLC Aurora Dark')) {
        $path=Join-Path $directory ($name+'.lnk')
        if (Test-Path -LiteralPath $path) {
            $folder=Join-Path $shortcutBackup $backupLabel
            New-Item -ItemType Directory -Force $folder|Out-Null
            Copy-Item -LiteralPath $path -Destination $folder
        }
        $shortcut=$shell.CreateShortcut($path)
        $shortcut.TargetPath=Join-Path $DeploymentPath 'vlc.exe'
        $shortcut.Arguments='--intf=qt --qt-dark-palette --no-one-instance --no-one-instance-when-started-from-file'
        $shortcut.WorkingDirectory=$DeploymentPath
        $shortcut.IconLocation=$shortcut.TargetPath+',0'
        $shortcut.Description='LOCAL TEST: native VLC Qt/Fusion dark interface and fully customizable fullscreen toolbar'
        $shortcut.Save()
    }
}
[ordered]@{deployment=$DeploymentPath;interface='Native VLC Qt';style='Fusion dark';settings=$portable;shortcutsUpdated=$true;published=$false}|ConvertTo-Json|Write-Output
