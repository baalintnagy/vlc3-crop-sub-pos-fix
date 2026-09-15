# VLC 3 crop/subtitle position fix

This repository contains a focused, unofficial backport for VLC 3.0.23 on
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
2. Download `vlc-3.0.23-crop-subtitle-fix-win64-v3.zip` from the latest release.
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
"C:\path\to\vlc-3.0.23-crop-subtitle-fix-win64-v3\vlc.exe" --no-one-instance --no-one-instance-when-started-from-file
```

The executable is not code-signed. Windows may therefore show a SmartScreen
warning. Verify the release checksum before running it.

## What changed

The branch is based on the upstream VLC `3.0.23` tag. The functional changes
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

- Focused native compilation of `vout_subpictures.c`.
- Windows x86-64 cross-compilation and relinking of `libvlccore.dll`.
- Portable package based on the complete official VLC 3.0.23 Windows archive.
- Plugin-cache generation and PE x86-64 validation.
- Automated playback-path test with a 3840x2160 HEVC Main 10 Matroska file
  containing embedded UTF-8 SubRip subtitles, including a 2.39:1 crop.
- Verified selection of VLC's native Matroska demuxer, `subsdec`, and FreeType
  text renderer.

The automated test verifies decoding and rendering paths but cannot judge the
subtitle visually. Treat the first release as a test build until the centering
has been confirmed independently with affected media.

## Scope and limitations

- The targeted correction applies to relative, horizontally center-aligned
  subtitle regions. It is not a general backport of VLC 4's subpicture system.
- The published Windows package is an unofficial community build and is not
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

For reproducible end-user distribution, start with the official VLC 3.0.23
Windows portable archive and replace only `libvlccore.dll` with the stripped
DLL produced from this branch. Retain the official archive's complete plugin
set, especially the native Matroska demuxer. Regenerate `plugins/plugins.dat`
with `vlc-cache-gen.exe` after changing plugins.

## License and upstream

VLC is developed by the VideoLAN project. This repository is an unofficial
fork and is not affiliated with or endorsed by VideoLAN.

The source remains under VLC's existing licenses. See `COPYING` and
`COPYING.LIB`. Upstream VLC is available at
<https://code.videolan.org/videolan/vlc>.
