from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86 import X86_OP_MEM, X86_REG_RIP

md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True
code = bytes.fromhex("48 8b 05 10 00 00 00")

for insn in md.disasm(code, 0x1000):
    print(f"{insn.mnemonic} {insn.op_str}")
    for op in insn.operands:
        if op.type == X86_OP_MEM and op.mem.base == X86_REG_RIP:
            next_ip = insn.address + insn.size
            offset = (next_ip + op.mem.disp) % (1 << 64)
            print(f"{op.size} bytes at {offset:#x}")
