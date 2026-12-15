from capstone import Cs, CS_ARCH_X86, CS_MODE_64

code = bytes.fromhex("48 89 d8 48 83 c0 05")
md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True

for insn in md.disasm(code, 0x1000):
    reads, writes = insn.regs_access()
    print(f"{insn.mnemonic} {insn.op_str}")
    print("  read:", ", ".join(insn.reg_name(r) for r in reads))
    print("  write:", ", ".join(insn.reg_name(r) for r in writes))
