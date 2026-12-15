# 用 Cs 反汇编

先根据输入的架构和模式创建一个 `Cs` 对象。只要架构和模式相同，即使每段机器码的起始地址不同，也可以复用同一个对象。[入门示例](../guide/python.md#decode)演示了如何解码一段字节并打印汇编文本。

## Cs(arch, mode) {#cs}

| 参数 | 含义 |
| --- | --- |
| `arch` | 目标架构，例如 `CS_ARCH_X86` 或 `CS_ARCH_ARM`。 |
| `mode` | 该架构的指令编码、寄存器宽度或字节序。多个兼容的标志可以按位或组合。 |

只要库中包含 x86 后端，就能用 `Cs(CS_ARCH_X86, CS_MODE_64)` 解码 x86-64 指令。可用 `cs_support(CS_ARCH_X86)` 检查后端是否可用。常用参数组合见[架构与模式](../guide/modes.md)。

架构与模式不兼容时，创建对象可能抛出 [CsError](./errors.md)。`md.arch` 和 `md.mode` 显示 Python 保存的设置。更换架构时需要另建一个 `Cs` 对象。同一架构下的注意事项见[切换模式](./options.md#mode)。
<!-- versions: v6 -->

建议用 `import capstone as cs` 导入模块，再通过模块名访问常量。使用 `from capstone import *` 会漏掉 `CS_MODE_PWR7` 到 `CS_MODE_PWR10`、`CS_OPT_SYNTAX_PERCENT` 和 `CS_AC_READ_WRITE` 等名称。C 头文件中的 `CS_OPT_LITBASE` 和 `CS_OP_BOUND` 在 Python 绑定中没有定义。

查询架构支持情况时，请将具体的架构 ID 传给 `cs_support`。Python 中的 `CS_ARCH_MAX` 与 `CS_ARCH_ARC` 值相同，用 `range(cs.CS_ARCH_MAX)` 遍历会漏掉 ARC。
<!-- endversions -->

## disasm 和 disasm_lite {#methods}

两个方法的参数相同，每次迭代都返回一条指令。

| 方法 | 每次迭代得到的结果 |
| --- | --- |
| `md.disasm(code, offset, count=0)` | 一个 [CsInsn](./instructions.md) 对象，包含指令 ID、原始字节、汇编文本和可选的指令详情。 |
| `md.disasm_lite(code, offset, count=0)` | 一个 `(address, size, mnemonic, op_str)` 元组，适合打印指令列表。 |

| 参数 | 含义 |
| --- | --- |
<!-- versions: v4 -->
| `code` | 机器码，使用 `bytes` 或非空的 `bytearray`。如果拿到的是十六进制文本，先用 `bytes.fromhex()` 转换。 |
<!-- endversions -->
<!-- versions: v5 v6 -->
| `code` | 机器码，可传入 `bytes`、非空的 `bytearray` 或按字节访问的连续 `memoryview`。十六进制文本可先用 `bytes.fromhex()` 转换。 |
<!-- endversions -->
| `offset` | 为首字节指定的地址，影响指令地址和 PC 相对寻址的结果。要从缓冲区中间开始解码，先对输入切片。 |
| `count` | 可选，限制最多解码多少条指令。默认值 `0` 表示不限条数。跳过数据生成的记录也计入这个上限。 |

传入 `b""` 时，两种方法都不会返回任何指令。传入空的 `bytearray()` 则会在开始迭代时抛出 `ValueError`。

## 打印指令列表 {#listing}

将下面的程序保存为 `listing.py`，运行 `python listing.py`。输出的第二列是每条指令占用的字节数。

<<< @/../examples/python/listing.py

<<< @/../examples/python/listing.txt

只想解码第二条指令时，可以用 `md.disasm_lite(code[3:], 0x1003, count=1)`。切片使输入跳过了前 3 个字节。如果只把 `offset` 改为 `0x1003`，解出的仍是第一条指令，只是地址变了。

## 遍历结果 {#iteration}

两个方法都返回生成器。生成器耗尽后，再遍历一次就没有结果了。需要重复读取时，可以重新调用方法，或用 `list(...)` 保存结果。只想取第一条指令时，可以写 `next(md.disasm(code, 0x1000, count=1), None)`，无法解码时会得到 `None`。

[Python 绑定](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/bindings/python/capstone/__init__.py)在开始迭代时调用原生库批量解码。提前退出循环时，这批指令已经解码完毕。要限制每批的条数，请传入 `count`。处理较长的输入时，可以从上一批最后一条指令的末尾继续，某一批没有返回任何指令时就停止。

临时打印一段汇编时，也可以直接调用模块函数 `cs_disasm_lite(arch, mode, code, offset, count=0)`。需要指令对象时建议用 `Cs.disasm`。旧接口 `cs_disasm_quick` 返回的对象即使只读取 `mnemonic`，也可能触发 `CS_ERR_DETAIL`。
<!-- versions: v6 -->

## 逐条读取指令 {#disasm-iter}

`md.disasm_iter(code, offset)` 接受非空字节缓冲区和首字节地址。每次迭代返回 `(address, size, mnemonic, op_str)`，解码失败或输入耗尽时结束。传入空缓冲区会抛出 `ValueError`。这个接口没有 `count` 参数，读够所需条数后可以直接退出循环。

::: warning 请用未开启指令详情的新对象调用 disasm_iter
开启指令详情后调用 `disasm_iter` 可能导致 Python 进程直接崩溃，无法用 `except CsError` 捕获。请为这个迭代器新建一个 `Cs` 对象，保留默认设置。需要读取操作数或寄存器信息时，在另一个对象上开启详情并调用 `disasm`。
:::

<<< @/../examples/python/iterator.py

<<< @/../examples/python/iterator.txt
<!-- endversions -->
