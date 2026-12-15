# Capstone Engine Documentation

This repository contains the English and Simplified Chinese guides, Python binding documentation and C API reference for [Capstone](https://github.com/capstone-engine/capstone).

[English source](docs/index.md) · [简体中文源码](docs/zh/index.md) · [Python bindings](docs/guide/python.md) · [Python 绑定](docs/zh/guide/python.md) · [4.0.2 中文文档存档](Capstone-Engine%20Documentation.md)

## Preview the site

Use Node.js 24 and npm. From the repository root, run

```sh
npm ci
npm run dev
```

The default site serves the stable release at `/Capstone-Engine-Documentation/`. The Alpha and legacy editions use `v6/` and `v4/` under that path. Each edition has its own search index, source links and Python requirements file. The version menu keeps the current article, language and any heading shared by the target edition. If that heading is absent, the page opens at the top.

Run `npm run dev -- v6` or `npm run dev -- v4` to edit one of the other editions. The development server serves one edition at a time, so the version menu is disabled. Use `npm run build` followed by `npm run preview` to test the version menu.

The English pages live under `docs/` and their translations under `docs/zh/`. Keep the same filenames and heading anchors so readers can switch languages on the current page.

Run `npm run build` to produce the static site in `docs/.vitepress/dist/`. Run `python3 scripts/check_links.py` to verify internal links and anchors. Use `npm run preview` to serve that build locally.

## Check the examples

Both languages include the same [examples](examples/). An edition can replace or add files under `versions/<edition>/examples/`. Install the matching headers, static library and `cstool` in a separate prefix for each release. On Linux or macOS, choose `v4`, `v5` or `v6` and set `prefix` to the installation directory.

```sh
edition=v5
prefix="$HOME/.local"
node scripts/site.mjs prepare "$edition"
out="build/$edition"
python3 -m venv "$out/env"
"$out/env/bin/python" -m pip install -r "$out/docs/public/requirements.txt"
cmake -S examples -B "$out/bin" -DCMAKE_PREFIX_PATH="$prefix"
cmake --build "$out/bin"
"$out/env/bin/python" scripts/check.py "$prefix" "$edition"
```

For v4, use CMake 3 and make the shared library available to `cstool` via `LD_LIBRARY_PATH` on Linux or `DYLD_LIBRARY_PATH` on macOS.

The checks compare the examples with their published output and both API references with the installed `capstone.h` and `x86.h`. They check function signatures, parameter names, structure field names, C types and array bounds.

## Updating Capstone

Edit the tag and the SHA-256 of the GitHub source tarball in [versions.json](versions.json). The build derives the navigation label, `@capstone-tag@` links and pip pin from the tag. CI builds and checks each release separately.

Write shared text once in `docs/`. For differences, wrap complete lines in a version block in both languages. Keep blocks separate and do not nest them.

```md
<!-- versions: v5 v6 -->
This paragraph appears in both editions.
<!-- endversions -->
```

The site builder writes the filtered Markdown to `build/<edition>/docs/`. Edit the original files under `docs/`. Run the example checks and the site build before publishing.

## GitHub Pages

In the repository's **Settings → Pages**, choose **GitHub Actions** as the source. The [workflow](.github/workflows/docs.yml) checks pull requests and deploys successful builds from `master` to [GitHub Pages](https://kabeor.github.io/Capstone-Engine-Documentation/). The Chinese edition uses [the `/zh/` path](https://kabeor.github.io/Capstone-Engine-Documentation/zh/).

The original 4.0.2 document and screenshots remain at their existing paths so archived links still work.
