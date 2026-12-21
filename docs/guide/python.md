# Python bindings

The `capstone` package lets you decode machine code directly from Python. The example below uses `Cs` to decode two x86-64 instructions and prints the address, mnemonic and operands of each one. The examples use Python 3.8 or later.

## Install the package {#install}

Create a virtual environment. On Linux and macOS, run

```sh
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, use PowerShell.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Save [requirements.txt](/requirements.txt) in the current directory. With the virtual environment active, run the following commands.
<!-- versions: v4 -->

The binding imports `pkg_resources`. The requirements file includes a compatible setuptools release so that this import also works in a fresh virtual environment.
<!-- endversions -->

```sh
python -m pip install -r requirements.txt
python -c "from importlib.metadata import version; print(version('capstone'))"
```

<!-- versions: v4 v5 -->
The second command reads the installed distribution metadata. Its output should match the release shown in the navigation bar. The binding’s `capstone.__version__` can lag behind the package. If the two disagree, [check which module and native library Python loaded](../python/errors.md#versions).
<!-- endversions -->
<!-- versions: v6 -->
The second command prints the installed package version. Python abbreviates prerelease suffixes, so compare the output with the version after `capstone==` in `requirements.txt`. If the package and native library disagree, [check what Python loaded](../python/errors.md#versions).
<!-- endversions -->

## Decode a byte string {#decode}

This program converts a hex string to bytes and prints each decoded instruction. Save it as `decode.py` and run `python decode.py`.

<<< @/../examples/decode.py

<<< @/../examples/decode.txt

`Cs(CS_ARCH_X86, CS_MODE_64)` selects 64-bit x86. The second argument to `md.disasm` assigns address `0x1000` to the first byte. The next instruction starts three bytes later, at `0x1003`.

`bytes.fromhex` turns each pair of hex digits into one byte. Passing `b"48"` would give the decoder two ASCII bytes, `34 38`, instead of the single byte `48`.

## Choose an interface {#interface}

Use [disasm_lite](../python/engine.md#listing) for a text listing. It yields `(address, size, mnemonic, op_str)` tuples. If you need the encoded bytes or instruction ID, use `disasm` to get [CsInsn objects](../python/instructions.md).

To inspect [registers](./registers.md) or [memory operands](./operands.md), set `md.detail = True` before decoding. If you get fewer instructions than expected, [check where decoding stopped](../python/errors.md#partial).
