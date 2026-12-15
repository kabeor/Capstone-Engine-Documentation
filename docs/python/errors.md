# Errors and incomplete input

A loop over `md.disasm()` can end with bytes left over. Check how much input was consumed if your program expects a complete decode. Handle errors reported by the library separately with `CsError`.

## Detect a partial decode {#partial}

In the [first Python example](../guide/python.md#decode), the final byte holds the immediate value for `add`. This example omits that byte.

<<< @/../examples/python/incomplete.py

<<< @/../examples/python/incomplete.txt

The first instruction still decodes. The next instruction is incomplete, so iteration ends at byte 3 without raising an exception. If the first instruction is incomplete, the iterator may yield nothing.

<!-- versions: v5 v6 -->
This check assumes the default `count=0` and skipping disabled. A positive limit can leave valid instructions unread. A custom [skip callback](./options.md#skipdata) can advance farther than a data record's `size`.
<!-- endversions -->
<!-- versions: v4 -->
This check assumes the default `count=0` and skipping disabled. A positive limit can leave valid instructions unread.
<!-- endversions -->

## Handle CsError {#cserror}

Put both `Cs(...)` and the loop inside the `try` block. Since `disasm()` returns a generator, decoding errors can surface when you iterate. Compare `err.errno` with the named constants in `capstone`. Use `str(err)` for a diagnostic message.

| Code | What to check |
| --- | --- |
| `CS_ERR_ARCH` | Check `cs_support(arch)`. A particular query can also be unavailable on an otherwise supported backend. |
| `CS_ERR_MODE` | Check the [mode flags](../guide/modes.md) passed to `Cs`. |
| `CS_ERR_OPTION` | Check whether the backend accepts the requested setting. |
| `CS_ERR_DETAIL` | Enable `md.detail` and decode again. Changing the setting cannot add details to an existing result. |
| `CS_ERR_SKIPDATA` | Check that you are querying an instruction. See [EVM and skipped records](./options.md#skipdata) for the special case of `STOP`. |
| `CS_ERR_DIET` | Check `md.diet`. A diet build omits text and some metadata. |
| `CS_ERR_VERSION` | Compare the native API and the Python binding as described below. |

## Check the installed package and native library {#versions}

Run these commands with the same Python interpreter as your application.

```sh
python -m pip show capstone
python -c "import capstone as cs; print(cs.__file__); print(cs.cs_version(), cs.version_bind())"
```

The first command shows the package release. The second prints the imported module path, then the API versions of the loaded native library and the binding. Each tuple contains the major number, minor number and their packed value. Compare the first two entries in each tuple.

If importing `capstone` raises `ModuleNotFoundError`, check that you [installed the package](../guide/python.md#install) in this environment. If Python finds the module but raises `ImportError` while loading the native library, check the interpreter architecture and any `LIBCAPSTONE_PATH` override. The binding searches that directory before the bundled library.
