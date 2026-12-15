# 寄存器读写

要查一条指令读写了哪些寄存器，可以用 Python 的 `insn.regs_access()` 或 C 的 [cs_regs_access](../api/details.md#cs-regs-access)。这两个接口也会列出指令隐式访问的寄存器。

## 读取寄存器列表 {#lists}

下面的例子用 [Python 绑定](./python.md)解码两条 x86-64 指令。调用 `md.disasm()` 之前，先设置 `md.detail = True` 开启指令详情。

把代码保存为 `registers.py`，运行 `python registers.py`。

<<< @/../examples/registers.py

<<< @/../examples/registers.txt

`regs_access()` 返回两个寄存器 ID 列表。示例用 `reg_name()` 把 ID 转换成名称，分别打印在 `read` 和 `write` 两行。列表中的顺序不代表处理器实际读写的顺序。

## 显式和隐式访问 {#implicit}

第二条指令 `add rax, 5` 读取 `rax` 的值，加上 5，再把结果写回 `rax`。这里的 `rax` 是显式操作数。加法还会更新标志寄存器 `rflags`。这是一次隐式写入，所以 `rflags` 只出现在写入列表中，汇编文本里看不到它。

`insn.regs_read` 和 `insn.regs_write` 只记录隐式访问。对比两条指令的写入列表，就能看出它们与 `regs_access()` 的区别。

| 指令 | `insn.regs_write` | `insn.regs_access()` 返回的写入列表 |
| --- | --- | --- |
| `mov rax, rbx` | 空 | `rax` |
| `add rax, 5` | `rflags` | `rflags`、`rax` |

使用 C API 时，先启用[指令详情](../api/options.md#cs-opt-detail)，再反汇编。只想判断指令是否隐式写入某个寄存器时，可以用 [cs_reg_write](../api/details.md#cs-reg-write)。不同架构支持的查询有所差异，读取输出数组前请先检查返回值。
