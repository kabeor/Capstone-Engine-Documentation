# Disassembly in C

To decode a buffer in C, open a handle for the target architecture with [cs_open](../api/engine.md#cs-open), then pass the bytes to [cs_disasm](../api/disassembly.md#cs-disasm). The function returns the instruction count and writes the address of the result array to its last argument.

[Install the headers and static library](./install.md), then save this x86-64 example as `decode.c`.

<<< @/../examples/decode.c

## Build and run {#build}

On Linux or macOS, use the installation prefix from the installation guide. If CMake installed the library in `lib64`, change `lib` to `lib64`.

```sh
cc -std=c99 -I"$HOME/.local/include" decode.c "$HOME/.local/lib/libcapstone.a" -o decode
./decode
```

On Windows, open Developer PowerShell for Visual Studio and select the same target architecture you used to build Capstone.

```powershell
cl /nologo /MD /I"$HOME/capstone/include" decode.c "$HOME/capstone/lib/capstone.lib"
.\decode.exe
```

Both commands produce the same output.

<<< @/../examples/decode.txt

## Check how much input was decoded {#consumed}

`sizeof(code)` counts bytes. The next two arguments to `cs_disasm` give the starting address and the instruction limit. A limit of `0` lets Capstone continue as long as it can decode instructions.

Try removing the last byte, `0x05`. The second instruction now lacks its immediate operand. `cs_disasm` returns `1` because the first instruction is complete. The program prints that instruction and reports `Stopped at byte 3`.

A short decode can leave [cs_errno](../api/engine.md#cs-errno) at `CS_ERR_OK`. Sum the instruction sizes to check how much of the input Capstone consumed.

## Release the result {#release}

Pass the instruction count returned by `cs_disasm` to [cs_free](../api/disassembly.md#cs-free). Close the handle after freeing the array. If you only need one instruction at a time, the [iterator](./iterator.md) lets you reuse a single result slot.
