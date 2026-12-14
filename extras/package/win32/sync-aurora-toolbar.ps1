[CmdletBinding()]
param(
    [string]$SkinPath = (Join-Path $PSScriptRoot 'skins\aurora-dark.vlt'),
    [string]$QtSettingsPath = (Join-Path $PSScriptRoot 'portable\vlc\vlc-qt-interface.ini'),
    [string]$VlcConfigPath = (Join-Path $PSScriptRoot 'portable\vlcrc')
)
$ErrorActionPreference='Stop'
if (!(Test-Path -LiteralPath $QtSettingsPath)) {
    $QtSettingsPath=Join-Path $env:APPDATA 'vlc\vlc-qt-interface.ini'
}
if (!(Test-Path -LiteralPath $QtSettingsPath)) { Write-Output 'No saved Qt toolbar; using the included fullscreen layout.'; return }
$match=[regex]::Match([IO.File]::ReadAllText($QtSettingsPath),'(?m)^FSCtoolbar=([^\r\n]*)')
if (!$match.Success) { Write-Output 'No saved fullscreen toolbar; using the included layout.'; return }
$toolbar=$match.Groups[1].Value.Trim().Trim('"')
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive=[IO.Compression.ZipFile]::Open($SkinPath,[IO.Compression.ZipArchiveMode]::Update)
try {
    function Read-ZipText([string]$name) {
        $entry=$archive.GetEntry($name)
        if (!$entry) { throw "Skin is missing $name" }
        $reader=[IO.StreamReader]::new($entry.Open())
        try { return $reader.ReadToEnd() } finally { $reader.Dispose() }
    }
    $metadata=Read-ZipText 'fullscreen-controls.json' | ConvertFrom-Json
    if ($metadata.version -ne 2) { throw 'Unsupported Aurora toolbar template version.' }
    $templates=$metadata.templates
    $ids=[Collections.Generic.List[string]]::new()
    foreach ($token in $toolbar.Split(';')) {
        if (!$token) {continue}
        if ($token -notmatch '^(\d+)(?:-\d+)?$') { throw "Invalid toolbar control: $token" }
        $id=$Matches[1]
        if (!$templates.PSObject.Properties[$id]) { throw "Unsupported toolbar control: $id. The existing skin was retained." }
        $ids.Add($id)
    }
    $width=40
    foreach ($id in $ids) {$width+=[int]$templates.$id.width+4}
    $width=[Math]::Max(900,$width)
    $document=[xml]::new()
    $document.XmlResolver=$null
    $document.LoadXml((Read-ZipText 'theme.xml'))
    $layout=$document.SelectSingleNode('/Theme/Window[@id="fullscreenController"]/Layout')
    if (!$layout -or $layout.id -ne 'fullLayoutV2') {throw 'Expected Aurora fullscreen layout not found.'}
    # Keep the background and the always-present seek track/slider.
    foreach ($control in @($layout.ChildNodes)) {
        if ($control -is [Xml.XmlElement] -and $control.id -like 'fsc_*' -and $control.id -ne 'fsc_seek') { [void]$layout.RemoveChild($control) }
    }
    $layout.SetAttribute('width',[string]$width)
    $background=$layout.SelectSingleNode('Image[@image="fullbg"]')
    $background.SetAttribute('width',[string]$width)
    $track=$layout.SelectSingleNode('Image[@image="track"]')
    $track.SetAttribute('width',[string]($width-40))
    $seek=$layout.SelectSingleNode('Slider[@id="fsc_seek"]')
    $seek.SetAttribute('points',('(0,8),({0},8)' -f ($width-40)))
    $x=20; $right=$false; $index=0
    foreach ($id in $ids) {
        $spec=$templates.$id
        $childIndex=0
        foreach ($xml in $spec.controls) {
            $fragment=[xml]::new();$fragment.XmlResolver=$null;$fragment.LoadXml($xml)
            $control=$document.ImportNode($fragment.DocumentElement,$true)
            $control.SetAttribute('id',"fsc_${id}_${index}_${childIndex}")
            $control.SetAttribute('x',[string]($x+[int]$control.GetAttribute('x')))
            $control.SetAttribute('y',[string](46+[int]$control.GetAttribute('y')))
            if ($right) {$control.SetAttribute('lefttop','righttop');$control.SetAttribute('rightbottom','righttop')}
            [void]$layout.AppendChild($control)
            $childIndex++
        }
        if ($id -eq '65') {$right=$true}
        $x+=[int]$spec.width+4
        $index++
    }
    $metadata.toolbar=$toolbar
    # Prepare the complete replacement before changing either archive entry.
    $newTheme=$document.OuterXml
    $newMetadata=$metadata|ConvertTo-Json -Depth 10
    foreach ($replacement in @(@{Name='theme.xml';Text=$newTheme},@{Name='fullscreen-controls.json';Text=$newMetadata})) {
        $archive.GetEntry($replacement.Name).Delete()
        $entry=$archive.CreateEntry($replacement.Name,[IO.Compression.CompressionLevel]::Optimal)
        $writer=[IO.StreamWriter]::new($entry.Open(),[Text.UTF8Encoding]::new($false))
        try {$writer.Write($replacement.Text)} finally {$writer.Dispose()}
    }
    if (Test-Path -LiteralPath $VlcConfigPath) {
        $preferences=[IO.File]::ReadAllText($VlcConfigPath)
        $pattern='\["fullscreenController" "fullLayout(?:V2)?" (-?\d+) (-?\d+) \d+ \d+ ([01])\]'
        $updated=[regex]::Replace($preferences,$pattern,[Text.RegularExpressions.MatchEvaluator]{param($m)
            '["fullscreenController" "fullLayoutV2" '+$m.Groups[1].Value+' '+$m.Groups[2].Value+' '+$width+' 112 '+$m.Groups[3].Value+']'
        })
        if ($updated -cne $preferences) {[IO.File]::WriteAllText($VlcConfigPath,$updated,[Text.UTF8Encoding]::new($false))}
    }
    [ordered]@{fullscreenControlsImported=$ids.Count;toolbarWidth=$width;skin=$SkinPath}|ConvertTo-Json|Write-Output
} finally {$archive.Dispose()}
