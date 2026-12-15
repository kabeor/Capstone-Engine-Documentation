# Installation

Build Capstone from source to install the C headers, the static library and the [cstool](./cstool.md) command. If you only need the [Python bindings](./python.md#install), start with pip. Binary wheels include the native library.

<!-- versions: v5 v6 -->
The commands below install Capstone in your home directory. You need C and C++ compilers and CMake 3.15 or later.
<!-- endversions -->
<!-- versions: v4 -->
Use C and C++ compilers and CMake 3.21 through 3.31. CMake 4 removed a policy setting that this build uses. The commands below install Capstone in your home directory.
<!-- endversions -->

[Download the source archive](https://github.com/capstone-engine/capstone/archive/refs/tags/@capstone-tag@.zip) and extract it. Run the build commands in the extracted directory containing `CMakeLists.txt`.

## Linux {#linux}

Install the build tools first. On Debian or Ubuntu, run

```sh
<!-- versions: v5 v6 -->
sudo apt install build-essential cmake
<!-- endversions -->
<!-- versions: v4 -->
sudo apt install build-essential python3-venv
python3 -m venv .cmake-env
. .cmake-env/bin/activate
python -m pip install "cmake>=3.21,<4"
<!-- endversions -->
```

<!-- versions: v5 v6 -->
Configure a static build. The default build enables every architecture and includes cstool.
<!-- endversions -->
<!-- versions: v4 -->
Keep both libraries enabled. The build only creates cstool when `CAPSTONE_BUILD_SHARED` is on.
<!-- endversions -->

```sh
cmake -S . -B build \
<!-- versions: v4 -->
  -DCAPSTONE_BUILD_TESTS=OFF \
<!-- endversions -->
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$HOME/.local"
cmake --build build --parallel
cmake --install build
```

Capstone uses `GNUInstallDirs`. Some distributions install libraries under `lib64` instead of `lib`. Use the directory that exists under `$HOME/.local`.

Add the installed programs and pkg-config metadata to the current shell.

```sh
export PATH="$HOME/.local/bin:$PATH"
export PKG_CONFIG_PATH="$HOME/.local/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
```

## macOS {#macos}

<!-- versions: v5 v6 -->
Install the command line tools and CMake. With Homebrew, the CMake package is `cmake`.
<!-- endversions -->
<!-- versions: v4 -->
Install the command line tools. Use a Python virtual environment to keep CMake separate from the system installation.
<!-- endversions -->

```sh
xcode-select --install
<!-- versions: v5 v6 -->
brew install cmake
<!-- endversions -->
<!-- versions: v4 -->
python3 -m venv .cmake-env
. .cmake-env/bin/activate
python -m pip install "cmake>=3.21,<4"
<!-- endversions -->
```
<!-- versions: v5 v6 -->

Build a native library for the current machine. Remove `CAPSTONE_BUILD_MACOS_THIN` if you need a universal2 build.
<!-- endversions -->

```sh
cmake -S . -B build \
<!-- versions: v4 -->
  -DCAPSTONE_BUILD_TESTS=OFF \
<!-- endversions -->
  -DCMAKE_BUILD_TYPE=Release \
<!-- versions: v5 v6 -->
  -DCMAKE_INSTALL_PREFIX="$HOME/.local" \
  -DCAPSTONE_BUILD_MACOS_THIN=ON
<!-- endversions -->
<!-- versions: v4 -->
  -DCMAKE_INSTALL_PREFIX="$HOME/.local"
<!-- endversions -->
cmake --build build --parallel
cmake --install build
```

Add the install prefix to the current shell. The pkg-config path is useful when `pkg-config` is installed.

```sh
export PATH="$HOME/.local/bin:$PATH"
export PKG_CONFIG_PATH="$HOME/.local/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
```

## Windows {#windows}

<!-- versions: v5 v6 -->
Install CMake 3.21 or newer, and Visual Studio with the Desktop development with C++ workload. Run the commands in PowerShell. Change the generator name if your Visual Studio version is different.
<!-- endversions -->
<!-- versions: v4 -->
Install CMake 3.21 through 3.31, and Visual Studio with the Desktop development with C++ workload. Run the commands in PowerShell. Change the generator name if your Visual Studio version is different.
<!-- endversions -->

```powershell
cmake -S . -B build -G "Visual Studio 17 2022" -A x64 `
<!-- versions: v4 -->
  -DCAPSTONE_BUILD_STATIC_RUNTIME=OFF -DCAPSTONE_BUILD_TESTS=OFF `
<!-- endversions -->
  -DCMAKE_INSTALL_PREFIX="$HOME/capstone"
cmake --build build --config Release
cmake --install build --config Release
```

<!-- versions: v5 v6 -->
The default build is static. You can run cstool without a Capstone DLL.
<!-- endversions -->
<!-- versions: v4 -->
Keep `capstone.dll` beside `cstool.exe` in the installed `bin` directory.
<!-- endversions -->

## Verify the installation {#verify}

<!-- versions: v5 v6 -->
On Linux or macOS, run cstool from the install prefix.
<!-- endversions -->
<!-- versions: v4 -->
On Linux, add the shared library directory to `LD_LIBRARY_PATH`. On macOS use `DYLD_LIBRARY_PATH` in the same command.
<!-- endversions -->

```sh
export PATH="$HOME/.local/bin:$PATH"
<!-- versions: v4 -->
export LD_LIBRARY_PATH="$HOME/.local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
<!-- endversions -->
cstool -v
cstool x64 "55 48 89 e5" 1000
```

<!-- versions: v4 v5 -->
The first line of `cstool -v` should match the release shown in the navigation bar. The `x64` example prints two instructions.
<!-- endversions -->
<!-- versions: v6 -->
`cstool -v` prints the numeric version without the Alpha suffix. To identify the exact build, check the source archive tag. The `x64` example prints two instructions.
<!-- endversions -->

```text
1000  55            push	rbp
1001  48 89 e5      mov	rbp, rsp
```

On Windows, use the same commands from PowerShell.

```powershell
$env:Path = "$HOME\capstone\bin;$env:Path"
cstool -v
cstool x64 "55 48 89 e5" 1000
```

On Linux and macOS, check the installed files. The last command is optional and requires `pkg-config`.

```sh
test -f "$HOME/.local/include/capstone/capstone.h"
test -f "$HOME/.local/lib/libcapstone.a"
pkg-config --modversion capstone
```

The last command prints the installed library version when `PKG_CONFIG_PATH` points at the installed `capstone.pc`. On Windows, check `$HOME\capstone\include\capstone\capstone.h` and `$HOME\capstone\lib\capstone.lib`.

## Installed files {#layout}

<!-- versions: v5 v6 -->
A static Unix installation has this layout.
<!-- endversions -->
<!-- versions: v4 -->
This is the default layout on Linux. On macOS the shared library is named `libcapstone.dylib`.
<!-- endversions -->

```text
$HOME/.local/
├── bin/cstool
├── include/capstone/
├── lib/libcapstone.a
<!-- versions: v5 v6 -->
├── lib/pkgconfig/capstone.pc
└── lib/cmake/capstone/
<!-- endversions -->
<!-- versions: v4 -->
├── lib/libcapstone.so
└── lib/pkgconfig/capstone.pc
<!-- endversions -->
```

The Windows prefix uses the same structure with `bin/cstool.exe`, `include/capstone/`, and `lib/capstone.lib`.

## Shared libraries {#shared}

<!-- versions: v5 -->
On Linux or macOS, add `-DBUILD_SHARED_LIBS=ON` to the configure command to install `libcapstone.so` or `libcapstone.dylib` as well. Programs then need the library directory at run time.
<!-- endversions -->
<!-- versions: v4 -->
The default installation includes both libraries. For a static library alone, configure with `-DCAPSTONE_BUILD_SHARED=OFF`. This also disables cstool. To run programs linked against the shared library on Linux, set
<!-- endversions -->
<!-- versions: v6 -->
On Linux or macOS, add `-DCAPSTONE_BUILD_SHARED_LIBS=ON` to the configure command to install `libcapstone.so` or `libcapstone.dylib` as well. Programs then need the library directory at run time.
<!-- endversions -->

```sh
export LD_LIBRARY_PATH="$HOME/.local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

On macOS, use `DYLD_LIBRARY_PATH` instead. On Windows, keep `capstone.dll` in the same directory as the executable or add its directory to `PATH`.
