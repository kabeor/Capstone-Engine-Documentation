# Inspecting a CsInsn

Each instruction yielded by [md.disasm()](./engine.md#methods) is a `CsInsn`. To print it, read its address and assembly text. To compare instructions in a program, use the instruction ID and typed operands so that formatting changes do not affect the result.

## Basic attributes {#fields}

| Attribute | Value |
| --- | --- |
| `id` | Architecture-specific integer such as `X86_INS_ADD`. Both [data records](./options.md#skipdata) and EVM `STOP` have ID zero. |
| `address` | Address of the first byte, relative to the starting address you supplied. |
| `size` | Length in bytes of the encoded instruction. |
| `bytes` | A `bytearray` containing the original bytes. Use `insn.bytes.hex(" ")` to display them. |
| `mnemonic` | Printed mnemonic, including any custom spelling. |
| `op_str` | Printed operands. Empty for an instruction with no printed operands. |
<!-- versions: v6 -->
| `is_alias` | True if Capstone recognized an alias. |
| `alias_id` | Architecture-specific alias ID when `is_alias` is true. |
| `uses_alias_details` | True if the operands describe the alias. |
| `illegal` | The backend recognized the instruction but marked the encoding as illegal. |
<!-- endversions -->

<!-- versions: v5 -->
These fields need no detail option. A diet build omits the two text fields. On a data record, `size` and `bytes` cover at most 24 bytes even if the decoder advanced farther.
<!-- endversions -->
<!-- versions: v4 -->
These fields need no detail option. A diet build omits the two text fields.
<!-- endversions -->
<!-- versions: v6 -->
These fields need no detail option. A diet build omits the two text fields. On a data record, `size` and `bytes` cover at most 24 bytes even if the decoder advanced farther.

For EVM, `insn.is_invalid_insn()` checks for `EVM_INS_INVALID` (`0xfe`). For other architectures it checks for ID zero. It cannot distinguish a skipped EVM record from `STOP`. The `illegal` flag describes a recognized encoding that violates the instruction set rules. With detail enabled, `insn.writeback` reports whether the instruction updates the base register.
<!-- endversions -->

## Read a typed operand {#operands}

Set `md.detail = True` **before decoding** and leave it enabled while inspecting the results. The following program finds an immediate addition to a register in the [introductory example](../guide/python.md#decode). It uses Intel operand order.

<<< @/../examples/python/immediates.py

<<< @/../examples/python/immediates.txt

`insn.operands[0]` is the first operand in the instruction. `insn.op_find(X86_OP_IMM, 1)` finds the first **immediate** anywhere in the operand list. For `add rax, 5` that is the second operand.

| Member | Meaning |
| --- | --- |
| `operands` | Architecture-specific operand list, where supported. Check `op.type` before reading `op.reg`, `op.imm` or [`op.mem`](../guide/operands.md). |
| `op_count(op_type)` | Number of operands with the requested type. Use constants for the current architecture. |
| `op_find(op_type, position)` | Matching operand object or `None`. Occurrences start at 1. The C function [cs_op_index](../api/details.md#cs-op-index) returns an array index instead. |

## Registers and groups {#queries}

Enable detail before decoding and exclude [data records](./options.md#skipdata) before making these queries.

| Member | Meaning |
| --- | --- |
| `regs_read`, `regs_write` | Lists of implicitly read and written register IDs. |
| `reg_read(reg_id)`, `reg_write(reg_id)` | Test whether one register occurs in the corresponding implicit list. |
| `regs_access()` | A pair of register ID lists covering both explicit and implicit accesses on supported backends. See [Register access](../guide/registers.md). |
| `groups` | Group IDs assigned to the instruction. An instruction can belong to several groups. |
| `group(group_id)` | Membership test. For example, `insn.group(CS_GRP_CALL)` tests whether the instruction is a call. |

## Resolve IDs to names {#names}

`insn.reg_name(reg_id)` and `insn.group_name(group_id)` look up the supplied IDs. `insn.insn_name()` uses the current instruction’s ID. Each accepts a final `default` argument, which defaults to `None`, for an unknown name.

When you already have an ID, call `md.reg_name(reg_id)`, `md.group_name(group_id)` or `md.insn_name(insn_id)` on the decoder. Name lookup uses the selected architecture and works without instruction detail in a standard build.
