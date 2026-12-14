param([Parameter(Mandatory=$true)][string]$VlcDirectory)
$ErrorActionPreference='Stop'
Add-Type @'
using System.Runtime.InteropServices;
public static class VlcToolbarActions {
 [DllImport("kernel32",CharSet=CharSet.Unicode)] public static extern bool SetDllDirectory(string path);
 [DllImport("libvlccore",CallingConvention=CallingConvention.Cdecl)] public static extern int vlc_actions_get_id([MarshalAs(UnmanagedType.LPStr)] string name);
}
'@
[VlcToolbarActions]::SetDllDirectory([IO.Path]::GetFullPath($VlcDirectory))|Out-Null
foreach ($name in @('jump-short','jump+short','random','loop','rate-normal','rate-slower-fine','rate-faster-fine')) {
    # This API takes configuration key names, not bare action names.
    if ([VlcToolbarActions]::vlc_actions_get_id('key-'+$name) -le 0) {throw "Unknown action: $name"}
}
'Runtime VLC toolbar action lookup passed.'
