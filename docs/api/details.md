# Names and instruction details

Capstone identifies registers, instructions and instruction groups by numeric IDs. To look up their names, use [cs_reg_name](#cs-reg-name), [cs_insn_name](#cs-insn-name) and [cs_group_name](#cs-group-name), respectively. These functions interpret IDs using the architecture selected by the handle. They work with instruction detail disabled.

To inspect an instruction’s groups, register accesses or operands, enable [CS_OPT_DETAIL](./options.md#cs-opt-detail) before disassembly and keep it enabled until you finish querying the instruction.

## cs_reg_name

```c
const char *CAPSTONE_API cs_reg_name(csh handle, unsigned int reg_id);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle for the architecture that defines the ID. |
| `reg_id` | In | Register ID such as `X86_REG_RAX`. An ID from another architecture may identify a different register. |

Returns a read-only name, or `NULL` for a zero handle or an unavailable name. Never free the returned pointer.

## cs_insn_name

```c
const char *CAPSTONE_API cs_insn_name(csh handle, unsigned int insn_id);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle for the architecture that defines the ID. |
| `insn_id` | In | Instruction ID from the selected architecture. Exclude [data records](../guide/skipdata.md#behavior) before looking up a name. |

Returns the instruction name, or `NULL` for a zero handle or unavailable name. Read `insn->mnemonic` for the printed spelling, including [custom mnemonics](./options.md#cs-opt-mnemonic).

## cs_group_name

```c
const char *CAPSTONE_API cs_group_name(csh handle, unsigned int group_id);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle for the architecture that defines the ID. |
| `group_id` | In | Group ID from `insn->detail->groups[i]`, where `i < groups_count`. Pass the element's value. |

Returns a read-only name, or `NULL` for a zero handle or an unavailable name. Never free the returned pointer.

## cs_insn_group

```c
bool CAPSTONE_API cs_insn_group(csh handle, const cs_insn *insn,
                                unsigned int group_id);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle used to decode this instruction, with [detail](./options.md#cs-opt-detail) still enabled. |
| `insn` | In | Pointer to a live [instruction](./types.md#cs-insn) with a nonzero ID and valid `detail`. |
| `group_id` | In | Common or architecture-specific group ID, such as `CS_GRP_CALL`. |

Returns `true` if any of the instruction’s groups matches. A missing match, a zero handle or unavailable detail yields `false`.

## cs_reg_read

```c
bool CAPSTONE_API cs_reg_read(csh handle, const cs_insn *insn,
                              unsigned int reg_id);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle used to decode this instruction, with [detail](./options.md#cs-opt-detail) still enabled. |
| `insn` | In | Pointer to a live [instruction](./types.md#cs-insn) with a nonzero ID and valid `detail`. |
| `reg_id` | In | Register ID to look up in `insn->detail->regs_read`. |

Returns `true` for an implicit read. An explicit operand alone does not qualify. A zero handle or missing detail also yields `false`. Use [cs_regs_access](#cs-regs-access) to include explicit operands.

## cs_reg_write

```c
bool CAPSTONE_API cs_reg_write(csh handle, const cs_insn *insn,
                               unsigned int reg_id);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle used to decode this instruction, with [detail](./options.md#cs-opt-detail) still enabled. |
| `insn` | In | Pointer to a live [instruction](./types.md#cs-insn) with a nonzero ID and valid `detail`. |
| `reg_id` | In | Register ID to look up in `insn->detail->regs_write`. |

Returns `true` for an implicit write. An explicit operand alone does not qualify. A zero handle or missing detail also yields `false`. Use [cs_regs_access](#cs-regs-access) to include explicit operands.

## cs_regs_access

```c
cs_err CAPSTONE_API cs_regs_access(csh handle, const cs_insn *insn,
                                    cs_regs regs_read, uint8_t *regs_read_count,
                                    cs_regs regs_write, uint8_t *regs_write_count);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle used to decode this instruction, with [detail](./options.md#cs-opt-detail) still enabled. |
| `insn` | In | Pointer to a live [instruction](./types.md#cs-insn) with a nonzero ID and valid `detail`. |
| `regs_read` | Out | Caller-provided [cs_regs](./types.md#cs-regs) array for all registers read, including explicit operands. |
| `regs_read_count` | Out | Pointer to a writable `uint8_t`. On success it holds the number of valid entries in `regs_read`. |
| `regs_write` | Out | Separate `cs_regs` array for registers written, including implicit effects such as a flags update. |
| `regs_write_count` | Out | Pointer to a second `uint8_t` for the number of valid entries in `regs_write`. |

Supply all four outputs even if you need just one list. The counts are outputs, so you do not initialize them with capacities. On `CS_ERR_OK` a register may occur in both lists.

```c
cs_regs reads, writes;
uint8_t nr, nw;
cs_err err = cs_regs_access(handle, insn, reads, &nr, writes, &nw);
if (err == CS_ERR_OK) {
    printf("%u reads, %u writes\n", (unsigned)nr, (unsigned)nw);
}
```

<!-- versions: v5 -->
ARM, ARM64, x86, BPF, M680X, SH and TriCore provide this query. A backend without a register access callback returns `CS_ERR_ARCH`. Other failures include `CS_ERR_DIET`, `CS_ERR_DETAIL` and `CS_ERR_SKIPDATA`. Ignore all outputs on failure.
<!-- endversions -->
<!-- versions: v4 -->
ARM, ARM64, x86, M680X provide this query. A backend without a register access callback returns `CS_ERR_ARCH`. Other failures include `CS_ERR_DIET`, `CS_ERR_DETAIL` and `CS_ERR_SKIPDATA`. Ignore all outputs on failure.
<!-- endversions -->
<!-- versions: v6 -->
ARM, AArch64, ARC, Alpha, BPF, HPPA, LoongArch, M680X, M68K, MIPS, RISC-V, SH, TriCore, x86, Xtensa provide this query. A backend without a register access callback returns `CS_ERR_ARCH`. Other failures include `CS_ERR_DIET`, `CS_ERR_DETAIL` and `CS_ERR_SKIPDATA`. Ignore all outputs on failure.
<!-- endversions -->

## cs_op_count

```c
int CAPSTONE_API cs_op_count(csh handle, const cs_insn *insn,
                             unsigned int op_type);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle used to decode this instruction, with [detail](./options.md#cs-opt-detail) still enabled. |
| `insn` | In | Pointer to a live [instruction](./types.md#cs-insn) with a nonzero ID and valid `detail`. |
| `op_type` | In | Operand kind from the selected architecture, such as `X86_OP_MEM` or `ARM_OP_REG`. |

Returns the number of matching operands. A memory operand counts once even if it contains a base and an index register.

<!-- versions: v5 -->
Zero means no match. A zero handle, missing detail or skipped data returns `-1`. The SH backend has no case in this function and returns `-1` with `CS_ERR_HANDLE`. The EVM case returns zero.
<!-- endversions -->
<!-- versions: v4 -->
Zero means no match. A zero handle, missing detail or skipped data returns `-1`. The EVM case returns zero.
<!-- endversions -->
<!-- versions: v6 -->
Zero means no match. A zero handle, missing detail or skipped data returns `-1`. For SH and Xtensa, this function returns `-1` and sets `CS_ERR_HANDLE`. The EVM case returns zero.
<!-- endversions -->

## cs_op_index

```c
int CAPSTONE_API cs_op_index(csh handle, const cs_insn *insn,
                             unsigned int op_type, unsigned int position);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle used to decode this instruction, with [detail](./options.md#cs-opt-detail) still enabled. |
| `insn` | In | Pointer to a live [instruction](./types.md#cs-insn) with a nonzero ID and valid `detail`. |
| `op_type` | In | Operand kind from the selected architecture, such as `X86_OP_MEM` or `ARM_OP_REG`. |
| `position` | In | Which occurrence of `op_type` to find. Pass `1` for the first match, `2` for the second, and so on. |

Returns a **zero-based** index into the complete operand array. In Intel syntax, `mov eax, 7` has its first register at index `0` and first immediate at index `1`. Both queries use position `1`.

```c
int i = cs_op_index(handle, insn, X86_OP_IMM, 1);
if (i >= 0) {
    int64_t value = insn->detail->x86.operands[i].imm;
    printf("%lld\n", (long long)value);
}
```

Use only positive positions. A missing occurrence returns `-1` with `CS_ERR_OK` after a valid search. A zero handle, missing detail or skipped data also returns `-1`. Check the signed result before indexing.

## When a query fails {#errors}

Check for `NULL` before using a name. Diet builds can omit names. The library owns the returned strings. Do not modify or free them.

Pass a live instruction decoded by the same handle. Missing detail sets `CS_ERR_DETAIL`. With detail enabled, queries that check for ID zero can return `CS_ERR_SKIPDATA` even for the EVM instruction `STOP`.

When [cs_insn_group](#cs-insn-group), [cs_reg_read](#cs-reg-read) or [cs_reg_write](#cs-reg-write) returns `false`, [cs_errno](./engine.md#cs-errno) may still hold an earlier error. Check that the record is valid and detail is available before interpreting the result.
