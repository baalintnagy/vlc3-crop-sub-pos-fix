# VLC 3 crop/subtitle position fix

This fork carries the crop/subtitle positioning fix on upstream VLC 3.0.24
(commit `6de05adcbaf2e8b85fe86aad4169393098628119`). The patched core keeps
relative center-aligned subtitles centered after vertical crops such as 2.39:1.

## Current local test: native Qt dark interface

The unpublished native-dark test uses VLC's actual Qt interface with the
Fusion style and VLC's dark palette. All GUI plugins and GUI source match
upstream VLC 3.0.24. Only the subtitle-fix core is replaced.

The earlier experimental Skins2 fullscreen-toolbar emulation is not included
or selected in this package. Native Qt provides the actual seek and volume
sliders, Effects and Filters dialog, context menus, DVD navigation when
applicable, and the normal toolbar editor. No toolbar import or substitute
controls are used.

Customize the fullscreen toolbar through **Tools > Customize Interface** and
select **Fullscreen Controller**. Qt menus and dialogs follow the dark palette;
Windows-owned file dialogs and OS window decorations may follow Windows style.
This test uses native Qt chrome rather than the prototype bitmap skin artwork.

## Run the test

Extract the complete `vlc-3.0.24-native-dark-test-win64.zip` and run `vlc.exe`.
The local test ZIP contains the user's toolbar layout without playback history.

Alternatively, run `Install-Desktop.ps1`. It creates an isolated deployment at
`%LOCALAPPDATA%\Programs\VLC-3.0.24-CropFix-NativeDark-Test`, imports existing
VLC preferences on first installation, and updates both dark desktop and Start
menu shortcuts to launch Qt. It retains existing test-profile preferences on
updates and applies only the native dark interface/style and instance-isolation
options. Replaced shortcuts and existing test profiles are backed up.

The installer source is `extras/package/win32/deploy-crop-fix.ps1`.
The original installation and previous crop-fix deployment remain available.
No file associations or Defender settings are changed.

## Validation and testing gate

The test package retains all official VLC 3.0.24 GUI binaries and sources;
583 retained official files were checked byte-for-byte. The existing crop-fix
core is unchanged. The deployed Qt preferences and fullscreen toolbar string
match the previous profile except for the Fusion style selection.

Earlier core validation included native and Windows compilation, all 765 core
exports, H.264 and 4K HEVC Main 10 playback with embedded UTF-8 SubRip subtitles,
and crop transitions, with center error of 1–1.5 pixels at 1920-pixel output width.

The native GUI test has not been driven with desktop automation. The user must
test fullscreen seeking, volume independence, Effects and Filters, live toolbar
customization, dark menus/dialogs, and subtitle placement before publication.
Do not upload this local test until the user approves it.

## Source and build

The functional core changes are in `src/video_output/vout_subpictures.c` and
the small AV1 build-compatibility adjustment in
`modules/codec/avcodec/avcommon_compat.h`. See VLC's upstream Windows build
instructions in `doc/BUILD-win32.md` and `extras/package/win32/build.sh`.

For this test package, retain the complete official VLC 3.0.24 Windows archive,
replace `libvlccore.dll` with the tested patched core, add the native-dark
portable preferences and installer, and regenerate the plugin cache.
Do not ship the experimental replacement skin plugin in this test.

This is an unofficial build. The patched core is unsigned. VLC remains under
its original licenses; see `COPYING` and `COPYING.LIB`. Upstream source:
<https://code.videolan.org/videolan/vlc>.
