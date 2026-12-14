# VLC 3 crop/subtitle position fix

This fork carries the crop/subtitle positioning fix on upstream VLC 3.0.24
(commit `6de05adcbaf2e8b85fe86aad4169393098628119`). The patched core keeps
relative center-aligned subtitles centered after vertical crops such as 2.39:1.

## Native dark interface

Version v0.3.0 uses VLC's actual Qt interface with the Fusion style and VLC's
dark palette. All GUI plugins and GUI source match upstream VLC 3.0.24.
Only the subtitle-fix core is replaced.

The native interface provides the real seek and volume sliders, Effects and
Filters dialog, context menus, DVD navigation when applicable, and toolbar
editor. The earlier experimental Skins2 fullscreen-toolbar emulation is not
included or selected in this package.

Customize the fullscreen toolbar through **Tools > Customize Interface** and
select **Fullscreen Controller**. Changes use VLC's normal settings and apply
without an import or rebuild step. Qt menus and dialogs follow the dark palette;
Windows-owned file dialogs and OS window decorations may follow Windows style.

## Download and run

Download `vlc-3.0.24-native-dark-win64.zip` from the latest GitHub release,
verify its SHA-256 checksum against `SHA256SUMS`, and extract the complete ZIP.
Run `vlc.exe` from the extracted folder.

Alternatively, run `Install-Desktop.ps1`. It creates a portable deployment at
`%LOCALAPPDATA%\Programs\VLC-3.0.24-CropFix`, imports existing VLC preferences
on first installation, and creates Desktop and Start menu shortcuts named
**VLC 3.0.24 Crop Fix** and **VLC Aurora Dark**. Both use the native Qt dark
interface and the executable's icon.

Existing deployment preferences are retained on update. The installer applies
the Fusion dark style and instance-isolation options, backs up existing
profiles and replaced shortcuts, and leaves other VLC installations available.
No file associations or Defender settings are changed. The source script is
`extras/package/win32/deploy-crop-fix.ps1`.

## Validation

The native dark build was accepted by the user for release after local testing.
The release retains the tested binaries, styling, and toolbar layout.

All 583 retained official VLC 3.0.24 files were verified byte-for-byte, excluding
the patched core and regenerated plugin cache. The existing crop-fix core is
unchanged. Earlier core validation included native and Windows compilation,
all 765 core exports, H.264 and 4K HEVC Main 10 playback with embedded UTF-8
SubRip subtitles, and crop transitions. Center error was 1–1.5 pixels at a
1920-pixel output width.

## Source and build

The functional core changes are in `src/video_output/vout_subpictures.c` and
the small AV1 build-compatibility adjustment in
`modules/codec/avcodec/avcommon_compat.h`. See VLC's upstream Windows build
instructions in `doc/BUILD-win32.md` and `extras/package/win32/build.sh`.

For this package, retain the complete official VLC 3.0.24 Windows archive,
replace `libvlccore.dll` with the tested patched core, add the native-dark
portable preferences and installer, and regenerate the plugin cache.
Do not ship the experimental replacement skin plugin.

This is an unofficial build. The patched core is unsigned. VLC remains under
its original licenses; see `COPYING` and `COPYING.LIB`. Upstream source:
<https://code.videolan.org/videolan/vlc>.
