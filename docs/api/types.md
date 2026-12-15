# Data types

The C API uses a [handle](#csh) to keep decoder settings and a [cs_insn](#cs-insn) record to hold each result. Enable instruction detail to access [cs_detail](#cs-detail), which contains register and group IDs and data specific to the selected architecture.

Use the definitions in `<capstone/capstone.h>` from the library you link against. This matters particularly when reproducing the structure layout in another language.

The configuration structures are [cs_opt_mnem](./options.md#cs-opt-mnem), [cs_opt_skipdata](./options.md#skipdata-fields) and [cs_opt_mem](./options.md#memory-fields).

## csh

```c
<!-- versions: v4 v5 -->
typedef size_t csh;
<!-- endversions -->
<!-- versions: v6 -->
typedef uintptr_t csh;
<!-- endversions -->
```

An opaque engine handle. Pass its address to [cs_open](./engine.md#cs-open) and [cs_close](./engine.md#cs-close), and its value to operations on an open engine. Copying the value shares the same state. Open separate handles for independent settings.

## cs_arch

<!-- versions: v4 v5 -->
Selects a backend. For instance, `CS_ARCH_X86` covers 16-, 32- and 64-bit x86, while `CS_ARCH_ARM` and `CS_ARCH_ARM64` select separate backends. The value `CS_ARCH_ALL` is a [capability query](./engine.md#cs-support). `CS_ARCH_MAX` marks the upper bound of individual architecture IDs.
<!-- endversions -->
<!-- versions: v6 -->
Selects a backend. For instance, `CS_ARCH_X86` covers 16-, 32- and 64-bit x86, while `CS_ARCH_ARM` and `CS_ARCH_AARCH64` select separate backends. The value `CS_ARCH_ALL` is a [capability query](./engine.md#cs-support). `CS_ARCH_MAX` marks the upper bound of individual architecture IDs.
<!-- endversions -->

## cs_mode

A set of flags whose interpretation depends on `cs_arch`. Combine compatible flags with bitwise OR. Some constants share a value across architectures. Both `CS_MODE_LITTLE_ENDIAN` and `CS_MODE_ARM` are zero, so OR-ing either into an existing mask cannot clear an earlier flag.

| Target | Architecture | Mode |
| --- | --- | --- |
| x86-64 | `CS_ARCH_X86` | `CS_MODE_64` |
| Thumb, little-endian | `CS_ARCH_ARM` | `CS_MODE_THUMB` |
<!-- versions: v4 v5 -->
| AArch64, little-endian | `CS_ARCH_ARM64` | `CS_MODE_LITTLE_ENDIAN` |
<!-- endversions -->
<!-- versions: v6 -->
| AArch64, little-endian | `CS_ARCH_AARCH64` | `CS_MODE_LITTLE_ENDIAN` |
<!-- endversions -->
| MIPS32, big-endian | `CS_ARCH_MIPS` | `CS_MODE_MIPS32` OR `CS_MODE_BIG_ENDIAN` |
<!-- versions: v5 -->
| RV64 with compressed instructions | `CS_ARCH_RISCV` | `CS_MODE_RISCV64` OR `CS_MODE_RISCVC` |
<!-- endversions -->
<!-- versions: v6 -->
| RV64 with compressed instructions | `CS_ARCH_RISCV` | `CS_MODE_RISCV64` OR `CS_MODE_RISCV_C` |
<!-- endversions -->

## cs_insn

A record produced by [batch or iterative disassembly](./disassembly.md). The fixed-size arrays belong to the record.

| Field | Type | Meaning and availability |
| --- | --- | --- |
| `id` | `unsigned int` | Instruction ID for the current architecture. [Skipped records](../guide/skipdata.md#behavior) and the EVM instruction `STOP` both have ID zero. |
<!-- versions: v6 -->
| `alias_id` | `uint64_t` | Architecture-specific alias ID. Read it only when `is_alias` is true. |
<!-- endversions -->
| `address` | `uint64_t` | Address assigned to the first byte, in the same address space as the starting address passed to the decoder. |
| `size` | `uint16_t` | Number of bytes stored in `bytes`. For an instruction this is its encoded length, independent of operand width. |
<!-- versions: v5 v6 -->
| `bytes` | `uint8_t[24]` | Input bytes in their original order. Read indices `0` through `size - 1`. The array may contain zeros. |
<!-- endversions -->
<!-- versions: v4 -->
| `bytes` | `uint8_t[16]` | Input bytes in their original order. Read indices `0` through `size - 1`. The array may contain zeros. |
<!-- endversions -->
| `mnemonic` | `char[CS_MNEMONIC_SIZE]` | Displayed mnemonic, including any [override](./options.md#cs-opt-mnemonic). The 32-byte buffer includes the string terminator. |
| `op_str` | `char[160]` | Operand text in the selected syntax. Empty when there are no printed operands. For typed values use `detail`. |
<!-- versions: v6 -->
| `is_alias` | `bool` | The decoder recognized an instruction alias. |
| `usesAliasDetails` | `bool` | With detail enabled, the operands describe the alias. If false, they describe the underlying instruction. |
| `illegal` | `bool` | The decoder recognized the encoding but the backend marked it as illegal under the ISA rules. |
<!-- endversions -->
| `detail` | `cs_detail *` | Optional [metadata](#cs-detail). Read only for a decoded instruction with detail enabled. Capstone owns it until the slot is reused or the result is freed. |

<!-- versions: v5 v6 -->
Diet builds leave both text fields empty. A large [skip](./options.md#cs-opt-skipdata-setup) can consume more than 24 bytes. Use the iterator's input cursor to track the full distance in that case.
<!-- endversions -->
<!-- versions: v4 -->
Diet builds leave both text fields empty. Limit a [skip callback](./options.md#cs-opt-skipdata-setup) to 16 bytes per record.
<!-- endversions -->

`CS_INSN_OFFSET(items, position)` returns the address difference from the first record. Its position starts at 1, so `CS_INSN_OFFSET(items, 2)` refers to `items[1]`. Check the array length first.

## cs_detail

Enable detail before decoding. Read `insn->detail` only for a decoded instruction and only when the pointer is non-null. The iterator can retain the pointer when it [skips data](../guide/skipdata.md#behavior).

| Field | Type | Meaning and availability |
| --- | --- | --- |
<!-- versions: v5 -->
| `regs_read` | `uint16_t[MAX_IMPL_R_REGS]` | IDs of registers implicitly read. Use [cs_regs_access](./details.md#cs-regs-access) to include explicit reads. |
| `regs_read_count` | `uint8_t` | Valid entries in `regs_read`, at most 20. Zero leaves no entries to inspect. |
| `regs_write` | `uint16_t[MAX_IMPL_W_REGS]` | IDs of registers implicitly written. For example, x86 `add` updates the flags register. |
| `regs_write_count` | `uint8_t` | Valid entries in `regs_write`, at most 20. This count is independent of `regs_read_count`. |
| `groups` | `uint8_t[MAX_NUM_GROUPS]` | Group IDs. Pass individual values to [cs_group_name](./details.md#cs-group-name). One instruction may belong to several groups. |
| `groups_count` | `uint8_t` | Valid entries in `groups`, at most 8. Zero means the backend reported no groups. |
| `writeback` | `bool` | Set when the backend reports operand writeback, such as updating a base register after a memory access. It does not describe all register writes. |
<!-- endversions -->
<!-- versions: v4 -->
| `regs_read` | `uint16_t[12]` | IDs of registers implicitly read. Use [cs_regs_access](./details.md#cs-regs-access) to include explicit reads. |
| `regs_read_count` | `uint8_t` | Valid entries in `regs_read`, at most 12. Zero leaves no entries to inspect. |
| `regs_write` | `uint16_t[20]` | IDs of registers implicitly written. For example, x86 `add` updates the flags register. |
| `regs_write_count` | `uint8_t` | Valid entries in `regs_write`, at most 20. This count is independent of `regs_read_count`. |
| `groups` | `uint8_t[8]` | Group IDs. Pass individual values to [cs_group_name](./details.md#cs-group-name). One instruction may belong to several groups. |
| `groups_count` | `uint8_t` | Valid entries in `groups`, at most 8. Zero means the backend reported no groups. |
<!-- endversions -->
<!-- versions: v6 -->
| `regs_read` | `uint16_t[MAX_IMPL_R_REGS]` | IDs of registers implicitly read. Use [cs_regs_access](./details.md#cs-regs-access) to include explicit reads. |
| `regs_read_count` | `uint8_t` | Valid entries in `regs_read`, at most 20. Zero leaves no entries to inspect. |
| `regs_write` | `uint16_t[MAX_IMPL_W_REGS]` | IDs of registers implicitly written. For example, x86 `add` updates the flags register. |
| `regs_write_count` | `uint8_t` | Valid entries in `regs_write`, at most 47. This count is independent of `regs_read_count`. |
| `groups` | `uint8_t[MAX_NUM_GROUPS]` | Group IDs. Pass individual values to [cs_group_name](./details.md#cs-group-name). One instruction may belong to several groups. |
| `groups_count` | `uint8_t` | Valid entries in `groups`, at most 16. Zero means the backend reported no groups. |
| `writeback` | `bool` | Set when the backend reports operand writeback, such as updating a base register after a memory access. It does not describe all register writes. |
<!-- endversions -->

### Architecture-specific members {#architecture-members}

The remaining fields share storage in an anonymous union. Choose the member using the architecture passed to [cs_open](./engine.md#cs-open). For example, both ARM and Thumb use `detail->arm`. The mode alone cannot identify the active member.

| Architecture | Member | Type and definition |
| --- | --- | --- |
| `CS_ARCH_ARM` | `arm` | [`cs_arm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/arm.h) |
<!-- versions: v4 v5 -->
| `CS_ARCH_ARM64` | `arm64` | [`cs_arm64`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/arm64.h) |
<!-- endversions -->
<!-- versions: v6 -->
| `CS_ARCH_AARCH64` | `aarch64` | [`cs_aarch64`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/aarch64.h) |
<!-- endversions -->
| `CS_ARCH_MIPS` | `mips` | [`cs_mips`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/mips.h) |
| `CS_ARCH_X86` | `x86` | [`cs_x86`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/x86.h) |
| `CS_ARCH_PPC` | `ppc` | [`cs_ppc`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/ppc.h) |
| `CS_ARCH_SPARC` | `sparc` | [`cs_sparc`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/sparc.h) |
<!-- versions: v4 v5 -->
| `CS_ARCH_SYSZ` | `sysz` | [`cs_sysz`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/systemz.h) |
<!-- endversions -->
<!-- versions: v6 -->
| `CS_ARCH_SYSTEMZ` | `systemz` | [`cs_systemz`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/systemz.h) |
<!-- endversions -->
| `CS_ARCH_XCORE` | `xcore` | [`cs_xcore`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/xcore.h) |
| `CS_ARCH_M68K` | `m68k` | [`cs_m68k`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/m68k.h) |
| `CS_ARCH_TMS320C64X` | `tms320c64x` | [`cs_tms320c64x`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/tms320c64x.h) |
| `CS_ARCH_M680X` | `m680x` | [`cs_m680x`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/m680x.h) |
| `CS_ARCH_EVM` | `evm` | [`cs_evm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/evm.h) |
<!-- versions: v5 -->
| `CS_ARCH_MOS65XX` | `mos65xx` | [`cs_mos65xx`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/mos65xx.h) |
| `CS_ARCH_WASM` | `wasm` | [`cs_wasm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/wasm.h) |
| `CS_ARCH_BPF` | `bpf` | [`cs_bpf`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/bpf.h) |
| `CS_ARCH_RISCV` | `riscv` | [`cs_riscv`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/riscv.h) |
| `CS_ARCH_SH` | `sh` | [`cs_sh`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/sh.h) |
| `CS_ARCH_TRICORE` | `tricore` | [`cs_tricore`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/tricore.h) |
<!-- endversions -->
<!-- versions: v6 -->
| `CS_ARCH_MOS65XX` | `mos65xx` | [`cs_mos65xx`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/mos65xx.h) |
| `CS_ARCH_WASM` | `wasm` | [`cs_wasm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/wasm.h) |
| `CS_ARCH_BPF` | `bpf` | [`cs_bpf`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/bpf.h) |
| `CS_ARCH_RISCV` | `riscv` | [`cs_riscv`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/riscv.h) |
| `CS_ARCH_SH` | `sh` | [`cs_sh`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/sh.h) |
| `CS_ARCH_TRICORE` | `tricore` | [`cs_tricore`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/tricore.h) |
| `CS_ARCH_ALPHA` | `alpha` | [`cs_alpha`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/alpha.h) |
| `CS_ARCH_HPPA` | `hppa` | [`cs_hppa`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/hppa.h) |
| `CS_ARCH_LOONGARCH` | `loongarch` | [`cs_loongarch`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/loongarch.h) |
| `CS_ARCH_XTENSA` | `xtensa` | [`cs_xtensa`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/xtensa.h) |
| `CS_ARCH_ARC` | `arc` | [`cs_arc`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/arc.h) |
<!-- endversions -->

For [x86 operands](./x86.md), `detail->x86.op_count` determines how many elements of `detail->x86.operands` are valid.

## cs_op_type

Check the operand type before reading the union. For architecture-specific queries use the enum from the corresponding [architecture header](#architecture-members).

| Constant | Meaning |
| --- | --- |
| `CS_OP_INVALID` | No valid operand. Do not read the union. |
| `CS_OP_REG` | Register ID. Resolve it with [cs_reg_name](./details.md#cs-reg-name). |
| `CS_OP_IMM` | Immediate value represented by the instruction. |
| `CS_OP_MEM` | Memory operand. The architecture defines its addressing fields. |
| `CS_OP_FP` | Floating-point value on architectures that expose this kind. |
<!-- versions: v6 -->
| `CS_OP_PRED` | Predicate operand. |
| `CS_OP_SPECIAL` | Start of the architecture-specific range. |
| `CS_OP_BOUND` | Links the operand to its predecessor, as in AArch64 SME operands. |
| `CS_OP_MEM_REG`, `CS_OP_MEM_IMM` | Memory reference through a register or an immediate. |
<!-- endversions -->

For example, a `cs_x86_op` with type `X86_OP_MEM` holds `mem.segment`, `mem.base`, `mem.index`, `mem.scale` and `mem.disp`. An absent base or index uses `X86_REG_INVALID`. The operand's `size` describes the operand width in bytes.

## cs_ac_type

Operand access is a bitmask. Test `access & CS_AC_READ` and `access & CS_AC_WRITE` separately because an operand can be both read and written. `CS_AC_INVALID` is zero. Missing access metadata cannot establish that an operand is unused.
<!-- versions: v6 -->

`CS_AC_READ_WRITE` combines both flags. It is equivalent to `CS_AC_READ | CS_AC_WRITE`.
<!-- endversions -->

## cs_group_type

Use [cs_insn_group](./details.md#cs-insn-group) to test membership. Backends can define additional groups in their architecture headers.

| Constant | Meaning |
| --- | --- |
| `CS_GRP_INVALID` | No valid group. |
| `CS_GRP_JUMP` | Jump, including conditional and indirect forms. |
| `CS_GRP_CALL` | Subroutine call. |
| `CS_GRP_RET` | Return from a subroutine. |
| `CS_GRP_INT` | Interrupt or system call. |
| `CS_GRP_IRET` | Return from an interrupt. |
| `CS_GRP_PRIVILEGE` | Instruction classified as privileged by the backend. |
| `CS_GRP_BRANCH_RELATIVE` | Branch with a relative target. This group can overlap the other branch groups. |

## cs_regs

```c
typedef uint16_t cs_regs[64];
```

Caller-owned output storage for [cs_regs_access](./details.md#cs-regs-access). Allocate one array for reads and one for writes. The function supplies a separate `uint8_t` count for each.

## cs_err

`CS_ERR_OK` is zero. Use [cs_strerror](./engine.md#cs-strerror) for diagnostic text.

| Codes | Meaning |
| --- | --- |
| `CS_ERR_MEM`, `CS_ERR_MEMSETUP` | Allocation failed or memory callbacks are missing. |
| `CS_ERR_ARCH`, `CS_ERR_MODE`, `CS_ERR_OPTION` | The architecture, mode or requested operation is unsupported. |
| `CS_ERR_CSH`, `CS_ERR_HANDLE` | Invalid handle value or unsupported handle in a query. |
| `CS_ERR_DETAIL`, `CS_ERR_SKIPDATA`, `CS_ERR_DIET` | The requested information is unavailable for the current settings, record or build. |
| `CS_ERR_VERSION` | A binding and the library use incompatible API versions. |
| `CS_ERR_X86_ATT`, `CS_ERR_X86_INTEL`, `CS_ERR_X86_MASM` | The requested x86 syntax is unavailable. |

See [Options and callbacks](./options.md) for `cs_opt_type`, `cs_opt_value` and the option structures.
