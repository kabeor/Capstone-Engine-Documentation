# 使用 cstool

`cstool` 是 Capstone 自带的命令行工具，用来把十六进制字节串反汇编成汇编指令，每条指令占一行。

## 语法 {#syntax}

```text
cstool -v
<!-- versions: v4 v5 -->
cstool [-d] [-s] [-u] <架构+模式> <十六进制字节> [起始地址]
<!-- endversions -->
<!-- versions: v6 -->
cstool [-d] [-r] [-a] [-s] [-u] <架构+模式> <十六进制字节> [起始地址]
<!-- endversions -->
```

架构和模式参数决定使用哪个解码器以及初始模式。起始地址使用十六进制，默认是 0。字节串可以带空格或常见分隔符，`"90 91"`、`"0x90 0x91"`、`"\x90\x91"`、`"90,91"` 和 `"90;91"` 都表示同样的两个字节。

| 选项 | 作用 |
| --- | --- |
| `-d` | 在每条指令后输出详细信息 |
<!-- versions: v6 -->
| `-r` | 显示别名所对应的原始指令详情 |
| `-a` | 优先使用 Capstone 提供的寄存器别名 |
<!-- endversions -->
| `-s` | 启用 SKIPDATA 模式 |
| `-u` | 无符号显示立即数 |
| `-v` | 输出版本和已启用的后端 |
<!-- versions: v6 -->

模式和语法选项用 `+` 接在架构名后。例如，`arm+thumb` 选择 Thumb 模式，`x64+att` 选择 AT&T 语法。
<!-- endversions -->

## 输出 {#output}

```sh
cstool x64 4889d84883c005 1000
```

```text
1000  48 89 d8      mov	rax, rbx
1003  48 83 c0 05   add	rax, 5
```

第一列是指令地址，使用十六进制且不带 `0x` 前缀。第二列是指令字节，后面是助记符和操作数。地址只用来标注传入的字节，Capstone 不会读取该地址所在的内存。

<!-- versions: v5 v6 -->
x86 会把字节列补齐到 16 字节，RISC-V 补齐到 4 字节，SystemZ 补齐到 6 字节。指令长度变化时，后面的文本仍能对齐。
<!-- endversions -->
<!-- versions: v4 -->
输出 x86 指令时，cstool 会把字节列补齐到 16 字节，使助记符对齐。
<!-- endversions -->

## 指令详情 {#details}

加上 `-d` 后，每条指令后面会输出结构化信息。字段随架构变化。

```sh
cstool -d x64 "48 8b 05 10 00 00 00"
```

```text
<!-- versions: v5 v6 -->
 0  48 8b 05 10 00 00 00  mov	rax, qword ptr [rip + 0x10]
	ID: 460 (mov)
<!-- endversions -->
<!-- versions: v4 -->
 0  48 8b 05 10 00 00 00    mov	rax, qword ptr [rip + 0x10]
	ID: 449 (mov)
<!-- endversions -->
	Prefix:0x00 0x00 0x00 0x00
	Opcode:0x8b 0x00 0x00 0x00
	rex: 0x48
	addr_size: 8
	modrm: 0x5
	disp: 0x10
	sib: 0x0
	op_count: 2
		operands[0].type: REG = rax
		operands[0].size: 8
		operands[0].access: WRITE
		operands[1].type: MEM
			operands[1].mem.base: REG = rip
			operands[1].mem.disp: 0x10
		operands[1].size: 8
		operands[1].access: READ
	Registers read: rip
	Registers modified: rax
```

下标为 1 的操作数是内存操作数，基址寄存器为 `rip`，位移量为 `0x10`。用 Python 计算地址的方法见[内存操作数](./operands.md)。

## 立即数 {#immediates}

`-u` 改变有符号立即数的显示方式，编码字节不变。

```sh
cstool x32 "83 c0 ff"
cstool -u x32 "83 c0 ff"
```

```text
 0  83 c0 ff      add	eax, -1
 0  83 c0 ff      add	eax, 0xffffffff
```

两行显示的是同一个立即数。用 32 位补码表示时，`-1` 对应 `0xffffffff`。

## SKIPDATA 模式 {#skipdata}

遇到无法解码的字节时，`-s` 会把跳过的字节显示为 `.byte` 伪指令，然后继续解码。

```sh
cstool -s x32 "90 f0 90"
```

```text
 0  90            nop
 1  f0            .byte	0xf0
 2  90            nop
```

默认跳过长度由架构决定。[跳过数据](./skipdata.md)介绍了具体行为、各架构的默认长度和回调接口。

## 版本与后端 {#version}

```sh
cstool -v
```

<!-- versions: v4 v5 -->
第一行显示版本号，第二行列出构建时启用的后端，例如 `x86=1 arm=1 arm64=1`。配置时关闭的后端不会出现在这一行，也不能作为 `架构+模式` 参数使用。
<!-- endversions -->
<!-- versions: v6 -->
第一行显示版本号，第二行列出构建时启用的后端，例如 `x86=1 arm=1 aarch64=1`。配置时关闭的后端不会出现在这一行，也不能作为 `架构+模式` 参数使用。
<!-- endversions -->

可用的模式名称和对应的 API 常量见[架构与模式](./modes.md)。
