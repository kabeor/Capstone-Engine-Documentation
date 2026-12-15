#include <capstone/capstone.h>
#include <inttypes.h>
#include <stdio.h>

static size_t CAPSTONE_API skip_pair(const uint8_t *code, size_t size,
                                    size_t offset, void *user_data)
{
    (void)user_data;
    if (size - offset < 2)
        return 0;
    return code[offset] == 0xf0 && code[offset + 1] == 0x90 ? 2 : 0;
}

int main(void)
{
    const uint8_t code[] = {0x90, 0xf0, 0x90, 0x90};
    cs_opt_skipdata setup = {".data", skip_pair, NULL};
    csh handle;
    cs_err err = cs_open(CS_ARCH_X86, CS_MODE_32, &handle);
    if (err != CS_ERR_OK) {
        fprintf(stderr, "%s\n", cs_strerror(err));
        return 1;
    }

    err = cs_option(handle, CS_OPT_SKIPDATA_SETUP, (uintptr_t)&setup);
    if (err == CS_ERR_OK)
        err = cs_option(handle, CS_OPT_SKIPDATA, CS_OPT_ON);
    if (err != CS_ERR_OK) {
        fprintf(stderr, "%s\n", cs_strerror(err));
        cs_close(&handle);
        return 1;
    }

    cs_insn *items = NULL;
    size_t count = cs_disasm(handle, code, sizeof(code), 0x1000, 0, &items);
    for (size_t i = 0; i < count; ++i) {
        printf("0x%" PRIx64 "  %s", items[i].address, items[i].mnemonic);
        if (items[i].id == 0)
            printf(" %s", items[i].op_str);
        putchar('\n');
    }

    if (count)
        cs_free(items, count);
    cs_close(&handle);
    return count == 3 ? 0 : 1;
}
