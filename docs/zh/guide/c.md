# 用 C 反汇编

在 C 程序中反汇编一段机器码，先用 [cs_open](../api/engine.md#cs-open) 为目标架构打开句柄，再把字节传给 [cs_disasm](../api/disassembly.md#cs-disasm)。函数返回解出的指令条数，通过最后一个参数写回结果数组的首地址。

[安装头文件和静态库](./install.md)后，将下面的 x86-64 示例保存为 `decode.c`。

<<< @/../examples/decode.c

## 编译运行 {#build}

Linux 和 macOS 下，以下命令沿用安装指南中的安装路径。如果 CMake 把库装在了 `lib64`，请把命令里的 `lib` 改成 `lib64`。

```sh
cc -std=c99 -I"$HOME/.local/include" decode.c "$HOME/.local/lib/libcapstone.a" -o decode
./decode
```

Windows 下，打开 Visual Studio 的开发者 PowerShell，选择与编译 Capstone 时相同的目标架构。

```powershell
cl /nologo /MD /I"$HOME/capstone/include" decode.c "$HOME/capstone/lib/capstone.lib"
.\decode.exe
```

两种编译方式生成的程序都会输出以下两条指令。

<<< @/../examples/decode.txt

## 判断输入是否已全部解码 {#consumed}

`sizeof(code)` 表示输入的字节数。`cs_disasm` 接下来的两个参数分别指定起始地址和最多解码多少条指令。条数设为 `0` 时，只要还有可解码的指令，Capstone 就会继续读下去。

试着删掉最后一个字节 `0x05`。这时第二条指令缺少立即数，但第一条指令仍然完整，所以 `cs_disasm` 返回 `1`。程序打印第一条指令后，会提示 `Stopped at byte 3`。

遇到这种情况，[cs_errno](../api/engine.md#cs-errno) 仍可能返回 `CS_ERR_OK`。要知道实际读了多少字节，可以像示例中那样累加每条指令的长度。

## 释放结果 {#release}

调用 [cs_free](../api/disassembly.md#cs-free) 时，传入 `cs_disasm` 返回的指令条数。先释放数组，再关闭句柄。如果每次只需要处理一条指令，可以用[迭代接口](./iterator.md)复用同一块内存。
