# Engine handles and errors

Open a decoder with [cs_open](#cs-open) and pass its [handle](./types.md#csh) to subsequent calls. The handle holds the architecture, mode, options and error state. After you free the results, release the handle with [cs_close](#cs-close).

If `cs_open` fails, pass the returned error code directly to [cs_strerror](#cs-strerror). Once the handle is open, [cs_errno](#cs-errno) lets you read the error stored on it.

## cs_open

```c
cs_err CAPSTONE_API cs_open(cs_arch arch, cs_mode mode, csh *handle);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `arch` | In | One [architecture](./types.md#cs-arch), such as `CS_ARCH_X86`. Reserve `CS_ARCH_ALL` for [cs_support](#cs-support). |
| `mode` | In | A [mode mask](../guide/modes.md) valid for `arch`. Combine compatible flags with bitwise OR. |
| `handle` | Out | Address of a writable `csh`. Use the new handle only on success. Failure can leave the previous value intact. |

On success, the function returns `CS_ERR_OK`. Instruction detail starts disabled. For x86-64, call `cs_open(CS_ARCH_X86, CS_MODE_64, &handle)`.

Common failures include `CS_ERR_ARCH` for an unavailable backend, `CS_ERR_MODE` for a rejected mode, `CS_ERR_MEM` for allocation failure and `CS_ERR_MEMSETUP` for missing memory callbacks. Pass the returned code directly to [cs_strerror](#cs-strerror).

## cs_close

```c
cs_err CAPSTONE_API cs_close(csh *handle);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In/out | Address of the open handle. On success `*handle` becomes zero. All copies of the original handle become invalid. |

Returns `CS_ERR_OK` on success or `CS_ERR_CSH` if `*handle` is already zero. Release the results with [cs_free](./disassembly.md#cs-free) before calling `cs_close(&handle)`. Never pass a null pointer.

## cs_version

```c
unsigned int CAPSTONE_API cs_version(int *major, int *minor);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `major` | Out | Optional pointer to an `int` for the API major number. Written only when `minor` is also non-null. |
| `minor` | Out | Optional pointer to an `int` for the API minor number. Written only when `major` is also non-null. |

`cs_version(NULL, NULL)` returns the same packed value as `CS_MAKE_VERSION(major, minor)`. If either pointer is null, neither output is written. The build header defines the patch number separately as `CS_VERSION_EXTRA`.

## cs_support

```c
bool CAPSTONE_API cs_support(int query);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `query` | In | One architecture ID or capability constant from the table below. Pass one value per call. |

Returns `true` when the loaded library supports the requested feature. An unknown query returns `false`. No handle is needed.

| Query | When the result is true |
| --- | --- |
| A specific `CS_ARCH_*` value | The build includes that architecture. |
| `CS_ARCH_ALL` | The build includes every architecture in this API version. |
| `CS_SUPPORT_DIET` | The library was built in diet mode, with reduced output and metadata. |
| `CS_SUPPORT_X86_REDUCE` | The build includes the reduced x86 backend. |

Use `cs_open` to check whether the backend accepts a particular mode.

## cs_option

```c
<!-- versions: v4 v5 -->
cs_err CAPSTONE_API cs_option(csh handle, cs_opt_type type, size_t value);
<!-- endversions -->
<!-- versions: v6 -->
cs_err CAPSTONE_API cs_option(csh handle, cs_opt_type type, uintptr_t value);
<!-- endversions -->
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle to configure. Pass `0` for the library-wide [CS_OPT_MEM](./options.md#cs-opt-mem). |
| `type` | In | One [cs_opt_type](./options.md) selector. Set each option in a separate call. |
<!-- versions: v4 v5 -->
| `value` | In | The selected option's constant, mode mask or structure address cast to `size_t`. Use `CS_OPT_ON` to enable a switch. |
<!-- endversions -->
<!-- versions: v6 -->
| `value` | In | The selected option's constant, mode mask or structure address cast to `uintptr_t`. Use `CS_OPT_ON` to enable a switch. |
<!-- endversions -->

For example, `cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON)` enables instruction detail. Set it before allocating an iterator slot.

Check the return value directly. Success is `CS_ERR_OK`. A zero handle yields `CS_ERR_CSH` except for the global `CS_OPT_MEM` option. A rejected mode change or syntax can return `CS_ERR_OPTION`. Some backends ignore options they do not implement.

## cs_errno

```c
cs_err CAPSTONE_API cs_errno(csh handle);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `handle` | In | Handle used for the operation you are checking. Read it immediately after that operation. |

Returns the last `cs_err` stored on the handle, or `CS_ERR_CSH` for a zero handle. Reading the error leaves it intact. Other calls can clear it or leave an earlier value in place.

A [disassembly](./disassembly.md) can stop at an undecodable byte with `CS_ERR_OK`. To detect an incomplete decode, also check how much input remains.

## cs_strerror

```c
const char *CAPSTONE_API cs_strerror(cs_err code);
```

| Parameter | Direction | Meaning |
| --- | --- | --- |
| `code` | In | A [cs_err](./types.md#cs-err) returned by a function or obtained from [cs_errno](#cs-errno). |

Returns a library-owned string, or `"Unknown error code"` for an unknown value. Do not modify or free the string. Compare error codes in program logic and use the text for diagnostics.
<!-- versions: v6 -->

## Explicit backend registration {#registration}

The default build registers backends automatically. If you built the library with `CAPSTONE_USE_ARCH_REGISTRATION=ON`, call the registration function for each backend you need before checking support or opening a handle. For example, call `cs_arch_register_x86()` before `cs_open(CS_ARCH_X86, ...)`. Each function takes no arguments and returns no value. Registration cannot add a backend omitted at build time.

For HPPA or Xtensa, leave `CAPSTONE_USE_ARCH_REGISTRATION` off. Neither backend has a public registration function.

```c
void CAPSTONE_API cs_arch_register_arm(void);
void CAPSTONE_API cs_arch_register_aarch64(void);
void CAPSTONE_API cs_arch_register_mips(void);
void CAPSTONE_API cs_arch_register_x86(void);
void CAPSTONE_API cs_arch_register_powerpc(void);
void CAPSTONE_API cs_arch_register_sparc(void);
void CAPSTONE_API cs_arch_register_systemz(void);
void CAPSTONE_API cs_arch_register_xcore(void);
void CAPSTONE_API cs_arch_register_m68k(void);
void CAPSTONE_API cs_arch_register_tms320c64x(void);
void CAPSTONE_API cs_arch_register_m680x(void);
void CAPSTONE_API cs_arch_register_evm(void);
void CAPSTONE_API cs_arch_register_mos65xx(void);
void CAPSTONE_API cs_arch_register_wasm(void);
void CAPSTONE_API cs_arch_register_bpf(void);
void CAPSTONE_API cs_arch_register_riscv(void);
void CAPSTONE_API cs_arch_register_sh(void);
void CAPSTONE_API cs_arch_register_tricore(void);
void CAPSTONE_API cs_arch_register_alpha(void);
void CAPSTONE_API cs_arch_register_loongarch(void);
void CAPSTONE_API cs_arch_register_arc(void);
```
<!-- endversions -->
