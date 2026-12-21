# Capstone

Capstone 是一个反汇编引擎。传入机器码，指定架构、模式和起始地址，就能得到每条指令的地址、长度、助记符和操作数。

<!-- versions: v4 v5 -->
[发行说明](https://github.com/capstone-engine/capstone/releases/tag/@capstone-tag@)
<!-- endversions -->
<!-- versions: v6 -->
本指南适用于 Capstone 预发布版。正式发布前，接口仍可能调整。具体改动见[发行说明](https://github.com/capstone-engine/capstone/releases/tag/@capstone-tag@)。
<!-- endversions -->

## 解码两条指令 {#decode}

[安装 cstool](./guide/install.md) 后，试着解码下面这段 x86-64 机器码。只要编译时启用了 x86 后端，在其他架构的机器上也能运行这条命令。

```sh
cstool x64 4889d84883c005 1000
```

```text
1000  48 89 d8     mov  rax, rbx
1003  48 83 c0 05  add  rax, 5
```

`x64` 选择 x86 的 64 位模式。末尾的 `1000` 指定首字节的地址为 `0x1000`。第一条指令占 3 个字节，因此第二条从 `0x1003` 开始。Capstone 只用这个地址标注和解释传入的字节，不会去读该地址上的内存。

## 在程序里使用 Capstone {#library}

[C](./guide/c.md)、[C++](./guide/iterator.md) 和 [Python](./guide/python.md) 示例都使用上面这 7 个字节。想知道 `add` 除了 `rax` 还会修改哪些寄存器，可以接着看[寄存器读写](./guide/registers.md)。

如果结果和预期不符，先检查[架构与模式](./guide/modes.md)。例如，在 x86 的 32 位模式下，开头的 `48` 会单独解码为 `dec eax`。

查找某个函数、参数或返回值，请参阅 [C API 函数索引](./api/)。
