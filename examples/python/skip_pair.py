from capstone import Cs, CS_ARCH_X86, CS_MODE_32


def skip_marker(code, size, offset, user_data):
    if size - offset >= 2 and code[offset:offset + 2] == b"\xf0\x90":
        return 2
    return 0


md = Cs(CS_ARCH_X86, CS_MODE_32)
md.skipdata_setup = (".data", skip_marker, None)
md.skipdata = True
code = bytes.fromhex("90 f0 90 90")

for insn in md.disasm(code, 0x1000):
    if insn.id == 0:
        print(f"{insn.address:#x}  {insn.mnemonic} {insn.bytes.hex(' ')}")
    else:
        print(f"{insn.address:#x}  {insn.mnemonic}")
