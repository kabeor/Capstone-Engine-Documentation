# Capstone Engine Documentation

This repository contains the English and Simplified Chinese guides, Python binding documentation and C API reference for [Capstone](https://github.com/capstone-engine/capstone).

[Read in English](https://www.capstone-engine.org/docs/) · [阅读中文文档](https://www.capstone-engine.org/docs/zh/)

[English source](docs/index.md) · [简体中文源码](docs/zh/index.md) · [Python bindings](docs/guide/python.md) · [Python 绑定](docs/zh/guide/python.md) · [4.0.2 中文文档存档](Capstone-Engine%20Documentation.md)

## Preview the site

Use Node.js 24 and npm. From the repository root, run

```sh
npm ci
npm run dev
```

The default site serves the stable release at `/docs/`. The prerelease and legacy editions use `v6/` and `v4/` under that path. Each edition has its own search index, source links and Python requirements file. The version menu keeps the current article, language and any heading shared by the target edition. If that heading is absent, the page opens at the top.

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

Update the tag and SHA-256 in [versions.json](versions.json). Use the source archive that CI downloads from `https://codeload.github.com/capstone-engine/capstone/tar.gz/refs/tags/<tag>`. The build uses the tag in the navigation bar and expands `@capstone-tag@` in source links. Run `node scripts/site.mjs versions` to check the Python package version derived from each tag. CI builds and checks each release separately.

Write shared text once in `docs/`. For differences, wrap complete lines in a version block in both languages. Keep blocks separate and do not nest them.

```md
<!-- versions: v5 v6 -->
This paragraph appears in both editions.
<!-- endversions -->
```

The site builder writes the filtered Markdown to `build/<edition>/docs/`. Edit the original files under `docs/`. Run the example checks and the site build before publishing.

## GitHub Pages

Edit the source in this repository. The [Documentation workflow](.github/workflows/docs.yml) checks all three releases and builds the site. On `master`, it uploads the static files as the `capstone-docs` artifact.

[capstone-engine/docs](https://github.com/capstone-engine/docs) publishes the latest successful build to [www.capstone-engine.org/docs/](https://www.capstone-engine.org/docs/). Its [publishing workflow](https://github.com/capstone-engine/docs/actions/workflows/publish.yml) checks for changes every 30 minutes and can also be run manually. Keep Pages disabled on this source repository.

The original 4.0.2 document and screenshots remain at their existing paths so archived links still work.
