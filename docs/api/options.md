# Options and callbacks

Use [cs_option](./engine.md#cs-option) to change what the decoder returns or how it prints instructions. For example, `CS_OPT_DETAIL` adds operand and register information, while `CS_OPT_SYNTAX` controls the assembly syntax.

Each call sets one option on an open handle. [CS_OPT_MEM](#cs-opt-mem) is the exception and applies to the whole library. Check the return code after each call.

## CS_OPT_DETAIL

Enables [structured instruction data](./types.md#cs-detail). The default is `CS_OPT_OFF`. Enable it before calling `cs_disasm` or allocating a slot with `cs_malloc`. Existing records do not gain detail when the option changes.

```c
cs_err err = cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON);
```

<!-- versions: v4 v5 -->
Use `CS_OPT_ON` and `CS_OPT_OFF` for switches. In C, `true` converts to `1` and `CS_OPT_ON` equals `3`. The distinction matters for [CS_OPT_SKIPDATA](#cs-opt-skipdata), which checks for an exact match.
<!-- endversions -->
<!-- versions: v6 -->
For alias instructions, pass `CS_OPT_ON | CS_OPT_DETAIL_REAL` to request the underlying operands. RISC-V also accepts `CS_OPT_DETAIL_ALIAS` for alias operands and `CS_OPT_DETAIL_UNCOMPRESSED_REAL` for the expanded instruction where available. The engine combines detail flags across calls. Use a fresh handle to clear them.
<!-- endversions -->

## CS_OPT_MODE

<!-- versions: v4 v5 -->
Pass a complete [mode mask](./types.md#cs-mode) for the current architecture. For example, use `CS_MODE_THUMB` on a little-endian ARM handle to decode Thumb instructions. The architecture stays fixed. The core returns `CS_ERR_OPTION` for disallowed mode bits. Runtime switching depends on the backend.
<!-- endversions -->
<!-- versions: v6 -->
The mode flags apply to the current architecture. The core rejects unsupported bits with `CS_ERR_OPTION`. Some backends combine the new bits with the existing mask, including ARM, AArch64, SPARC, SystemZ, TMS320C64x and Xtensa. PowerPC also combines bits, except that passing `CS_MODE_LITTLE_ENDIAN` clears the big-endian bit.

To switch from Thumb to ARM, open a separate handle with `CS_MODE_ARM`. Passing zero to `cs_option` leaves the Thumb bit set. See [ARM modes](../guide/modes.md#arm).
<!-- endversions -->

## CS_OPT_SYNTAX

<!-- versions: v4 v5 -->
Selects a single output convention. Use `CS_OPT_SYNTAX_DEFAULT` to restore the backend default where supported.
<!-- endversions -->
<!-- versions: v6 -->
ARM, AArch64, ARC, LoongArch, MIPS, RISC-V, TMS320C64x and Xtensa accumulate syntax flags across calls. On these backends, `CS_OPT_SYNTAX_DEFAULT` leaves previous flags in place. Open a new handle to restore the default syntax.
<!-- endversions -->

| Backend | Choices |
| --- | --- |
| x86 | `CS_OPT_SYNTAX_INTEL` (default), `CS_OPT_SYNTAX_ATT`, `CS_OPT_SYNTAX_MASM` |
<!-- versions: v4 v5 -->
| ARM and PowerPC | `CS_OPT_SYNTAX_NOREGNAME` for numeric register formatting |
<!-- endversions -->
<!-- versions: v6 -->
| ARM, AArch64, PowerPC, MIPS, LoongArch, RISC-V, SPARC | `CS_OPT_SYNTAX_NOREGNAME` for numeric register formatting |
<!-- endversions -->
<!-- versions: v5 -->
| MOS65XX | `CS_OPT_SYNTAX_MOTOROLA` for hexadecimal values prefixed with `$` |
<!-- endversions -->
<!-- versions: v6 -->
| MOS65XX | `CS_OPT_SYNTAX_MOTOROLA` for hexadecimal values prefixed with `$` |
| ARM and AArch64 | `CS_OPT_SYNTAX_CS_REG_ALIAS` for register aliases |
| AArch64 | `CS_OPT_SYNTAX_AARCH64_EXPLICIT_WIDE_IMM` to show shifted `movn` or `movz` |
| PowerPC | `CS_OPT_SYNTAX_PERCENT` to prefix registers with `%` |
| MIPS and LoongArch | `CS_OPT_SYNTAX_NO_DOLLAR` to omit `$` |
| RISC-V | `CS_OPT_SYNTAX_ALIAS` (default), `CS_OPT_SYNTAX_REAL` or `CS_OPT_SYNTAX_UNCOMPRESSED_REAL` |
<!-- endversions -->

x86 can reject AT&T syntax with `CS_ERR_X86_ATT` if that printer was excluded, or `CS_ERR_DIET` in a diet build. Syntax can affect operand order. Check the selected syntax when interpreting operand indices.

## CS_OPT_UNSIGNED

Requests unsigned formatting of immediate values where supported. The default is `CS_OPT_OFF`. Use the operand fields and their declared types for arithmetic instead of parsing the printed value.
<!-- versions: v5 -->

## CS_OPT_NO_BRANCH_OFFSET

The header declares this option for ARM branch immediates. The ARM option handler in this release ignores it and can still return `CS_ERR_OK`. Do not rely on it to change branch output.
<!-- endversions -->
<!-- versions: v6 -->

## CS_OPT_ONLY_OFFSET_BRANCH

On ARM, AArch64, PowerPC and RISC-V, use `CS_OPT_ON` to print the branch displacement without adding the program counter.

## CS_OPT_LITBASE

On Xtensa, supply the 32-bit value of the LITBASE register. The default is zero.
<!-- endversions -->

## CS_OPT_MNEMONIC

<!-- versions: v4 v5 -->
Pass a pointer to a `cs_opt_mnem` structure, cast to `size_t`. Use a non-null pointer even when removing an override.
<!-- endversions -->
<!-- versions: v6 -->
Pass a pointer to a `cs_opt_mnem` structure, cast to `uintptr_t`. Use a non-null pointer even when removing an override.
<!-- endversions -->

### cs_opt_mnem

| Field | Type | Meaning and availability |
| --- | --- | --- |
| `id` | `unsigned int` | ID of the instruction to rename, such as `X86_INS_JE`. Use the current architecture's enum. The engine ignores ID zero. |
| `mnemonic` | `const char *` | Optional null-terminated spelling. Capstone copies the text. Pass `NULL` with the same ID to restore the original spelling. |

An override changes the printed mnemonic only. The instruction ID and [cs_insn_name](./details.md#cs-insn-name) remain unchanged.

```c
cs_opt_mnem spelling = { X86_INS_JE, "jz" };
<!-- versions: v4 v5 -->
cs_err err = cs_option(handle, CS_OPT_MNEMONIC, (size_t)&spelling);
<!-- endversions -->
<!-- versions: v6 -->
cs_err err = cs_option(handle, CS_OPT_MNEMONIC, (uintptr_t)&spelling);
<!-- endversions -->
```

To remove the override, set `spelling.mnemonic = NULL` and pass the same structure again.

## CS_OPT_SKIPDATA

The default is `CS_OPT_OFF`. When enabled, a decode failure can produce a data record with `id == 0` and the default mnemonic `.byte`. Do not read its `detail`. Successfully decoded records still contain ordinary instructions. This option cannot identify data that happens to encode a valid instruction. See [the EVM exception](../guide/skipdata.md#behavior) before using ID zero to identify data.

The engine chooses a default step the first time you enable skipping on a handle. If fewer bytes remain, decoding stops **before** any custom callback runs. Open a fresh handle if switching modes would change the step.

| Bytes | Architecture or mode |
| --- | --- |
<!-- versions: v5 -->
| 1 | x86, M680X, EVM, WASM, MOS65XX |
| 2 | Thumb, SystemZ, XCore, M68K, RISC-V with `CS_MODE_RISCVC`, SH, TriCore |
| 4 | ARM state, ARM64, MIPS, PowerPC, SPARC, TMS320C64x, RISC-V without `CS_MODE_RISCVC` |
| 8 | BPF |
<!-- endversions -->
<!-- versions: v4 -->
| 1 | x86, M680X, EVM |
| 2 | Thumb, SystemZ, XCore, M68K |
| 4 | ARM state, ARM64, MIPS, PowerPC, SPARC, TMS320C64x |
<!-- endversions -->
<!-- versions: v6 -->
| 1 | x86, M680X, EVM, WASM, MOS65XX |
| 2 | Thumb, SystemZ, XCore, M68K, RISC-V with `CS_MODE_RISCV_C`, SH, TriCore, ARC |
| 4 | ARM state, AArch64, MIPS, PowerPC, SPARC, TMS320C64x, Alpha, HPPA, LoongArch, RISC-V without `CS_MODE_RISCV_C` |
| 8 | BPF |
<!-- endversions -->

<!-- versions: v6 -->
Xtensa has no entry in the default step table. The engine uses a fallback of 255 bytes. With fewer bytes left, decoding stops before the callback runs. For known data regions, decode the code on either side separately.
<!-- endversions -->

## CS_OPT_SKIPDATA_SETUP

Configures how to skip bytes. Enable `CS_OPT_SKIPDATA` separately. The setup structure and callback have these declarations.

```c
typedef size_t (CAPSTONE_API *cs_skipdata_cb_t)(
    const uint8_t *code, size_t code_size, size_t offset, void *user_data);

typedef struct cs_opt_skipdata {
    const char *mnemonic;
    cs_skipdata_cb_t callback;
    void *user_data;
} cs_opt_skipdata;
```

### cs_opt_skipdata {#skipdata-fields}

| Field | Type | Meaning and availability |
| --- | --- | --- |
<!-- versions: v5 v6 -->
| `mnemonic` | `const char *` | Optional label for data records. `NULL` selects `.byte`. The handle retains the string pointer. |
<!-- endversions -->
<!-- versions: v4 -->
| `mnemonic` | `const char *` | Supply a null-terminated string when configuring the callback. Pass `".byte"` to keep the default spelling. The handle retains the pointer. |
<!-- endversions -->
| `callback` | `cs_skipdata_cb_t` | Optional [callback](#cs-skipdata-cb-t) invoked on a decoding failure. `NULL` selects the architecture's default skip length. |
| `user_data` | `void *` | Optional caller-owned context passed unchanged to `callback`. Use `NULL` if unused. Capstone never frees it. |

Capstone copies the structure but retains its pointers. Keep their targets alive until the configuration is replaced or the handle closes.

```c
cs_opt_skipdata setup = { ".data", NULL, NULL };
<!-- versions: v4 v5 -->
cs_err err = cs_option(handle, CS_OPT_SKIPDATA_SETUP, (size_t)&setup);
<!-- endversions -->
<!-- versions: v6 -->
cs_err err = cs_option(handle, CS_OPT_SKIPDATA_SETUP, (uintptr_t)&setup);
<!-- endversions -->
if (err == CS_ERR_OK)
    err = cs_option(handle, CS_OPT_SKIPDATA, CS_OPT_ON);
```

### cs_skipdata_cb_t

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `code` | In | Read-only start of the buffer supplied for this callback. The undecodable byte is `code[offset]`. |
| `code_size` | In | Length of that buffer in bytes. At most `code_size - offset` bytes are available to skip. |
| `offset` | In | Zero-based byte offset within `code`. The iterator always supplies zero. |
| `user_data` | In | The pointer from `cs_opt_skipdata.user_data`. Check for `NULL` before dereferencing it. |

Return the number of bytes to skip. Zero or a value larger than the remaining length stops decoding. See [Skipping data](../guide/skipdata.md) for an example.

| Caller | `code` and `code_size` | `offset` |
| --- | --- | --- |
| [cs_disasm](./disassembly.md#cs-disasm) | Original buffer and full length | Byte offset from the start |
| [cs_disasm_iter](./disassembly.md#cs-disasm-iter) | Current cursor and remaining length | Always zero |

<!-- versions: v5 v6 -->
A single record stores up to 24 bytes. A longer skip still advances by the full requested length.
<!-- endversions -->
<!-- versions: v4 -->
Keep each skip within the 16-byte `cs_insn.bytes` array and the remaining input.
<!-- endversions -->

## CS_OPT_MEM

<!-- versions: v4 v5 -->
Installs library-wide memory and formatting callbacks. Configure all five together before any other Capstone call. Pass zero for the handle and `(size_t)&mem` for the address of a populated `cs_opt_mem mem`. The library copies the function pointers.
<!-- endversions -->
<!-- versions: v6 -->
Installs library-wide memory and formatting callbacks. Configure all five together before any other Capstone call. Pass zero for the handle and `(uintptr_t)&mem` for the address of a populated `cs_opt_mem mem`. The library copies the function pointers.
<!-- endversions -->

```c
typedef void *(CAPSTONE_API *cs_malloc_t)(size_t size);
typedef void *(CAPSTONE_API *cs_calloc_t)(size_t nmemb, size_t size);
typedef void *(CAPSTONE_API *cs_realloc_t)(void *ptr, size_t size);
typedef void (CAPSTONE_API *cs_free_t)(void *ptr);
typedef int (CAPSTONE_API *cs_vsnprintf_t)(char *str, size_t size,
                                           const char *format, va_list ap);

typedef struct cs_opt_mem {
    cs_malloc_t malloc;
    cs_calloc_t calloc;
    cs_realloc_t realloc;
    cs_free_t free;
    cs_vsnprintf_t vsnprintf;
} cs_opt_mem;
```

Use compatible C library semantics, including zero-filled `calloc` storage and a `free` callback that accepts `NULL`. Keep the callbacks available for every handle and result allocation. Changing them while objects are alive can pair an allocation with the wrong deallocator. A build without default memory functions requires this setup or [cs_open](./engine.md#cs-open) returns `CS_ERR_MEMSETUP`.

### cs_opt_mem {#memory-fields}

Supply all five function pointers. Capstone uses the system routines by default in a standard build.

| Field | Type | Meaning and availability |
| --- | --- | --- |
| `malloc` | `cs_malloc_t` | Allocate uninitialized storage. |
| `calloc` | `cs_calloc_t` | Allocate and zero an array. The decoder relies on zero initialization. |
| `realloc` | `cs_realloc_t` | Resize a block from the same allocator family. |
| `free` | `cs_free_t` | Release a block. Accept `NULL` as a no-op. |
| `vsnprintf` | `cs_vsnprintf_t` | Format text into a bounded character buffer. |

### cs_malloc_t

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `size` | In | Requested allocation size in bytes. |

Return a suitably aligned block or `NULL` on failure. Its contents need no initialization.

### cs_calloc_t

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `nmemb` | In | Number of elements to allocate. |
| `size` | In | Size of one element in bytes. |

Return a zero-filled block for `nmemb` elements. Return `NULL` on failure, including when the total size cannot be represented.

### cs_realloc_t

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `ptr` | In/out | Block to resize. A null pointer requests a new block. |
| `size` | In | New total size in bytes. |

On success, return the new pointer and preserve the bytes common to both sizes. The block may move. For a nonzero request, failure returns `NULL` and leaves the original block valid.

### cs_free_t

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `ptr` | In | Block returned by this set of callbacks, or `NULL`. |

Release the block once. Return no value.

### cs_vsnprintf_t

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `str` | Out | Destination buffer. May be `NULL` only when `size` is zero. |
| `size` | In | Buffer capacity in bytes including the terminating null. Zero requests a length calculation only. |
| `format` | In | Null-terminated format string with `printf` conversion specifications. |
| `ap` | In | Argument list matching `format`. Use `va_copy` if you need to traverse it more than once. |

Return the length the output would have had without truncation, excluding the terminator. A nonnegative result at least as large as `size` indicates insufficient space. Return a negative value for an encoding error.
