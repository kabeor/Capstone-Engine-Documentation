# 配置解码器

切换汇编语法、启用指令详情或跳过数据，都可以直接设置 [Cs 对象](./engine.md#cs)的属性。设置会保留到下次调用，请在开始遍历前完成配置。如果需要同时使用两套配置，可以分别创建两个对象。

## 切换输出语法 {#syntax}

在 x86 上，`md.syntax` 默认为 `CS_OPT_SYNTAX_INTEL`。下面的程序分别用 Intel 和 AT&T 语法打印同一条指令。

<<< @/../examples/python/syntax.py

<<< @/../examples/python/syntax.txt

Intel 语法把目的操作数放在前面，AT&T 语法把它放在最后。如果程序按下标读取 `insn.operands`，请明确指定语法，并检查操作数类型。

## 指令详情与显示格式 {#formatting}

| 设置 | 作用 |
| --- | --- |
| `md.detail = True` | 解码时生成[指令详情](./instructions.md#operands)，默认关闭。 |
| `md.imm_unsigned = True` | 按无符号数显示立即数，默认关闭。仅部分架构支持。 |
| `md.mnemonic_setup(id, mnem)` | 修改某个指令 ID 对应的助记符。例如，从 `capstone.x86` 导入 `X86_INS_ADD` 后，可以用 `md.mnemonic_setup(X86_INS_ADD, "plus")` 把 `add` 显示为 `plus`。将 `mnem` 设为 `None` 即可恢复默认值。 |
<!-- versions: v6 -->

没有对应属性的选项可以用 `md.option(opt_type, opt_value)` 设置。第一个参数是选项类型，第二个参数是值或位掩码。例如，`md.option(CS_OPT_DETAIL, CS_OPT_ON | CS_OPT_DETAIL_REAL)` 请求原始指令的操作数。如果库拒绝该设置，方法会抛出 `CsError`。需要清除已开启的详情标志时，请新建 `Cs` 对象。

设置模式和语法时，请直接给 `md.mode` 和 `md.syntax` 赋值。用 `md.option` 传入 `CS_OPT_MODE` 或 `CS_OPT_SYNTAX` 后，Python 对应属性仍会返回旧值。

以 RISC-V 的 `li a0, 1` 为例。这里的 `li` 是 `addi a0, zero, 1` 的别名。下面分别请求别名和原始指令的操作数。

<<< @/../examples/python/aliases.py

<<< @/../examples/python/aliases.txt

两次显示的汇编文本相同。别名省略了源寄存器 `zero`，因此只有两个操作数。原始指令的详情中保留了这个寄存器。
<!-- endversions -->

## 切换模式 {#mode}

<!-- versions: v4 v5 -->
给 `md.mode` 赋值时，传入完整的模式掩码。以 ARM 为例，同一个解码器可以在 ARM 和 Thumb 模式之间切换。下面用两种模式解码同样的 4 个字节。
<!-- endversions -->
<!-- versions: v6 -->
请分别为 ARM 和 Thumb 创建 `Cs` 对象。启用 Thumb 后，即使执行 `md.mode = CS_MODE_ARM`，也只有 Python 属性变成了零，底层仍按 Thumb 解码。下面用两个对象分别解码同样的四个字节。
<!-- endversions -->

<<< @/../examples/python/thumb.py

<<< @/../examples/python/thumb.txt

在 ARM 模式下，一条指令占满了 4 个字节。切到 Thumb 模式后，第二条指令从偏移量 2 开始。两次解码都能成功，究竟该选哪种模式，还得看输入使用了哪种编码。

## 跳过无法解码的字节 {#skipdata}

默认情况下，遇到无法解码的字节序列，反汇编就会停止。设置 `md.skipdata = True` 后，Capstone 可以跳过这些字节并生成数据记录。数据记录的 `id` 为零，默认助记符为 `.byte`。每次跳过多少字节，可以沿用[架构的默认步长](../api/options.md#cs-opt-skipdata)，也可以用回调决定。
<!-- versions: v4 v5 -->

在 EVM 中，字节 `00` 对应合法指令 `STOP`，其 ID 为零。即使没有开启跳过数据功能，读取这条指令的 `insn.groups` 等信息也会触发 `CS_ERR_SKIPDATA`。
<!-- endversions -->
<!-- versions: v6 -->

::: warning EVM
EVM 指令 `STOP` 和数据记录的 ID 都是零。需要读取指令详情时，请关闭 `md.skipdata`。如果同时开启这两项，Python 在构造数据记录时就可能抛出 `ValueError`，循环体还来不及检查这条记录。
:::
<!-- endversions -->

假设某种文件格式用 `f0 90` 这两个字节作标记。下面的 x86 示例只跳过这对字节，遇到其他无法解码的内容就停止。

<<< @/../examples/python/skip_pair.py

<<< @/../examples/python/skip_pair.txt

`md.skipdata_setup` 接受一个 `(mnemonic, callback, user_data)` 元组，默认为 `(".byte", None, None)`。只改助记符时可以设置 `md.skipdata_mnem`。只改回调时，可以给 `md.skipdata_callback` 赋一个函数或 `(callback, user_data)` 元组。配置完仍需单独开启 `md.skipdata`。

| 回调参数 | 含义 |
| --- | --- |
| `code` | 指向输入字节的 ctypes 指针，只能读取 `size` 指定的范围。 |
| `size` | 当前缓冲区的字节数。 |
| `offset` | 解码失败处相对于缓冲区开头的字节偏移。注意区分这里的偏移量和 `disasm` 的起始地址参数。 |
| `user_data` | 通过 C 的 `void *` 传递的可选上下文。可以传 `None`，也可以传 ctypes 兼容的指针。使用指针时，调用方要保证它指向的数据始终有效。 |

回调返回要跳过的字节数。返回零或超过 `size - offset` 时停止解码。只有解码失败且剩余字节数够一个默认步长时，Capstone 才会调用回调。标记字节如果恰好能解码成合法指令，回调就看不到它们。如果已知数据区的起止位置，直接分开解码前后的代码即可。
<!-- versions: v4 -->

单条记录最多容纳 16 字节，回调每次跳过的长度应控制在这个范围内。
<!-- endversions -->
