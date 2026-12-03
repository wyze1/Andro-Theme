# Andro-Theme

An icon pack for **Lawnchair** (it also works in Nova and other launchers that support icon packs). The icons are generated in code, and there are 6 styles with colors you can change. It covers about 3,900 apps (12,000+ app entries), including Google, Samsung, Microsoft and most popular apps.

![Preview](art/preview.jpg)

| Style | Look |
|---|---|
| **Classic** | Colorful gradient background with a white symbol |
| **Neon** | Dark background with a glowing ring and a bright outline symbol |
| **Pastel** | Soft tinted background with a darker symbol |
| **Line** | No background, just a colored outline symbol |
| **Mono** | One background color and one symbol color for every icon |
| **Gradient** | One shared two-color gradient with a white symbol |

Each style is a separate app, so you can install several and switch between them in Lawnchair. Every icon is an adaptive icon, so **Lawnchair's icon shape setting** (circle, squircle, square, etc.) applies to it. The icons also include a monochrome layer for Lawnchair's **themed icons**.

## Install
1. Install **Lawnchair** from the Play Store and set it as your default home app.
2. On your phone, open this repo's **Releases** page and download `AndroTheme-<Style>.apk` from the "latest" release (for example `AndroTheme-Neon.apk`).
3. Open the file to install it. If asked, allow your browser or My Files to "Install unknown apps".
4. In Lawnchair: long-press the home screen → **Home settings** → **General** → **Icon pack** → **Andro-theme <Style>**.
   The Andro-theme app shows every icon, has a search box, and has an **Open Lawnchair** button.

Apps without a matching icon keep their normal icon.

## Change the colors
There are two ways to change colors. Both rebuild every APK in a few minutes.

- **Quick (no editing):** on GitHub, go to **Actions** → **Build** → **Run workflow** and fill in any of the color boxes, for example the palette `#FF0000,#FF9900,#00CCFF`, or the Mono and Gradient colors. Leave a box empty to keep the saved color.
- **Permanent:** edit `config/styles.json`, which holds the palette and each style's colors. Commit the change and the build runs automatically. You can also add a new style there: copy an entry, give it a new key and label, and it becomes another APK.

> "Run workflow" only appears once this workflow is on the repo's default branch (`main`).

## How it works
- `tools/generate.py` reads `tools/lawnicons_appfilter.xml`, the list of apps and their launch activities from the open-source [Lawnicons](https://github.com/LawnchairLauncher/lawnicons) project (Apache 2.0). It gives each app a symbol using `tools/mapping.py`, which has hand-picked symbols for well-known apps and keyword rules for the rest.
- Symbols are [Material Symbols](https://fonts.google.com/icons) (Apache 2.0), stored in `tools/glyphs/`.
- For each style it writes adaptive-icon drawables plus `appfilter.xml` and `drawable.xml` to `app/src/<style>/`.
- `tools/extra_apps.json` adds apps that are not in Lawnicons, such as GIF Wallpaper.

Generate locally: `python3 tools/generate.py`. Preview in a browser: `python3 tools/generate.py --preview preview.html`. Then build with `./gradlew assembleRelease`, which needs the Android SDK. GitHub Actions does all of this on every push.

## Credits
- Created by **[Shadow Stacker (wyze1)](https://github.com/wyze1)**, built together with Claude.
- App list: [Lawnicons](https://github.com/LawnchairLauncher/lawnicons) (Apache 2.0). Symbols: [Material Symbols](https://fonts.google.com/icons) by Google (Apache 2.0).
