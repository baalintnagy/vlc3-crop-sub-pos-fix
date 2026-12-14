# Aurora Dark for VLC 3.0.24

Aurora Dark is an original Skins2 theme for the crop-subtitle-fix build.
It follows VLC's familiar title/menu/video/seek/transport arrangement, with
charcoal surfaces, orange playback controls, cyan hover lighting, a playlist
window, volume and seek sliders, and fullscreen controls. Buttons have
separate normal, hover, and pressed artwork; lighting changes immediately.

The fullscreen toolbar now imports the saved Qt `FSCtoolbar` control order,
including repeated controls. Installation runs `Sync-AuroraToolbar.ps1` to
apply that layout. Run it again, with VLC closed, after customizing the Qt
fullscreen toolbar. It reads only the toolbar setting; playback history and
other preferences are not copied. Qt button styling flags are rendered in
Aurora's visual style.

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
startup. The VLT includes the existing FreeSans font from VLC's source tree and
fullscreen control templates for the installer. This version requires the
matching patched `libskins2_plugin.dll` from release v0.2.2 or newer.
Keep `skins/fonts/FreeSans.ttf` in the Windows package for Skins2 tooltips.

To deploy the complete portable package and create both shortcuts:

```powershell
.\Install-Desktop.ps1
```

The fullscreen controller stays above the Windows video renderer without
taking keyboard focus when revealed. Auto-hide pauses while the pointer is
inside the toolbar or a control is being dragged. The Dock button switches
between compact and screen-width layouts. Speed, effects/filters, snapshot,
DVD navigation, teletext, time, seek, and volume have functional controls.

The source copy of that script is
`extras/package/win32/deploy-crop-fix.ps1`; pass `-PackageDirectory` when
running it from the source tree. Preferences live in the deployment's
`portable` folder and are retained on update. No Defender settings or file
associations are changed.

## Validation

The theme validates against VLC's bundled Skins2 DTD. An unattended Windows
playback test loaded the theme, fonts, PNG artwork, and Direct3D11 output and
exited successfully. The fullscreen update additionally passes compiled interaction-state tests,
schema and click-region checks, saved-layout import checks, runtime VLC
action lookup, and Windows plugin registration. No desktop automation was
used for these fixes; actual pointer interaction still needs user verification.
The preview is rendered artwork, not a desktop screenshot.

Original skin artwork and generator: GPL-2.0-or-later, following VLC.
The bundled upstream FreeSans font retains its original license.

Regression checks live in `test/modules/gui/skins2/`: compile the C++ state
test with the checkout root on the include path, run `check_aurora_toolbar.py`
against the VLT using Pillow and lxml, and run `check_actions.ps1` with
`-VlcDirectory` pointing at the deployed build.
