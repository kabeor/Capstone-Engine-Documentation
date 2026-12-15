from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

code = bytes.fromhex("00 00 a0 e3")
arm = Cs(CS_ARCH_ARM, CS_MODE_ARM)
thumb = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

for label, md in [("ARM", arm), ("Thumb", thumb)]:
    for insn in md.disasm(code, 0):
        print(f"{label}  {insn.address:#x}  {insn.mnemonic} {insn.op_str}")
