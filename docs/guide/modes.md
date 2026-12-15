# Architectures and modes

The same bytes can represent different instructions in different modes. Choose the architecture and mode of the code you are decoding, even when they differ from those of your computer.

The tables pair the constants accepted by [cs_open](../api/engine.md#cs-open) in C and [Cs](../python/engine.md#cs) in Python with the corresponding [cstool](./cstool.md) names. An unsupported mode flag can cause `CS_ERR_MODE`. A supported mode can still be wrong for your bytes.

## x86 {#x86}

Use `CS_ARCH_X86` as the architecture.

| Width | API mode | cstool |
| --- | --- | --- |
| 16-bit | `CS_MODE_16` | `x16` |
| 32-bit | `CS_MODE_32` | `x32` |
| 64-bit | `CS_MODE_64` | `x64` |

x86 is little-endian. The three modes decode the same bytes differently because the operand width and the meaning of prefix bytes change.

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

In 64-bit mode, `48` is a REX prefix and belongs to the following instruction. In 16-bit and 32-bit modes, it is a complete `dec` instruction.

<!-- versions: v4 v5 -->
The `x16att`, `x32att`, and `x64att` names select AT&T syntax. The API equivalent is `CS_OPT_SYNTAX_ATT` through `CS_OPT_SYNTAX`.
<!-- endversions -->
<!-- versions: v6 -->
The `x16+att`, `x32+att`, and `x64+att` names select AT&T syntax. The API equivalent is `CS_OPT_SYNTAX_ATT` through `CS_OPT_SYNTAX`.
<!-- endversions -->

## ARM {#arm}

Use `CS_ARCH_ARM` as the architecture.

| Encoding | API mode | cstool |
| --- | --- | --- |
| A32 | `CS_MODE_ARM` | `arm` |
<!-- versions: v4 v5 -->
| T32, including Thumb-2 | `CS_MODE_THUMB` | `thumb` |
| Cortex-M | `CS_MODE_THUMB \| CS_MODE_MCLASS` | `cortexm` |
| ARMv8 A32 | `CS_MODE_ARM \| CS_MODE_V8` | `armv8` |
<!-- endversions -->
<!-- versions: v6 -->
| T32, including Thumb-2 | `CS_MODE_THUMB` | `arm+thumb` |
| Cortex-M | `CS_MODE_THUMB \| CS_MODE_MCLASS` | `arm+thumb+m` |
| ARMv8 A32 | `CS_MODE_ARM \| CS_MODE_V8` | See note below |
<!-- endversions -->
| Big-endian A32 | `CS_MODE_ARM \| CS_MODE_BIG_ENDIAN` | `armbe` |

The same bytes can form valid instructions in both A32 and Thumb. Here one A32 instruction becomes two Thumb instructions.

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
Capstone does not switch between ARM and Thumb while decoding a buffer. Code that interworks between the two needs separate regions, selected from mapping symbols or branch targets. Change the handle mode with `cs_option(handle, CS_OPT_MODE, new_mode)` when the region changes.
<!-- endversions -->
<!-- versions: v6 -->
Choose the mode for each region using mapping symbols or branch targets. Keep separate handles for ARM and Thumb. The ARM backend adds mode bits to the current mask. Once `CS_MODE_THUMB` is set, passing `CS_MODE_ARM` (zero) cannot clear it.

For ARMv8 A32, use `CS_ARCH_ARM` with `CS_MODE_ARM | CS_MODE_V8`. With the bytes above, that combination decodes one `mov`. The command `cstool arm+v8 "00 00 a0 e3"` produces the two Thumb instructions instead.
<!-- endversions -->

<!-- versions: v4 v5 -->
## ARM64 {#arm64}
<!-- endversions -->
<!-- versions: v6 -->
## AArch64 {#arm64}
<!-- endversions -->

<!-- versions: v4 v5 -->
Use `CS_ARCH_ARM64` as the architecture.
<!-- endversions -->
<!-- versions: v6 -->
Use `CS_ARCH_AARCH64` as the architecture.
<!-- endversions -->

| Byte order | API mode | cstool |
| --- | --- | --- |
<!-- versions: v4 v5 -->
| Little-endian | `CS_MODE_LITTLE_ENDIAN` | `arm64` |
| Big-endian | `CS_MODE_BIG_ENDIAN` | `arm64be` |
<!-- endversions -->
<!-- versions: v6 -->
| Little-endian | `CS_MODE_LITTLE_ENDIAN` | `aarch64` |
| Big-endian | `CS_MODE_BIG_ENDIAN` | `aarch64be` |
<!-- endversions -->

<!-- versions: v4 v5 -->
AArch64 has no Thumb mode. The mode only selects the byte order, which is little-endian by default.
<!-- endversions -->
<!-- versions: v6 -->
AArch64 defaults to little-endian. For Thumb code select `arm+thumb` instead.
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

The big-endian form uses the same instruction words with the bytes reversed.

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

Use `CS_ARCH_PPC` as the architecture.

| Width and byte order | API mode | cstool |
| --- | --- | --- |
| 32-bit little-endian | `CS_MODE_32 \| CS_MODE_LITTLE_ENDIAN` | `ppc32` |
| 32-bit big-endian | `CS_MODE_32 \| CS_MODE_BIG_ENDIAN` | `ppc32be` |
| 64-bit little-endian | `CS_MODE_64 \| CS_MODE_LITTLE_ENDIAN` | `ppc64` |
| 64-bit big-endian | `CS_MODE_64 \| CS_MODE_BIG_ENDIAN` | `ppc64be` |

<!-- versions: v5 -->
`cs_open` accepts `CS_MODE_QPX` and `CS_MODE_PS`. For QPX, cstool provides `ppc32qpx`, `ppc32beqpx`, `ppc64qpx` and `ppc64beqpx`. For paired singles, use `ppc32ps` or `ppc32beps`. The header also declares `CS_MODE_SPE` and `CS_MODE_BOOKE`, but either flag causes `cs_open` to return `CS_ERR_MODE`.
<!-- endversions -->
<!-- versions: v4 -->
For QPX instructions add `CS_MODE_QPX`. The corresponding cstool names are `ppc32qpx`, `ppc32beqpx`, `ppc64qpx` and `ppc64beqpx`.
<!-- endversions -->
<!-- versions: v6 -->
To select a processor generation, add `CS_MODE_PWR7`, `CS_MODE_PWR8`, `CS_MODE_PWR9` or `CS_MODE_PWR10`. For example, `ppc64bepwr10` selects big-endian 64-bit Power10.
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

To decode the first example as little-endian, run `cstool ppc32 "01 00 60 38"`. The instruction is still `li r3, 1`.
<!-- versions: v5 v6 -->

## RISC-V {#riscv}

Use `CS_ARCH_RISCV` as the architecture.

| Width | API mode | cstool |
| --- | --- | --- |
| RV32 | `CS_MODE_RISCV32` | `riscv32` |
| RV64 | `CS_MODE_RISCV64` | `riscv64` |
<!-- endversions -->
<!-- versions: v5 -->
| Compressed instructions | add `CS_MODE_RISCVC` | enabled by both names |

Capstone decodes RISC-V instructions in little-endian order. The `CS_MODE_RISCVC` flag enables 16-bit compressed instructions in both RV32 and RV64.

<!-- endversions -->
<!-- versions: v6 -->
| Compressed instructions | add `CS_MODE_RISCV_C` | enabled by both names |

Capstone decodes RISC-V instructions in little-endian order. The `CS_MODE_RISCV_C` flag enables 16-bit compressed instructions in both RV32 and RV64.

<!-- endversions -->
<!-- versions: v5 v6 -->
```sh
cstool riscv64 "03 35 05 00"
```

```text
 0  03 35 05 00  ld	a0, 0(a0)
```

`ld` is an RV64 instruction. The same bytes in RV32 mode do not decode.

```sh
cstool riscv32 "03 35 05 00"
```

```text
ERROR: invalid assembly code
```

Compressed instructions decode when the compressed mode is enabled.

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
