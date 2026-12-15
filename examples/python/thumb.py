from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
code = bytes.fromhex("00 00 a0 e3")

for label, mode in [("ARM", CS_MODE_ARM), ("Thumb", CS_MODE_THUMB)]:
    md.mode = mode
    for insn in md.disasm(code, 0):
        print(f"{label}  {insn.address:#x}  {insn.mnemonic} {insn.op_str}")
