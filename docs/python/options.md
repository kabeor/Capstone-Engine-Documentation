# Configuring the decoder

Set properties on the [Cs object](./engine.md#cs) to choose the assembly syntax, inspect operands or skip data. Set them before iteration begins. They stay in effect across calls. If you need two configurations at the same time, use separate objects.

## Change the output syntax {#syntax}

On x86, `md.syntax` defaults to `CS_OPT_SYNTAX_INTEL`. The example prints the same instruction in Intel and AT&T syntax.

<<< @/../examples/python/syntax.py

<<< @/../examples/python/syntax.txt

In Intel syntax the destination comes first. In the AT&T output it comes last. If your code reads `insn.operands` by index, select a syntax explicitly and check the operand types.

## Details and formatting {#formatting}

| Setting | Effect |
| --- | --- |
| `md.detail = True` | Include [instruction details](./instructions.md#operands) when decoding. Off by default. |
| `md.imm_unsigned = True` | Print immediates as unsigned values on backends that support this option. Off by default. |
| `md.mnemonic_setup(id, mnem)` | Change the spelling of the mnemonic for one instruction ID. For example, with `X86_INS_ADD` imported from `capstone.x86`, use `md.mnemonic_setup(X86_INS_ADD, "plus")`. Pass `None` for `mnem` to restore the default. |
<!-- versions: v6 -->

Use `md.option(opt_type, opt_value)` for settings without a dedicated property. For example, `md.option(CS_OPT_DETAIL, CS_OPT_ON | CS_OPT_DETAIL_REAL)` requests the underlying instruction’s operands. Pass the option type first and the value or bitmask second. The method raises `CsError` if the library rejects the setting. Use a new `Cs` object to clear previously enabled detail flags.

Set the mode and syntax through `md.mode` and `md.syntax`. Calling `md.option` directly with `CS_OPT_MODE` or `CS_OPT_SYNTAX` leaves the corresponding Python property unchanged.

In this RISC-V example, `li a0, 1` is an alias for `addi a0, zero, 1`. Decode the same bytes twice to compare the two operand lists.

<<< @/../examples/python/aliases.py

<<< @/../examples/python/aliases.txt

Both calls print the same assembly text. The alias has two operands because it omits the source register `zero`. The underlying instruction has three operands, including `zero`.
<!-- endversions -->

## Switch modes {#mode}

<!-- versions: v4 v5 -->
Set `md.mode` to the complete mode mask. The ARM backend can switch between ARM and Thumb. This example decodes the same four bytes twice.
<!-- endversions -->
<!-- versions: v6 -->
Use separate `Cs` objects for ARM and Thumb. After enabling Thumb, setting `md.mode = CS_MODE_ARM` changes the Python property to zero but leaves the decoder in Thumb mode. The example decodes the same four bytes with each object.
<!-- endversions -->

<<< @/../examples/python/thumb.py

<<< @/../examples/python/thumb.txt

The ARM decoder consumes all four bytes as one instruction. In Thumb mode the second instruction starts at offset 2. Select the mode from what you know about the input. Both decodings succeeded.

## Skip undecodable bytes {#skipdata}

By default, decoding stops at the first sequence that cannot form an instruction. Set `md.skipdata = True` to produce data records instead. Each has `id == 0` and the default mnemonic `.byte`. Use [the default step for the architecture](../api/options.md#cs-opt-skipdata) or provide a callback.
<!-- versions: v4 v5 -->

For EVM, the byte `00` decodes to `STOP` with ID zero. Some queries, including `insn.groups`, raise `CS_ERR_SKIPDATA` for this instruction even when skipping is off.
<!-- endversions -->
<!-- versions: v6 -->

::: warning EVM
EVM `STOP` and skipped records both have ID zero. If you need details, leave `md.skipdata` off. With both options enabled, a skipped record can raise `ValueError` while Python constructs the instruction, before the loop body runs.
:::
<!-- endversions -->

Suppose a file format uses `f0 90` as a two-byte marker. In this x86 example, the callback accepts that pair and stops on any other decoding failure.

<<< @/../examples/python/skip_pair.py

<<< @/../examples/python/skip_pair.txt

`md.skipdata_setup` takes a tuple of `(mnemonic, callback, user_data)`. The default is `(".byte", None, None)`. To change only the label, set `md.skipdata_mnem`. To change only the callback, assign a function or a `(function, user_data)` pair to `md.skipdata_callback`. These settings do not enable skipping on their own.

| Callback parameter | Meaning |
| --- | --- |
| `code` | A ctypes pointer to the input bytes. Access only the range covered by `size`. |
| `size` | Length of this buffer in bytes. |
| `offset` | Byte index of the failed decode within this buffer. This is distinct from the starting address passed to `disasm`. |
| `user_data` | Optional context passed through a C `void *`. Use `None` or supply a ctypes-compatible pointer and keep the referenced data alive. |

Return the number of bytes to skip. Zero or a number larger than `size - offset` stops decoding. The callback runs only after decoding fails and at least one default step remains. If the marker bytes happen to encode a valid instruction, Capstone will decode it. When you know the data boundaries, pass the code on either side as separate buffers.
<!-- versions: v4 -->

Limit each skip to 16 bytes, the capacity of a single instruction record.
<!-- endversions -->
