from capstone import Cs, CS_ARCH_X86, CS_MODE_64

code = bytes.fromhex("48 89 d8 48 83 c0 05")
md = Cs(CS_ARCH_X86, CS_MODE_64)

for insn in md.disasm(code, 0x1000):
    print(f"{insn.address:#x}  {insn.mnemonic} {insn.op_str}")
