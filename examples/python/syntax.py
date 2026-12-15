from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone import CS_OPT_SYNTAX_INTEL, CS_OPT_SYNTAX_ATT

md = Cs(CS_ARCH_X86, CS_MODE_64)
code = bytes.fromhex("48 83 c0 05")

for style in [CS_OPT_SYNTAX_INTEL, CS_OPT_SYNTAX_ATT]:
    md.syntax = style
    for insn in md.disasm(code, 0x1000):
        print(insn.mnemonic, insn.op_str)
