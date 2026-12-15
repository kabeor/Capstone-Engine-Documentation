# Memory operands

When an instruction reads or writes memory, the operand describes how the processor calculates the address. Capstone exposes the base register, index, scale and displacement as separate fields. You can read them directly without parsing the assembly text in `op_str`.

## Read the displacement {#displacement}

This example computes the address of a RIP-relative load on x86-64. Save it as `operands.py` and run it with the [Python bindings](./python.md).

<<< @/../examples/operands.py

<<< @/../examples/operands.txt

The instruction `mov rax, qword ptr [rip + 0x10]` uses RIP-relative addressing, so the base is the address of the next instruction. The current instruction starts at `0x1000` and occupies seven bytes. Adding the displacement to `0x1007` gives `0x1017`. The modulo operation keeps the result within 64 bits, including for negative displacements. The example assumes a flat address space.

Notice the two sizes. `insn.size` counts bytes in the instruction encoding, while `op.size` counts bytes in the memory access. Capstone computes neither the contents of memory nor the value loaded into `rax`.

## Check the operand type {#type}

Check `op.type` before reading `op.mem`. In a base-plus-index expression such as `[rbx + rcx*4]`, the fields identify registers and a scale factor. You need the runtime values of `rbx` and `rcx` to calculate the address.

In C, enable [CS_OPT_DETAIL](../api/options.md#cs-opt-detail) and follow [cs_detail](../api/types.md#cs-detail) to `insn->detail->x86.operands`. [cs_op_index](../api/details.md#cs-op-index) with `X86_OP_MEM` and position `1` returns the index of the first memory operand, or `-1` if the query fails or no operand matches.
