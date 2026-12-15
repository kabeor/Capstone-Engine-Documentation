import capstone as cs

code = bytes.fromhex("13 05 10 00")
for flag in (cs.CS_OPT_DETAIL_ALIAS, cs.CS_OPT_DETAIL_REAL):
    md = cs.Cs(cs.CS_ARCH_RISCV, cs.CS_MODE_RISCV64)
    md.option(cs.CS_OPT_DETAIL, cs.CS_OPT_ON | flag)
    insn = next(md.disasm(code, 0))
    print(insn.mnemonic, insn.op_str)
    print(f"alias details: {insn.uses_alias_details}, operands: {len(insn.operands)}")
