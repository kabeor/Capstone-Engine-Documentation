# Disassembling with Cs

Create a `Cs` object for the architecture and mode of your input. You can reuse it for several buffers, even if each starts at a different address. The [first Python example](../guide/python.md#decode) uses one buffer and prints the resulting assembly.

## Cs(arch, mode) {#cs}

| Parameter | Meaning |
| --- | --- |
| `arch` | One architecture constant, such as `CS_ARCH_X86` or `CS_ARCH_ARM`. |
| `mode` | The encoding, register width or byte order for that architecture. Combine compatible flags with the bitwise OR operator. |

For example, `Cs(CS_ARCH_X86, CS_MODE_64)` decodes x86-64 on any host with the x86 backend. Check availability with `cs_support(CS_ARCH_X86)`. See [Architectures and modes](../guide/modes.md) for common combinations.

The `md.arch` and `md.mode` properties report the settings stored by Python. Invalid combinations can raise [CsError](./errors.md) during construction. To change architectures, create another `Cs` object. To switch modes on the same architecture, see [Switching modes](./options.md#mode).
<!-- versions: v6 -->

Use `import capstone as cs` to access constants by name. A wildcard import omits some names, including `cs.CS_MODE_PWR7` through `cs.CS_MODE_PWR10`, `cs.CS_OPT_SYNTAX_PERCENT` and `cs.CS_AC_READ_WRITE`. The binding does not define the C constants `CS_OPT_LITBASE` or `CS_OP_BOUND`.

Check specific architecture IDs with `cs_support`. Iterating over `range(cs.CS_ARCH_MAX)` skips ARC because `CS_ARCH_MAX` and `CS_ARCH_ARC` have the same value in Python.
<!-- endversions -->

## disasm and disasm_lite {#methods}

Both methods accept the same arguments and yield one result per instruction.

| Method | Result |
| --- | --- |
| `md.disasm(code, offset, count=0)` | A [CsInsn](./instructions.md) object with the instruction ID, bytes, assembly text and optional details. |
| `md.disasm_lite(code, offset, count=0)` | A tuple of `(address, size, mnemonic, op_str)`. Useful for a listing. |

| Parameter | Meaning |
| --- | --- |
<!-- versions: v4 -->
| `code` | Machine code as `bytes` or a nonempty `bytearray`. For hex text use `bytes.fromhex()` first. |
<!-- endversions -->
<!-- versions: v5 v6 -->
| `code` | Machine code as `bytes`, a nonempty `bytearray` or a contiguous byte-oriented `memoryview`. For hex text use `bytes.fromhex()`. |
<!-- endversions -->
| `offset` | Address assigned to the first byte. It affects instruction addresses and PC-relative targets. To start partway into a buffer, slice it first. |
| `count` | Optional instruction limit. Zero means no limit. A skipped data record also counts toward this limit. |

With `b""` both methods yield no results. An empty `bytearray()` raises `ValueError` when iteration starts.

## Print a listing {#listing}

Run `python listing.py`. The second column shows the length of each instruction in bytes.

<<< @/../examples/python/listing.py

<<< @/../examples/python/listing.txt

To decode just the second instruction, use `md.disasm_lite(code[3:], 0x1003, count=1)`. The slice removes three bytes. Increasing `offset` alone would still decode the first instruction, now at a different address.

## Consume the results {#iteration}

Both methods return generators. A second pass over the same exhausted generator yields nothing. Call the method again or save the results with `list(...)`. Use `next(md.disasm(code, 0x1000, count=1), None)` if you want a single instruction or `None`.

The [Python implementation](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/bindings/python/capstone/__init__.py) calls the native batch decoder when iteration begins. Breaking the loop early does not limit that initial work. Pass `count` to bound it. For a large buffer, resume at the end of the last decoded instruction and stop if a batch is empty.

The module also exposes `cs_disasm_lite(arch, mode, code, offset, count=0)` for a one-off listing. For instruction objects, use `Cs.disasm`. The older `cs_disasm_quick` helper can raise `CS_ERR_DETAIL` even when reading `mnemonic`.
<!-- versions: v6 -->

## Decode one instruction at a time {#disasm-iter}

`md.disasm_iter(code, offset)` takes a nonempty byte buffer and the address of its first byte. It yields `(address, size, mnemonic, op_str)` until decoding fails or the input ends. An empty buffer raises `ValueError`. There is no `count` argument. Break out of the loop to stop early.

::: warning Use a separate decoder for instruction details
Calling `disasm_iter` on a decoder with detail enabled can terminate the Python process without raising `CsError`. Use a fresh `Cs` object with the default settings for this iterator. If you need operands or register access, enable detail on a separate object and call `disasm`.
:::

<<< @/../examples/python/iterator.py

<<< @/../examples/python/iterator.txt
<!-- endversions -->
