# Iteration in C++

If you process each instruction once, you can reuse a single `cs_insn` instead of keeping an array of results. This C++ example calls [cs_disasm_iter](../api/disassembly.md#cs-disasm-iter) in a loop. Each successful call fills the same record and advances the input cursor.

<<< @/../examples/iterate.cpp

## Build the examples {#build}

After [installing the static library](./install.md), run these commands from the root of the [documentation repository](https://github.com/kabeor/Capstone-Engine-Documentation). The [CMake project](https://github.com/kabeor/Capstone-Engine-Documentation/blob/master/examples/CMakeLists.txt) builds `decode.c`, `iterate.cpp` and `skipdata.c`.

```sh
cmake -S examples -B build -DCMAKE_PREFIX_PATH="$HOME/.local"
cmake --build build
./build/iterate
```

For the Visual Studio generator, use PowerShell.

```powershell
cmake -S examples -B build -DCMAKE_PREFIX_PATH="$HOME/capstone"
cmake --build build --config Release
.\build\Release\iterate.exe
```

The output matches the [C example](./c.md).

<<< @/../examples/decode.txt

## Follow the cursor {#cursor}

Each successful call updates three variables. `insn->address` identifies the instruction just decoded. `address` already points to the next one.

| After decoding | `cursor - code` | `left` | `address` |
| --- | ---: | ---: | ---: |
| `mov rax, rbx` | 3 | 4 | `0x1003` |
| `add rax, 5` | 7 | 0 | `0x1007` |

A return value of `false` ends the loop. If `left` is zero, the entire input was consumed. Otherwise, inspect the bytes at `cursor` before deciding whether to [skip data](./skipdata.md).

[cs_malloc](../api/disassembly.md#cs-malloc) allocates one slot. Each call reuses it, so copy any fields you need before the next call. If you enable instruction detail, do so before `cs_malloc`. Copying a `cs_insn` struct alone leaves the copy pointing to the same `detail` storage.
