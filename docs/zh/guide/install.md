# 安装

从源码编译可以安装 C 头文件、静态库和命令行工具 [cstool](./cstool.md)。如果只用 [Python 绑定](./python.md#install)，可以先用 pip 安装。预编译的 wheel 包已包含原生库。

<!-- versions: v5 v6 -->
以下命令将 Capstone 安装到当前用户目录。编译需要 C 和 C++ 编译器以及 CMake 3.15 或更高版本。
<!-- endversions -->
<!-- versions: v4 -->
准备好 C 和 C++ 编译器，并使用 CMake 3.21 至 3.31。CMake 4 已移除构建脚本依赖的旧策略。以下命令将 Capstone 安装到当前用户目录。
<!-- endversions -->

先[下载源码压缩包](https://github.com/capstone-engine/capstone/archive/refs/tags/@capstone-tag@.zip)并解压。以下构建命令都在解压后的源码根目录运行，该目录下应有 `CMakeLists.txt`。

## Linux {#linux}

在 Debian 或 Ubuntu 上，可以用以下命令安装构建工具。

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
以下命令构建静态库。默认会编译全部架构，同时生成 cstool。
<!-- endversions -->
<!-- versions: v4 -->
保留静态库和动态库的默认设置。只有启用 `CAPSTONE_BUILD_SHARED` 才会生成 cstool。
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

Capstone 使用 `GNUInstallDirs`。部分发行版会把库装到 `lib64` 而不是 `lib`，后面用到库路径时按 `$HOME/.local` 下的实际目录调整。

设置当前终端的搜索路径，方便直接运行 `cstool` 和查询 `pkg-config` 元数据。

```sh
export PATH="$HOME/.local/bin:$PATH"
export PKG_CONFIG_PATH="$HOME/.local/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
```

## macOS {#macos}

<!-- versions: v5 v6 -->
安装 Xcode 命令行工具，再用 Homebrew 安装 CMake。
<!-- endversions -->
<!-- versions: v4 -->
安装命令行工具。用 Python 虚拟环境单独安装 CMake，避免影响系统已有版本。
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

下面的命令只构建当前 Mac 使用的架构。需要 universal2 时，去掉 `CAPSTONE_BUILD_MACOS_THIN`。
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

设置当前终端的搜索路径。第二行供 `pkg-config` 查找库信息。

```sh
export PATH="$HOME/.local/bin:$PATH"
export PKG_CONFIG_PATH="$HOME/.local/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
```

## Windows {#windows}

<!-- versions: v5 v6 -->
安装 CMake 3.21 或更高版本，以及带有“使用 C++ 的桌面开发”工作负载的 Visual Studio。在 PowerShell 中运行下面的命令。Visual Studio 版本不同时，替换生成器名称。
<!-- endversions -->
<!-- versions: v4 -->
安装 CMake 3.21 至 3.31，以及带有“使用 C++ 的桌面开发”工作负载的 Visual Studio。在 PowerShell 中运行下面的命令。Visual Studio 版本不同时，替换生成器名称。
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
默认构建静态库，运行 cstool 时不需要 Capstone 的 DLL。
<!-- endversions -->
<!-- versions: v4 -->
将 `capstone.dll` 与 `cstool.exe` 放在安装目录的 `bin` 子目录下。
<!-- endversions -->

## 验证安装 {#verify}

<!-- versions: v5 v6 -->
Linux 和 macOS 下，从安装目录运行 cstool。
<!-- endversions -->
<!-- versions: v4 -->
Linux 下将动态库目录加入 `LD_LIBRARY_PATH`。macOS 下把命令中的变量名换成 `DYLD_LIBRARY_PATH`。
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
`cstool -v` 的第一行应与页面顶部的版本号一致。用 `x64` 解码上面的字节会得到两条指令。
<!-- endversions -->
<!-- versions: v6 -->
`cstool -v` 只显示数字版本号，省略了 Alpha 后缀。要确认具体发行版，请核对源码包的标签。上面的 `x64` 示例会输出两条指令。
<!-- endversions -->

```text
1000  55            push	rbp
1001  48 89 e5      mov	rbp, rsp
```

Windows 下在 PowerShell 中运行同样的命令。

```powershell
$env:Path = "$HOME\capstone\bin;$env:Path"
cstool -v
cstool x64 "55 48 89 e5" 1000
```

在 Linux 和 macOS 上，前两条命令检查头文件和静态库是否存在。最后一条命令需要 `pkg-config`，未安装时可以跳过。

```sh
test -f "$HOME/.local/include/capstone/capstone.h"
test -f "$HOME/.local/lib/libcapstone.a"
pkg-config --modversion capstone
```

`PKG_CONFIG_PATH` 指向安装好的 `capstone.pc` 时，最后一条命令输出已安装的库版本。Windows 下检查 `$HOME\capstone\include\capstone\capstone.h` 和 `$HOME\capstone\lib\capstone.lib`。

## 安装内容 {#layout}

<!-- versions: v5 v6 -->
Linux 和 macOS 上的静态库安装目录如下。
<!-- endversions -->
<!-- versions: v4 -->
以下是 Linux 的默认安装目录。macOS 上的动态库名为 `libcapstone.dylib`。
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

Windows 安装前缀的结构相同，对应 `bin/cstool.exe`、`include/capstone/` 和 `lib/capstone.lib`。

## 动态库 {#shared}

<!-- versions: v5 -->
需要动态库时，在 Linux 或 macOS 的 CMake 配置命令中加上 `-DBUILD_SHARED_LIBS=ON`，安装结果会同时包含 `libcapstone.so` 或 `libcapstone.dylib`。运行程序前要让系统找到库目录。
<!-- endversions -->
<!-- versions: v4 -->
默认同时安装两种库。只需要静态库时，可以配置 `-DCAPSTONE_BUILD_SHARED=OFF`，此时也不会生成 cstool。Linux 下运行依赖动态库的程序前，先设置库目录。
<!-- endversions -->
<!-- versions: v6 -->
需要动态库时，在 Linux 或 macOS 的 CMake 配置命令中加上 `-DCAPSTONE_BUILD_SHARED_LIBS=ON`，安装结果会同时包含 `libcapstone.so` 或 `libcapstone.dylib`。运行程序前要让系统找到库目录。
<!-- endversions -->

```sh
export LD_LIBRARY_PATH="$HOME/.local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

macOS 使用 `DYLD_LIBRARY_PATH`。Windows 下把 `capstone.dll` 放在可执行文件旁边，或把所在目录加入 `PATH`。
