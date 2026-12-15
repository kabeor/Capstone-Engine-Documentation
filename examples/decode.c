#include <capstone/capstone.h>
#include <inttypes.h>
#include <stdio.h>

int main(void)
{
    const uint8_t code[] = {0x48, 0x89, 0xd8, 0x48, 0x83, 0xc0, 0x05};
    csh handle;
    cs_err err = cs_open(CS_ARCH_X86, CS_MODE_64, &handle);
    if (err != CS_ERR_OK) {
        fprintf(stderr, "%s\n", cs_strerror(err));
        return 1;
    }

    cs_insn *insn = NULL;
    size_t count = cs_disasm(handle, code, sizeof(code), 0x1000, 0, &insn);
    size_t used = 0;
    for (size_t i = 0; i < count; ++i) {
        printf("0x%" PRIx64 "  %s %s\n", insn[i].address,
               insn[i].mnemonic, insn[i].op_str);
        used += insn[i].size;
    }

    if (used < sizeof(code)) {
        err = cs_errno(handle);
        fprintf(stderr, "Stopped at byte %zu\n", used);
        if (err != CS_ERR_OK)
            fprintf(stderr, "%s\n", cs_strerror(err));
    }

    if (count)
        cs_free(insn, count);
    cs_close(&handle);
    return used == sizeof(code) ? 0 : 1;
}
