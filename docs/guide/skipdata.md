# Skipping data

By default, Capstone stops at the first byte sequence it cannot decode. [CS_OPT_SKIPDATA](../api/options.md#cs-opt-skipdata) lets it report the skipped bytes as a data record and try again. The option has no effect on bytes that happen to form a valid instruction.

For the Python equivalent, see [md.skipdata and its callback](../python/options.md#skipdata).

## Try the default behavior {#enable}

In this 32-bit x86 example, Capstone decodes the first `90` as `nop` and cannot decode `f0 90`. With `-s`, cstool skips one byte and tries again at offset 2.

```sh
cstool -s x32 "90 f0 90 90"
```

```text
 0  90  nop
 1  f0  .byte  0xf0
 2  90  nop
 3  90  nop
```

The [default skip length](../api/options.md#cs-opt-skipdata) depends on the architecture and mode. If fewer bytes remain than the default length, decoding stops before the callback can run.

## Choose how many bytes to skip {#customize}

Suppose the input format uses `f0 90` as a two-byte marker. The following callback skips the entire marker and stops on any other decoding failure. Build and run the `skipdata` target in the [example project](./iterator.md#build).

<<< @/../examples/skipdata.c

<<< @/../examples/skipdata.txt

[cs_disasm](../api/disassembly.md#cs-disasm) supplies the entire buffer to the callback. At the marker, `size` is 4 and `offset` is 1. With [cs_disasm_iter](../api/disassembly.md#cs-disasm-iter), the buffer starts at the marker, so `size` is 3 and `offset` is 0. In both cases `size - offset` is the number of bytes left.

## Recognize a data record {#behavior}

In the x86 example, `id == 0` identifies a data record. Both `cs_disasm` and `cs_disasm_iter` count a successful skip as a result. The iterator can retain a non-null `detail` pointer. Do not read it for a data record.

EVM uses ID zero for the valid instruction `STOP` (byte `00`). If you need to distinguish it from data, leave skipping off and decode the known code regions separately.

<!-- versions: v5 v6 -->
A callback can skip more than 24 bytes. The cursor advances by the full amount, but `size` and `bytes` in `cs_insn` only describe the first 24 bytes.
<!-- endversions -->
<!-- versions: v4 -->
Keep each skip within the 16-byte `cs_insn.bytes` array and the remaining input.
<!-- endversions -->

If you already know where a data region begins and ends, decode the code on either side separately. Otherwise, bytes inside the region may decode as instructions and the callback will never see them.
