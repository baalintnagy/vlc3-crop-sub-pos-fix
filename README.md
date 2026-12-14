# VLC 3 crop/subtitle position fix

This repository contains a focused, unofficial backport for VLC 3.0.24 on
Windows. It addresses center-aligned text subtitles moving to the left when a
video is cropped to a wider aspect ratio, such as 2.39:1.

The problem is especially visible when a 16:9 video is cropped vertically.
VLC 3 keeps the visible video width but scales subtitle coordinates using the
new, smaller height. As a result, the subtitle remains internally aligned to
the old coordinate system and appears left of center.

VLC 4 has substantially redesigned subpicture and display-coordinate handling.
This branch backports the persistent subtitle-position cache and adds a narrow
VLC 3 correction that recenters relative, center-aligned subtitle regions from
their final rendered width and the actual visible output width.

## Download and run on Windows

This is a portable build; it does not install over the official VLC package.

1. Open the repository's **Releases** page.
2. Download `vlc-3.0.24-crop-subtitle-fix-win64.zip` from the latest release.
3. Close other VLC 3 or VLC 4 windows while testing, so the media is not handed
   to an already-running VLC process.
4. Extract the complete ZIP to a new folder. Do not run VLC from inside the
   ZIP and do not copy only `vlc.exe` into another VLC installation.
5. Run `vlc.exe` from the extracted folder.
6. Load a video with a text subtitle track, select **Video > Crop > 2.39:1**,
   and select the desired track under **Subtitle > Sub Track**.

To create a shortcut that always starts this build as a separate VLC process,
set the shortcut target to:

```text
"C:\path\to\vlc-3.0.24-crop-subtitle-fix-win64\vlc.exe" --no-one-instance --no-one-instance-when-started-from-file
```

The rebuilt core DLL is not code-signed. Windows may therefore show a SmartScreen
warning. Verify the release checksum before running it.

## Dark interfaces and desktop deployment

The release includes two interface options:

- **VLC 3.0.24 Crop Fix** uses VLC's native Qt dark palette and retains the
  complete default layout.
- **VLC Aurora Dark** uses the included custom Skins2 theme: charcoal surfaces,
  cyan hover lighting, orange playback controls, a playlist window, and
  fullscreen controls in the familiar VLC arrangement.

After extracting the complete ZIP, run `Install-Desktop.ps1` to copy the build
into `%LOCALAPPDATA%\Programs\VLC-3.0.24-CropFix` and create Desktop and Start
menu shortcuts for both interfaces. Settings are isolated in the deployment's
`portable` folder. Existing portable settings are retained on updates. The
installer also imports your saved Qt fullscreen toolbar into Aurora Dark.
Run `Sync-AuroraToolbar.ps1` with VLC closed to reimport later changes. The
script does not change file associations or Defender settings.

Aurora Dark is also available as the standalone `aurora-dark.vlt` release
asset. Its native dialogs and popup menus retain their own styling; its
Subtitle heading opens VLC's full menu. See
[the skin notes](share/skins2/aurora-dark/README.md) for source generation,
controls, validation, and limitations.

## What changed

The branch is based on the upstream VLC `3.0.24` tag at commit
`6de05adcbaf2e8b85fe86aad4169393098628119`. The patch series was carried
forward from our VLC 3.0.23 branch without conflicts; upstream did not change
either patched source file between these release tags. The functional changes
are intentionally contained in a small commit series:

- Preserve relative subtitle placement instead of permanently converting the
  source subtitle to absolute coordinates.
- Keep cached coordinates transient and invalidate them when output geometry
  changes.
- Recenter relative, center-aligned subtitles after final scaling. This is the
  VLC 3-specific correction for vertical crops such as 2.39:1.
- Define AV1 profile constants when building against VLC 3's older contributed
  FFmpeg package. This is a build-compatibility change, not part of placement.

The primary implementation is in
`src/video_output/vout_subpictures.c`.

## Validation performed

- All five commits from the VLC 3.0.23 branch applied cleanly to the upstream
  VLC 3.0.24 release tag; `git range-diff` confirms the series is unchanged.
- Native compilation of `src/video_output/vout_subpictures.c` and Windows
  x86-64 compilation and linking of the complete patched core.
- Portable package assembled from the official VLC 3.0.24 Windows archive,
  verified against VideoLAN's published SHA-256 checksum.
- Plugin-cache generation and playback with the official Matroska demuxer,
  subtitle decoder, FreeType renderer, and video blending plugin.
- Rendered-frame tests using embedded UTF-8 SubRip subtitles in 1920x1080
  H.264 and 3840x2160 HEVC Main 10 video. Tests change to a 2.39:1 crop during
  playback, after the subtitle has already appeared.
- Subtitle center error at a 1920-pixel output width: 1.5 pixels without a
  crop, 1.5 pixels with cropped H.264, and 1 pixel with cropped HEVC Main 10.
  The official 3.0.24 core places the same cropped H.264 subtitle 255.5 pixels
  left of center. The previous 3.0.23 patched build is within 1.5 pixels.

The portable build retains stream output, VLM, character conversion through
libiconv 1.17, and update checking through VLC 3.0.24's pinned libgcrypt 1.12.2
and libgpg-error 1.61 dependencies. It uses the official 3.0.24 plugin set;
`libvlccore.dll`, `plugins/gui/libskins2_plugin.dll`, and the regenerated
plugin cache are replaced. The skin plugin includes corrected fullscreen
interaction/stacking and the commands required by customized toolbars.

These synthetic tests exercise subtitle rendering and centering. Aurora Dark
also passed an unattended Direct3D11 playback test on Windows. Interactive
verification of all skin controls and affected real-world media is pending.

## Scope and limitations

- The targeted correction applies to relative, horizontally center-aligned
  subtitle regions. It is not a general backport of VLC 4's subpicture system.
- The Windows package is an unofficial community build and is not
  supported by VideoLAN.
- VLC 3 is an older maintenance line. Consider the security implications before
  opening untrusted media or network streams.
- Please report the media format, subtitle format, original dimensions, crop
  ratio, video output module, and before/after screenshots when filing an issue.

## Building from source

The repository contains the full VLC source tree and history needed for the
patch. VLC's Windows build is normally cross-compiled from a Unix-like
environment using MinGW-w64 and VLC contrib packages. See the upstream files:

- `doc/BUILD-win32.md`
- `extras/package/win32/build.sh`
- `extras/package/win32/configure.sh`

For end-user distribution, start with the official VLC 3.0.24
Windows portable archive and replace only `libvlccore.dll` with the stripped
DLL produced from this branch. The core requires libiconv for text conversion;
retain libgcrypt and libgpg-error when enabling update checking. Retain the
official archive's complete plugin set, especially the native Matroska demuxer. Regenerate `plugins/plugins.dat`
with `vlc-cache-gen.exe` after changing plugins.

## License and upstream

VLC is developed by the VideoLAN project. This repository is an unofficial
fork and is not affiliated with or endorsed by VideoLAN.

The source remains under VLC's existing licenses. See `COPYING` and
`COPYING.LIB`. Upstream VLC is available at
<https://code.videolan.org/videolan/vlc>.
