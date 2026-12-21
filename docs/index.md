# Capstone

Capstone decodes machine code into assembly instructions. You supply the bytes, the target architecture and mode, and the address of the first byte. Capstone returns each instruction's address, size, mnemonic and operands.

<!-- versions: v4 v5 -->
[Release notes](https://github.com/capstone-engine/capstone/releases/tag/@capstone-tag@)
<!-- endversions -->
<!-- versions: v6 -->
This guide covers a prerelease of Capstone. The API may change before the stable release. See the [release notes](https://github.com/capstone-engine/capstone/releases/tag/@capstone-tag@).
<!-- endversions -->

## Decode two instructions {#decode}

With [cstool](./guide/install.md) installed, run this example on any host with the x86 backend enabled.

```sh
cstool x64 4889d84883c005 1000
```

```text
1000  48 89 d8     mov  rax, rbx
1003  48 83 c0 05  add  rax, 5
```

`x64` selects 64-bit x86. The final argument sets the starting address to `0x1000`. The first instruction takes three bytes, so the second starts at `0x1003`. The address labels the bytes you supplied. Capstone reads no memory at that address.

## Use the library {#library}

The [C](./guide/c.md), [C++](./guide/iterator.md) and [Python](./guide/python.md) examples decode the same seven bytes. To find out which registers `add` changes, including the flags register, see [Register access](./guide/registers.md).

If the output looks wrong, first check the [architecture and mode](./guide/modes.md). For example, in 32-bit x86 the initial `48` decodes as `dec eax` on its own.

Use the [C API index](./api/) to look up a function, its parameters and return value.
