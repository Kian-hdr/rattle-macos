# Rattle for macOS artwork

The app-style research mark was authored as an editable Apple Icon Composer document in [`Rattle.icon`](Rattle.icon/). It contains separate SVG silhouettes for the serpent and the rattle segments, native appearance-specific fill settings, and system-composited material lighting and shadow. The default and dark PNGs are actual macOS icon renditions rendered by the Icon Composer engine included with Xcode 27.3. All artwork uses a grayscale palette. Wordmarks, download buttons and the benchmark comparison remain editable SVG vectors.

Open the `.icon` package in Apple Icon Composer to adjust either layer or appearance. The PNGs are visual assets for the independent research repository. The release itself distributes a CLI.

From the repository root, regenerate the checked 512 × 512 web previews with Xcode 27.3's Icon Composer renderer:

```bash
ICTOOL="$(dirname "$(xcode-select -p)")/Applications/Icon Composer.app/Contents/Executables/ictool"
"$ICTOOL" docs/assets/Rattle.icon --export-image \
  --output-file docs/assets/rattle-macos-light.png --platform macOS \
  --rendition Default --width 512 --height 512 --scale 1 --design-generation 27
"$ICTOOL" docs/assets/Rattle.icon --export-image \
  --output-file docs/assets/rattle-macos-dark.png --platform macOS \
  --rendition Dark --width 512 --height 512 --scale 1 --design-generation 27
```

[Apple Icon Composer](https://developer.apple.com/icon-composer/) is the actual compositor for these exports. The icon is original project artwork and is included under the repository's [Apache-2.0 license](../../LICENSE).
