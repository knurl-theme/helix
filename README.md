# Knurl for Helix

Mid-century modernism for the working desk. A theme for [Helix](https://helix-editor.com), in light and dark.

[![Helix in Knurl Poster, light and dark](https://knurl-theme.github.io/helix/readme.webp)](https://knurl-theme.github.io/#helix)

[See all four themes](https://knurl-theme.github.io/#helix)

## Install

Download the themes into Helix's theme folder:

```sh
mkdir -p ~/.config/helix/themes && curl -fsSL https://github.com/knurl-theme/helix/releases/latest/download/knurl.tar.gz | tar -xz -C ~/.config/helix/themes
```

Then choose one in `~/.config/helix/config.toml`:

```toml
theme = "knurl_poster_dark"
```

Or run `:theme knurl_poster_dark` to try it. Keep all the files together: the others build on `knurl_poster_light`.

Knurl needs a terminal with true color. It also comes for [Ghostty](https://github.com/knurl-theme/ghostty) and [kitty](https://github.com/knurl-theme/kitty).

## Themes

Poster, Brass, Enamel and Patina, named `knurl_poster_light`, `knurl_poster_dark` and so on. Each theme's main color is used for keywords, links, the selection and the insert mode label. The cursor is orange, and the rest of the interface is gray.

To color the mode label, turn on `color-modes` under `[editor]`.

## Develop

Edit the files in `src` and run `python3 build.py`, which also checks the contrast. The colors come from the [Knurl palette](https://github.com/knurl-theme/palette), so change them there. GitHub rebuilds the theme from the palette and publishes the release.

## License

[MIT](LICENSE)
