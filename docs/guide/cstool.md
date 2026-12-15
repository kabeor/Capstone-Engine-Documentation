# Using cstool

`cstool` is the command-line tool built with Capstone. It decodes a hex string and prints one line per instruction.

## Syntax {#syntax}

```text
cstool -v
<!-- versions: v4 v5 -->
cstool [-d] [-s] [-u] <arch+mode> <hex-bytes> [start-address]
<!-- endversions -->
<!-- versions: v6 -->
cstool [-d] [-r] [-a] [-s] [-u] <arch+mode> <hex-bytes> [start-address]
<!-- endversions -->
```

The architecture and mode token selects the decoder and its initial mode. The start address is hexadecimal and defaults to 0. The byte string accepts spaces and common separators, so `"90 91"`, `"0x90 0x91"`, `"\x90\x91"`, `"90,91"`, and `"90;91"` describe the same two bytes.

| Option | Effect |
| --- | --- |
| `-d` | Print instruction details after each line |
<!-- versions: v6 -->
| `-r` | Show details for the underlying instruction even when an alias is printed |
| `-a` | Use Capstone register aliases where available |
<!-- endversions -->
| `-s` | Decode in SKIPDATA mode |
| `-u` | Print immediate operands as unsigned values |
| `-v` | Print the version and enabled backends |
<!-- versions: v6 -->

Append mode and syntax options to the architecture name. For example, `arm+thumb` selects Thumb and `x64+att` selects AT&T syntax.
<!-- endversions -->

## Output {#output}

```sh
cstool x64 4889d84883c005 1000
```

```text
1000  48 89 d8      mov	rax, rbx
1003  48 83 c0 05   add	rax, 5
```

The first column is the instruction address in hexadecimal without a `0x` prefix. The second column contains the instruction bytes. The mnemonic and operands follow. The address labels the supplied bytes. Capstone does not read memory at that address.

<!-- versions: v5 v6 -->
x86 output pads the byte column to 16 bytes. RISC-V pads it to 4 bytes, and SystemZ to 6 bytes. This keeps instruction text aligned when instruction lengths vary.
<!-- endversions -->
<!-- versions: v4 -->
In x86 listings, cstool pads the byte column to 16 bytes so that mnemonics line up.
<!-- endversions -->

## Instruction details {#details}

Pass `-d` to print the structured instruction after each line. The fields depend on the architecture.

```sh
cstool -d x64 "48 8b 05 10 00 00 00"
```

```text
<!-- versions: v5 v6 -->
 0  48 8b 05 10 00 00 00  mov	rax, qword ptr [rip + 0x10]
	ID: 460 (mov)
<!-- endversions -->
<!-- versions: v4 -->
 0  48 8b 05 10 00 00 00    mov	rax, qword ptr [rip + 0x10]
	ID: 449 (mov)
<!-- endversions -->
	Prefix:0x00 0x00 0x00 0x00
	Opcode:0x8b 0x00 0x00 0x00
	rex: 0x48
	addr_size: 8
	modrm: 0x5
	disp: 0x10
	sib: 0x0
	op_count: 2
		operands[0].type: REG = rax
		operands[0].size: 8
		operands[0].access: WRITE
		operands[1].type: MEM
			operands[1].mem.base: REG = rip
			operands[1].mem.disp: 0x10
		operands[1].size: 8
		operands[1].access: READ
	Registers read: rip
	Registers modified: rax
```

Operand 1 is a memory operand with base `rip` and displacement `0x10`. See [Memory operands](./operands.md) to calculate the address in Python.

## Immediates {#immediates}

`-u` changes how signed immediates are printed. The encoded bytes stay the same.

```sh
cstool x32 "83 c0 ff"
cstool -u x32 "83 c0 ff"
```

```text
 0  83 c0 ff      add	eax, -1
 0  83 c0 ff      add	eax, 0xffffffff
```

Both lines show the same immediate value. In 32 bits, the two’s complement representation of `-1` is `0xffffffff`.

## SKIPDATA mode {#skipdata}

`-s` keeps decoding after bytes that do not form a valid instruction. The skipped bytes appear as a `.byte` pseudo-instruction.

```sh
cstool -s x32 "90 f0 90"
```

```text
 0  90            nop
 1  f0            .byte	0xf0
 2  90            nop
```

The default skip length is architecture-specific. [Skipping data](./skipdata.md) explains the behavior, the default lengths, and the callback interface.

## Version and backends {#version}

```sh
cstool -v
```

<!-- versions: v4 v5 -->
The first line reports the version. The second lists the backends enabled at build time, for example `x86=1 arm=1 arm64=1`. A backend that was disabled during configuration is absent from this line and cannot be selected as an `arch+mode` value.
<!-- endversions -->
<!-- versions: v6 -->
The first line reports the version. The second lists the backends enabled at build time, for example `x86=1 arm=1 aarch64=1`. A backend that was disabled during configuration is absent from this line and cannot be selected as an `arch+mode` value.
<!-- endversions -->

See [Architectures and modes](./modes.md) for the mode names and their API equivalents.
