# 用 C++ 逐条解码

如果每条指令只需处理一次，可以让所有指令复用同一个 `cs_insn` 对象，省去存放整批结果的数组。下面的 C++ 示例循环调用 C 接口 [cs_disasm_iter](../api/disassembly.md#cs-disasm-iter)。每次解码成功，函数都会写入当前指令，并把读取位置移到下一条指令。

<<< @/../examples/iterate.cpp

## 编译示例 {#build}

[安装静态库](./install.md)后，在[文档仓库](https://github.com/kabeor/Capstone-Engine-Documentation)根目录运行以下命令。这里的 [CMake 工程](https://github.com/kabeor/Capstone-Engine-Documentation/blob/master/examples/CMakeLists.txt)会同时编译 `decode.c`、`iterate.cpp` 和 `skipdata.c`。

```sh
cmake -S examples -B build -DCMAKE_PREFIX_PATH="$HOME/.local"
cmake --build build
./build/iterate
```

使用 Visual Studio 生成器时，在 PowerShell 中运行以下命令。

```powershell
cmake -S examples -B build -DCMAKE_PREFIX_PATH="$HOME/capstone"
cmake --build build --config Release
.\build\Release\iterate.exe
```

输出与 [C 示例](./c.md)相同。

<<< @/../examples/decode.txt

## 跟踪解码位置 {#cursor}

每次解码成功后，函数都会更新三个变量。此时 `insn->address` 是刚解出的指令地址，`address` 已经指向下一条指令。

| 刚解出的指令 | `cursor - code` | 剩余字节数 `left` | `address` |
| --- | ---: | ---: | ---: |
| `mov rax, rbx` | 3 | 4 | `0x1003` |
| `add rax, 5` | 7 | 0 | `0x1007` |

函数返回 `false` 时，循环结束。如果 `left` 为零，说明输入已经用完。否则，可以检查 `cursor` 指向的字节，再决定是否[跳过数据](./skipdata.md)。

[cs_malloc](../api/disassembly.md#cs-malloc) 只分配一条指令所需的空间。下次调用会复用这块空间，所以需要保留的字段要提前复制。如果要查看指令详情，请在调用 `cs_malloc` 前启用详情选项。只复制 `cs_insn` 结构体时，副本的 `detail` 指针仍然指向原来的内存。
