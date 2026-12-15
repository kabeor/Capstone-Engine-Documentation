# Register access

To find out which registers an instruction reads and writes, use `insn.regs_access()` in Python or [cs_regs_access](../api/details.md#cs-regs-access) in C. Both include registers the instruction accesses implicitly.

## Read the register lists {#lists}

This example uses the [Python bindings](./python.md) to decode two x86-64 instructions. Set `md.detail = True` before calling `md.disasm()` to enable instruction details.

Save the code as `registers.py` and run `python registers.py`.

<<< @/../examples/registers.py

<<< @/../examples/registers.txt

`regs_access()` returns two lists of register IDs. The example calls `reg_name()` to display their names on the `read` and `write` lines. The order of the names does not indicate the order of access.

## Explicit and implicit access {#implicit}

The second instruction, `add rax, 5`, reads and writes the explicit register operand `rax`. The addition also updates the flags register, `rflags`. This implicit write explains why `rflags` appears in the write list even though it is absent from the operand list.

The fields `insn.regs_read` and `insn.regs_write` list only implicit accesses. Compare the write lists for the two instructions.

| Instruction | `insn.regs_write` | Writes from `insn.regs_access()` |
| --- | --- | --- |
| `mov rax, rbx` | Empty | `rax` |
| `add rax, 5` | `rflags` | `rflags`, `rax` |

In C, enable [instruction detail](../api/options.md#cs-opt-detail) before disassembly. Use [cs_reg_write](../api/details.md#cs-reg-write) to test for an implicit write. Backends vary in the information they provide. Check the return code before reading the output arrays.
