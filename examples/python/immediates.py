from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86 import X86_INS_ADD, X86_OP_IMM, X86_OP_REG

md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True
code = bytes.fromhex("48 89 d8 48 83 c0 05")

for insn in md.disasm(code, 0x1000):
    if insn.id != X86_INS_ADD:
        continue

    dest = insn.operands[0]
    value = insn.op_find(X86_OP_IMM, 1)
    if dest.type == X86_OP_REG and value is not None:
        print(f"{insn.address:#x}  {insn.reg_name(dest.reg)} += {value.imm}")
