# OpenWave Android device

The Android 13 (LineageOS 20) product that OpenWave OS runs as its Android app runtime, based on the
Waydroid x86_64 phone product.

| | |
|---|---|
| Product | `lineage_openwave_waydroid_x86_64` |
| Device | `waydroid_x86_64` |
| Brand, manufacturer | `openwave`, `OpenWave` |

## Contents

- `openland/`: OpenLand, a privileged app that OpenWave calls to open things inside Android. It is also
  the transparent home activity, so Android has a home without showing a launcher.
- `keyboard/`: the OpenWave keyboard for Android.
- `overlay/`: framework, SystemUI and Settings overlays. The navigation bar has only Back, the status bar
  window is hidden, and there is no lock screen, screen saver, freeform mode or setup wizard. Volume is
  fixed because the host controls it.
- `sysconfig/`: turns off the LineageOS Trust screens.
- `tools/`: a generator for the Settings overlay and a reader for task traces in Android event logs.

## Building

Get the sources with [android_manifest](https://github.com/OpenWavePhone/android_manifest), which also
carries the changes this product needs in other Android projects.

Apache-2.0, see `LICENSE` and `NOTICE`.
