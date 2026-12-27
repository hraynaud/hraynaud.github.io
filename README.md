# wesourcery

Blog and portfolio, built with [Hugo](https://gohugo.io) and the
[Anatole](https://github.com/lxndrblz/anatole) theme, deployed to GitHub Pages at
<https://wesourcery.com>.

## Requirements

- Hugo extended 0.173.2 or later (`brew install hugo`)
- Dart Sass, which compiles the theme's styles. `hugo server` needs it; the deploy installs its
  own copy. With Homebrew: `brew tap dart-lang/dart`, `brew trust dart-lang/dart`,
  `brew trust sass/sass`, then `brew install sass/sass/sass`.

## Clone

The theme is a git submodule, so clone with:

```sh
git clone --recursive https://github.com/hraynaud/hraynaud.github.io.git
```

If you already cloned without `--recursive`: `git submodule update --init`.

## Write and preview

```sh
hugo server -D        # http://localhost:1313, drafts included; works offline
```

- Posts live in `content/post/<slug>/index.md`, with images next to them.
- Project write-ups live in `content/projects/<slug>/index.md`.
- The portfolio page is generated from `data/portfolio.yml`.

## Publish

A page with `draft: true` is never deployed. To publish one, set `draft: false`, commit and
push to `main`: the GitHub Actions workflow builds and deploys the site.

Check the build before pushing:

```sh
hugo --gc --minify && python3 scripts/check_links.py public
```

## Update the theme

```sh
git submodule update --remote themes/anatole
```
