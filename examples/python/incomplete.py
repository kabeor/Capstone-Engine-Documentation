from capstone import Cs, CsError, CS_ARCH_X86, CS_MODE_64

code = bytes.fromhex("48 89 d8 48 83 c0")
used = 0
try:
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    for insn in md.disasm(code, 0x1000):
        print(f"{insn.address:#x}  {insn.mnemonic} {insn.op_str}")
        used += insn.size
except CsError as err:
    raise SystemExit(f"Capstone error {err.errno}: {err}") from err

if used < len(code):
    print(f"Undecoded at byte {used}: {code[used:].hex(' ')}")
