# Disassembly

Use `cs_disasm` to keep an array of results or `cs_disasm_iter` to process one record at a time. Both read bytes from a buffer you own. The starting address describes where those bytes reside in the program and affects PC-relative targets. It can differ from the buffer's address in your process.

## cs_disasm

```c
size_t CAPSTONE_API cs_disasm(csh handle, const uint8_t *code,
                              size_t code_size, uint64_t address,
                              size_t count, cs_insn **insn);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Open handle with the architecture, mode and options to use for the whole buffer. |
| `code` | In | Start of the caller-owned byte buffer. Keep it readable throughout the call. |
| `code_size` | In | Number of readable bytes starting at `code`. Exclude any string terminator that is not part of the input. |
| `address` | In | Address assigned to `code[0]`. Use `0` for offsets relative to the buffer, or the load address for PC-relative targets. |
| `count` | In | Maximum number of records, including [skipped data](./options.md#cs-opt-skipdata). Pass `0` for no limit. |
| `insn` | Out | Address of a `cs_insn *` variable. Initialize it to `NULL`. Capstone allocates the array on success. |

Returns the number of [records](./types.md#cs-insn) produced. If positive, pass the array and this exact number to [cs_free](#cs-free).

```c
cs_insn *items = NULL;
size_t n = cs_disasm(handle, code, code_size, address, 0, &items);
if (n > 0) {
    printf("%zu records, first size %u\n", n, (unsigned)items[0].size);
    cs_free(items, n);
}
```

<!-- versions: v5 v6 -->
By default, the first undecodable sequence stops the call. A positive result can cover only a prefix of the buffer. With ordinary instructions, compare the last record's end address with `address + code_size` to check coverage. A custom skip callback can advance farther than the bytes stored in a record.
<!-- endversions -->
<!-- versions: v4 -->
By default, the first undecodable sequence stops the call. A positive result can cover only a prefix of the buffer. With ordinary instructions, compare the last record's end address with `address + code_size` to check coverage.
<!-- endversions -->

Zero means no results are available. Check [cs_errno](./engine.md#cs-errno) before another operation. Empty input or an undecodable first instruction can leave `CS_ERR_OK`. A reported allocation failure sets `CS_ERR_MEM`. Never index the output on a zero return.

## cs_malloc

```c
cs_insn *CAPSTONE_API cs_malloc(csh handle);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Use the same handle for allocation and iteration. Enable [detail](./options.md#cs-opt-detail) first if needed. |

Returns a reusable `cs_insn *` with storage for `detail` only if enabled. Read the fields after a successful [cs_disasm_iter](#cs-disasm-iter). On allocation failure the function returns `NULL` and sets `CS_ERR_MEM`. If the detail setting changes, free the slot and allocate a new one.

## cs_disasm_iter

```c
bool CAPSTONE_API cs_disasm_iter(csh handle, const uint8_t **code,
                                  size_t *size, uint64_t *address,
                                  cs_insn *insn);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Open handle used to allocate `insn`. |
| `code` | In/out | Address of a `const uint8_t *` cursor. On success it points to the next unread byte. |
| `size` | In/out | Number of bytes left at `*code`. The function subtracts the bytes consumed from `*size`. |
| `address` | In/out | Address of the current byte. On success `*address` advances by the number of bytes consumed. |
| `insn` | Out | Writable slot from [cs_malloc](#cs-malloc). The next call reuses this storage. |

On `true`, `insn->address` holds the original address and `*address` points past the record.

```c
const uint8_t *next = code;
size_t left = code_size;
uint64_t pc = address;
cs_insn *slot = cs_malloc(handle);
if (slot) {
    while (cs_disasm_iter(handle, &next, &left, &pc, slot)) {
        printf("%u bytes\n", (unsigned)slot->size);
    }
    cs_free(slot, 1);
}
```

A false return leaves the three input variables unchanged. If `*size` is zero, the input is exhausted and the function returns before clearing the previous error. Otherwise, inspect `*code` and `cs_errno(handle)`. An ordinary decode failure can leave `CS_ERR_OK`. Retrying with identical input will not advance the cursor.

Copy the fields you need before the next call, even if it might fail. Copying `cs_insn` by value still shares its `detail` pointer. A successful skip produces a record with `id == 0` and no usable detail.

## cs_free

```c
void CAPSTONE_API cs_free(cs_insn *insn, size_t count);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `insn` | In | Original pointer from [cs_disasm](#cs-disasm) or [cs_malloc](#cs-malloc). Never pass an interior pointer. |
| `count` | In | Actual record count returned by `cs_disasm`, or `1` for a `cs_malloc` slot even if iteration failed. |

Returns no value. This frees each record's `detail` and the allocation itself. Release it once before [closing the handle](./engine.md#cs-close). Pointers into the allocation then become invalid.
<!-- versions: v4 -->

## cs_disasm_ex {#cs-disasm-ex}

This deprecated entry point forwards all six arguments to [cs_disasm](#cs-disasm). It returns the same record count. Release a successful result with `cs_free(insn_array, count_returned)`. Use `cs_disasm` in new code.

```c
size_t CAPSTONE_API cs_disasm_ex(csh handle, const uint8_t *code,
                              size_t code_size, uint64_t address,
                              size_t count, cs_insn **insn);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Open handle with the architecture, mode and options to use for the whole buffer. |
| `code` | In | Start of the caller-owned byte buffer. Keep it readable throughout the call. |
| `code_size` | In | Number of readable bytes starting at `code`. Exclude any string terminator that is not part of the input. |
| `address` | In | Address assigned to `code[0]`. Use `0` for offsets relative to the buffer, or the load address for PC-relative targets. |
| `count` | In | Maximum number of records, including [skipped data](./options.md#cs-opt-skipdata). Pass `0` for no limit. |
| `insn` | Out | Address of a `cs_insn *` variable. Initialize it to `NULL`. Capstone allocates the array on success. |
<!-- endversions -->
