#include <capstone/capstone.h>
#include <iostream>

int main()
{
    const uint8_t code[] = {0x48, 0x89, 0xd8, 0x48, 0x83, 0xc0, 0x05};
    const uint8_t *cursor = code;
    size_t left = sizeof(code);
    uint64_t address = 0x1000;

    csh handle;
    cs_err err = cs_open(CS_ARCH_X86, CS_MODE_64, &handle);
    if (err != CS_ERR_OK) {
        std::cerr << cs_strerror(err) << '\n';
        return 1;
    }

    cs_insn *insn = cs_malloc(handle);
    if (!insn) {
        std::cerr << cs_strerror(cs_errno(handle)) << '\n';
        cs_close(&handle);
        return 1;
    }

    while (cs_disasm_iter(handle, &cursor, &left, &address, insn)) {
        std::cout << "0x" << std::hex << insn->address << "  "
                  << insn->mnemonic << ' ' << insn->op_str << '\n';
    }
    if (left)
        std::cerr << "Stopped at 0x" << std::hex << address << '\n';

    cs_free(insn, 1);
    cs_close(&handle);
    return left ? 1 : 0;
}
