from capstone import Cs, CS_ARCH_X86, CS_MODE_64

md = Cs(CS_ARCH_X86, CS_MODE_64)
code = bytes.fromhex("48 89 d8 48 83 c0 05")

for address, size, mnemonic, operands in md.disasm_lite(code, 0x1000):
    print(f"{address:#x}  {size}  {mnemonic} {operands}")
