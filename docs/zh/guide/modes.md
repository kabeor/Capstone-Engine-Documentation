# 架构与模式

同一段字节在不同模式下可能解出完全不同的指令。选择架构和模式时，应以这段机器码的实际编码为准，即使运行 Capstone 的机器使用了另一种架构。

下表列出 C 的 [cs_open](../api/engine.md#cs-open) 和 Python 的 [Cs](../python/engine.md#cs) 使用的常量，以及对应的 [cstool](./cstool.md) 模式名。后端拒绝某个模式标志时会报告 `CS_ERR_MODE`，但成功创建解码器也不能保证模式选对了。

## x86 {#x86}

架构参数为 `CS_ARCH_X86`。

| 位宽 | API 模式 | cstool |
| --- | --- | --- |
| 16 位 | `CS_MODE_16` | `x16` |
| 32 位 | `CS_MODE_32` | `x32` |
| 64 位 | `CS_MODE_64` | `x64` |

x86 使用小端序。同一段字节在三种模式下结果不同，因为操作数宽度和前缀字节的含义都会变化。

```sh
cstool x16 "48 89 e5"
```

```text
 0  48            dec	ax
 1  89 e5         mov	bp, sp
```

```sh
cstool x32 "48 89 e5"
```

```text
 0  48            dec	eax
 1  89 e5         mov	ebp, esp
```

```sh
cstool x64 "48 89 e5"
```

```text
 0  48 89 e5      mov	rbp, rsp
```

64 位模式下，`48` 是 REX 前缀，属于后面的指令。16 位和 32 位模式下，它本身就是一条 `dec` 指令。

<!-- versions: v4 v5 -->
`x16att`、`x32att` 和 `x64att` 使用 AT&T 语法。API 中对应的做法是通过 `CS_OPT_SYNTAX` 设置 `CS_OPT_SYNTAX_ATT`。
<!-- endversions -->
<!-- versions: v6 -->
`x16+att`、`x32+att` 和 `x64+att` 使用 AT&T 语法。API 中对应的做法是通过 `CS_OPT_SYNTAX` 设置 `CS_OPT_SYNTAX_ATT`。
<!-- endversions -->

## ARM {#arm}

架构参数为 `CS_ARCH_ARM`。

| 编码 | API 模式 | cstool |
| --- | --- | --- |
| A32 | `CS_MODE_ARM` | `arm` |
<!-- versions: v4 v5 -->
| T32，包含 Thumb-2 | `CS_MODE_THUMB` | `thumb` |
| Cortex-M | `CS_MODE_THUMB \| CS_MODE_MCLASS` | `cortexm` |
| ARMv8 的 A32 编码 | `CS_MODE_ARM \| CS_MODE_V8` | `armv8` |
<!-- endversions -->
<!-- versions: v6 -->
| T32，包含 Thumb-2 | `CS_MODE_THUMB` | `arm+thumb` |
| Cortex-M | `CS_MODE_THUMB \| CS_MODE_MCLASS` | `arm+thumb+m` |
| ARMv8 的 A32 编码 | `CS_MODE_ARM \| CS_MODE_V8` | 见下文 |
<!-- endversions -->
| 大端 A32 | `CS_MODE_ARM \| CS_MODE_BIG_ENDIAN` | `armbe` |

同一段字节在 A32 和 Thumb 模式下都可能合法。下面这 4 个字节在 A32 下是一条指令，在 Thumb 下则是两条。

```sh
cstool arm "00 00 a0 e3"
```

```text
 0  00 00 a0 e3  mov	r0, #0
```

```sh
<!-- versions: v4 v5 -->
cstool thumb "00 00 a0 e3"
<!-- endversions -->
<!-- versions: v6 -->
cstool arm+thumb "00 00 a0 e3"
<!-- endversions -->
```

```text
 0  00 00  movs	r0, r0
<!-- versions: v4 v5 -->
 2  a0 e3  b	#0x746
<!-- endversions -->
<!-- versions: v6 -->
 2  a0 e3  b	0x746
<!-- endversions -->
```

<!-- versions: v4 v5 -->
Capstone 不会在解码一个缓冲区时自动切换 ARM 和 Thumb。互相调用的代码需要按映射符号或分支目标划分区域，在区域切换时用 `cs_option(handle, CS_OPT_MODE, new_mode)` 改变句柄模式。
<!-- endversions -->
<!-- versions: v6 -->
先根据映射符号或分支目标划分代码区域，再分别用 ARM 和 Thumb 句柄解码。ARM 后端会累加模式位。一旦启用 `CS_MODE_THUMB`，再传入值为零的 `CS_MODE_ARM` 也无法清除这个标志。

解码 ARMv8 A32 时，架构选 `CS_ARCH_ARM`，模式用 `CS_MODE_ARM | CS_MODE_V8`。按此配置，前面的四个字节会解码为一条 `mov`。对同一串字节运行 `cstool arm+v8 "00 00 a0 e3"`，得到的却是上面两条 Thumb 指令。
<!-- endversions -->

<!-- versions: v4 v5 -->
## ARM64 {#arm64}
<!-- endversions -->
<!-- versions: v6 -->
## AArch64 {#arm64}
<!-- endversions -->

<!-- versions: v4 v5 -->
架构参数为 `CS_ARCH_ARM64`。
<!-- endversions -->
<!-- versions: v6 -->
架构参数为 `CS_ARCH_AARCH64`。
<!-- endversions -->

| 字节序 | API 模式 | cstool |
| --- | --- | --- |
<!-- versions: v4 v5 -->
| 小端 | `CS_MODE_LITTLE_ENDIAN` | `arm64` |
| 大端 | `CS_MODE_BIG_ENDIAN` | `arm64be` |
<!-- endversions -->
<!-- versions: v6 -->
| 小端 | `CS_MODE_LITTLE_ENDIAN` | `aarch64` |
| 大端 | `CS_MODE_BIG_ENDIAN` | `aarch64be` |
<!-- endversions -->

<!-- versions: v4 v5 -->
AArch64 没有 Thumb 模式。模式只选择字节序，默认是小端。
<!-- endversions -->
<!-- versions: v6 -->
AArch64 默认为小端。解码 Thumb 指令时，请选择 `arm+thumb`。
<!-- endversions -->

```sh
<!-- versions: v4 v5 -->
cstool arm64 "fd 7b bf a9 fd 03 00 91"
<!-- endversions -->
<!-- versions: v6 -->
cstool aarch64 "fd 7b bf a9 fd 03 00 91"
<!-- endversions -->
```

```text
 0  fd 7b bf a9  stp	x29, x30, [sp, #-0x10]!
 4  fd 03 00 91  mov	x29, sp
```

大端形式使用相同的指令字，但字节顺序相反。

```sh
<!-- versions: v4 v5 -->
cstool arm64be "a9 bf 7b fd 91 00 03 fd"
<!-- endversions -->
<!-- versions: v6 -->
cstool aarch64be "a9 bf 7b fd 91 00 03 fd"
<!-- endversions -->
```

```text
 0  a9 bf 7b fd  stp	x29, x30, [sp, #-0x10]!
 4  91 00 03 fd  mov	x29, sp
```

## PowerPC {#ppc}

架构参数为 `CS_ARCH_PPC`。

| 位宽和字节序 | API 模式 | cstool |
| --- | --- | --- |
| 32 位小端 | `CS_MODE_32 \| CS_MODE_LITTLE_ENDIAN` | `ppc32` |
| 32 位大端 | `CS_MODE_32 \| CS_MODE_BIG_ENDIAN` | `ppc32be` |
| 64 位小端 | `CS_MODE_64 \| CS_MODE_LITTLE_ENDIAN` | `ppc64` |
| 64 位大端 | `CS_MODE_64 \| CS_MODE_BIG_ENDIAN` | `ppc64be` |

<!-- versions: v5 -->
`cs_open` 接受 `CS_MODE_QPX` 和 `CS_MODE_PS`。cstool 的 QPX 模式有 `ppc32qpx`、`ppc32beqpx`、`ppc64qpx` 和 `ppc64beqpx`。成对单精度指令可用 `ppc32ps` 或 `ppc32beps`。头文件还声明了 `CS_MODE_SPE` 和 `CS_MODE_BOOKE`，但传入其中任一标志，`cs_open` 都会返回 `CS_ERR_MODE`。
<!-- endversions -->
<!-- versions: v4 -->
解码 QPX 指令时加上 `CS_MODE_QPX`。对应的 cstool 参数为 `ppc32qpx`、`ppc32beqpx`、`ppc64qpx` 和 `ppc64beqpx`。
<!-- endversions -->
<!-- versions: v6 -->
要指定处理器代际，可以加上 `CS_MODE_PWR7`、`CS_MODE_PWR8`、`CS_MODE_PWR9` 或 `CS_MODE_PWR10`。例如，`ppc64bepwr10` 选择大端的 64 位 Power10。
<!-- endversions -->

```sh
cstool ppc32be "38 60 00 01"
```

```text
 0  38 60 00 01  li	r3, 1
```

```sh
cstool ppc64be "7c 08 02 a6"
```

```text
 0  7c 08 02 a6  mflr	r0
```

第一个例子改用小端序时，运行 `cstool ppc32 "01 00 60 38"`，结果仍为 `li r3, 1`。
<!-- versions: v5 v6 -->

## RISC-V {#riscv}

架构参数为 `CS_ARCH_RISCV`。

| 位宽 | API 模式 | cstool |
| --- | --- | --- |
| RV32 | `CS_MODE_RISCV32` | `riscv32` |
| RV64 | `CS_MODE_RISCV64` | `riscv64` |
<!-- endversions -->
<!-- versions: v5 -->
| 压缩指令 | 加上 `CS_MODE_RISCVC` | 两个名称默认启用 |

Capstone 按小端序解码 RISC-V 指令。RV32 和 RV64 都可以通过 `CS_MODE_RISCVC` 启用 16 位压缩指令。

<!-- endversions -->
<!-- versions: v6 -->
| 压缩指令 | 加上 `CS_MODE_RISCV_C` | 两个名称默认启用 |

Capstone 按小端序解码 RISC-V 指令。RV32 和 RV64 都可以通过 `CS_MODE_RISCV_C` 启用 16 位压缩指令。

<!-- endversions -->
<!-- versions: v5 v6 -->
```sh
cstool riscv64 "03 35 05 00"
```

```text
 0  03 35 05 00  ld	a0, 0(a0)
```

`ld` 是 RV64 指令，同一段字节在 RV32 模式下不能解码。

```sh
cstool riscv32 "03 35 05 00"
```

```text
ERROR: invalid assembly code
```

启用压缩模式后，16 位指令也能解码。

```sh
cstool riscv64 "05 45"
```

<!-- endversions -->
<!-- versions: v5 -->
```text
 0  05 45         c.li	a0, 1
```
<!-- endversions -->
<!-- versions: v6 -->
```text
 0  05 45    li	a0, 1
```
<!-- endversions -->
