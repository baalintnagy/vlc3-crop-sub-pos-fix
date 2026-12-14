> Historical bitmap-skin prototype. It is not included in or selected by the
> current native-dark release package. Its separate controls do not provide the
> native Qt toolbar editor. See the repository README for the current release.

# Aurora Dark for VLC 3.0.24

Aurora Dark is an original Skins2 theme for the crop-subtitle-fix build.
It follows VLC's familiar title/menu/video/seek/transport arrangement, with
charcoal surfaces, orange playback controls, cyan hover lighting, a playlist
window, volume and seek sliders, and fullscreen controls. Buttons have
separate normal, hover, and pressed artwork; lighting changes immediately.

The native dark shortcut uses VLC's Qt interface and preserves its complete
original layout. Aurora Dark uses Skins2: native dialogs and popup menus keep
their own styling. The Subtitle heading opens VLC's full context menu,
including subtitle track selection. Video > Crop is available through the
native video popup. Keyboard shortcuts and the normal Qt interface remain
available.

## Build

Install Python 3 and Pillow, then run from the source checkout:

```sh
python extras/package/win32/build-aurora-skin.py --output-dir /path/to/output
```

This regenerates `atlas.png` and `theme.xml` here and produces
`aurora-dark.vlt`, `aurora-dark.ico`, and an artwork preview in the output
folder. The single sprite atlas avoids decoding many separate files at
startup. The VLT includes the existing FreeSans font from VLC's source tree.
Keep `skins/fonts/FreeSans.ttf` in the Windows package for Skins2 tooltips.

To deploy the complete portable package and create both shortcuts:

```powershell
.\Install-Desktop.ps1
```

The source copy of that script is
`extras/package/win32/deploy-crop-fix.ps1`; pass `-PackageDirectory` when
running it from the source tree. Preferences live in the deployment's
`portable` folder and are retained on update. No Defender settings or file
associations are changed.

## Validation

The theme validates against VLC's bundled Skins2 DTD. An unattended Windows
playback test loaded the theme, fonts, PNG artwork, and Direct3D11 output and
exited successfully. Hover states, menu actions, and resize anchors are
present in the XML; interactive verification of every control is pending.
The preview is rendered artwork, not a desktop screenshot.

Original skin artwork and generator: GPL-2.0-or-later, following VLC.
The bundled upstream FreeSans font retains its original license.
