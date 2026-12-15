# C API reference

The C API lets you configure a decoder, disassemble a byte buffer and query the resulting instructions. Use the tables below to find a function by task, or start with a [complete C example](../guide/c.md).

Include `<capstone/capstone.h>`. The signatures follow the [public header](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/capstone.h) and omit the `CAPSTONE_EXPORT` visibility macro.

## Engine {#engine}

| Task | Functions |
| --- | --- |
| Check the API version and available backends | [cs_version](./engine.md#cs-version), [cs_support](./engine.md#cs-support) |
| Open and close a handle | [cs_open](./engine.md#cs-open), [cs_close](./engine.md#cs-close) |
<!-- versions: v6 -->
| Register a backend in a build with explicit registration | [cs_arch_register_*](./engine.md#registration) |
<!-- endversions -->
| Set an [option](./options.md) | [cs_option](./engine.md#cs-option) |
| Read the last error and get its description | [cs_errno](./engine.md#cs-errno), [cs_strerror](./engine.md#cs-strerror) |

## Decode instructions {#decode}

| Task | Functions |
| --- | --- |
| Decode into an array of [cs_insn](./types.md#cs-insn) records | [cs_disasm](./disassembly.md#cs-disasm) |
<!-- versions: v4 -->
| Read code that uses the deprecated entry point | [cs_disasm_ex](./disassembly.md#cs-disasm-ex) |
<!-- endversions -->
| Allocate one record and reuse it | [cs_malloc](./disassembly.md#cs-malloc), [cs_disasm_iter](./disassembly.md#cs-disasm-iter) |
| Free either result | [cs_free](./disassembly.md#cs-free) |

## Inspect an instruction {#inspect}

Look up names directly by ID. For all other queries in this table, enable [CS_OPT_DETAIL](./options.md#cs-opt-detail) before disassembly.

| Task | Functions |
| --- | --- |
| Look up a register, instruction or group name | [cs_reg_name](./details.md#cs-reg-name), [cs_insn_name](./details.md#cs-insn-name), [cs_group_name](./details.md#cs-group-name) |
| Test group membership | [cs_insn_group](./details.md#cs-insn-group) |
| Test for an implicit register read or write | [cs_reg_read](./details.md#cs-reg-read), [cs_reg_write](./details.md#cs-reg-write) |
| List explicit and implicit register accesses | [cs_regs_access](./details.md#cs-regs-access) |
| Count or locate operands of a given type | [cs_op_count](./details.md#cs-op-count), [cs_op_index](./details.md#cs-op-index) |

## Structures and callbacks {#structures}

The [instruction record](./types.md#cs-insn) holds the bytes and printed text. [Instruction details](./types.md#cs-detail) include implicit registers, groups and [architecture-specific fields](./types.md#architecture-members). The [x86 reference](./x86.md) covers individual operand and encoding fields.

See [custom mnemonics](./options.md#cs-opt-mnem), [skip data settings](./options.md#skipdata-fields), the [skip callback](./options.md#cs-skipdata-cb-t) and [memory callbacks](./options.md#memory-fields) for configuration fields and lifetime requirements.
