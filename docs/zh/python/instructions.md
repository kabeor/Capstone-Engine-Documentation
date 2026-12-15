# 读取 CsInsn 指令信息

[md.disasm()](./engine.md#methods) 每解出一条指令，就返回一个 `CsInsn` 对象。打印汇编时可以直接读取地址和文本。在程序中判断指令类型和操作数时，使用指令 ID 和带类型的操作数，就不必解析可能随输出语法变化的文本。

## 基本属性 {#fields}

| 属性 | 含义 |
| --- | --- |
| `id` | 当前架构的指令 ID，例如 `X86_INS_ADD`。[数据记录](./options.md#skipdata)和 EVM 指令 `STOP` 的 ID 都是零。 |
| `address` | 指令首字节的地址，按传入的起始地址和已消耗的字节数计算。 |
| `size` | 指令编码占用的字节数。 |
| `bytes` | 保存原始字节的 `bytearray`。用 `insn.bytes.hex(" ")` 可以显示十六进制文本。 |
| `mnemonic` | 输出的助记符，包含自定义的拼写。 |
| `op_str` | 操作数文本。没有要显示的操作数时为空字符串。 |
<!-- versions: v6 -->
| `is_alias` | 为真时表示解码器识别出了指令别名。 |
| `alias_id` | 仅当 `is_alias` 为真时有效，取值由架构定义。 |
| `uses_alias_details` | 为真时表示操作数对应别名。 |
| `illegal` | 后端识别出这条指令，但判定其编码违反指令集规范。 |
<!-- endversions -->

<!-- versions: v5 -->
读取这些字段无需开启指令详情。精简版库无法提供两个文本字段。对于数据记录，即使实际跳过的字节更多，`size` 和 `bytes` 也最多只记录 24 个字节。
<!-- endversions -->
<!-- versions: v4 -->
读取这些字段无需开启指令详情。精简版库无法提供两个文本字段。
<!-- endversions -->
<!-- versions: v6 -->
读取这些字段无需开启指令详情。精简版库无法提供两个文本字段。对于数据记录，即使实际跳过的字节更多，`size` 和 `bytes` 也最多只记录 24 个字节。

对于 EVM，`insn.is_invalid_insn()` 检查 ID 是否为 `EVM_INS_INVALID`（`0xfe`）。对于其他架构，它检查 ID 是否为零。这个方法无法区分 EVM 的数据记录和 `STOP`。`illegal` 表示解码器识别出了指令，但编码违反指令集规范。开启详情后，可用 `insn.writeback` 判断基址寄存器是否会更新。
<!-- endversions -->

## 按类型查找操作数 {#operands}

**解码前**设置 `md.detail = True`，并保持开启直到查询结束。下面的程序从[入门示例](../guide/python.md#decode)中找出把立即数加到寄存器上的指令。这里使用 Intel 语法的操作数顺序。

<<< @/../examples/python/immediates.py

<<< @/../examples/python/immediates.txt

`insn.operands[0]` 取整条指令的第一个操作数。`insn.op_find(X86_OP_IMM, 1)` 查找第一个**立即数**。对于 `add rax, 5`，第一个立即数是整条指令的第二个操作数。

| 属性或方法 | 含义 |
| --- | --- |
| `operands` | 当前架构的操作数列表。先检查 `op.type`，再读取 `op.reg`、`op.imm` 或 [`op.mem`](../guide/operands.md)。部分架构不提供该列表。 |
| `op_count(op_type)` | 统计指定类型的操作数个数。类型常量取自当前架构。 |
| `op_find(op_type, position)` | 返回匹配的操作数对象，找不到时返回 `None`。序号从 1 开始。C 接口 [cs_op_index](../api/details.md#cs-op-index) 返回的是数组下标。 |

## 寄存器与指令组 {#queries}

请在解码前开启指令详情，并在查询前排除[数据记录](./options.md#skipdata)。

| 属性或方法 | 含义 |
| --- | --- |
| `regs_read`、`regs_write` | 隐式读取和写入的寄存器 ID 列表。 |
| `reg_read(reg_id)`、`reg_write(reg_id)` | 判断指定寄存器是否出现在相应的隐式访问列表里。 |
| `regs_access()` | 返回读取和写入的两个寄存器 ID 列表，同时包含显式和隐式访问。仅部分架构支持，示例见[寄存器读写](../guide/registers.md)。 |
| `groups` | 指令所属的组 ID 列表。一条指令可以属于多个组。 |
| `group(group_id)` | 判断指令是否属于指定组。例如，`insn.group(CS_GRP_CALL)` 可以判断它是否为调用指令。 |

## 从 ID 查名称 {#names}

`insn.reg_name(reg_id)` 和 `insn.group_name(group_id)` 查询给定 ID 的名称。`insn.insn_name()` 直接使用当前指令的 ID。这三个方法都可以在最后传入 `default`，指定查不到名称时的返回值，默认为 `None`。

手头已有 ID 时，可以直接用解码器的 `md.reg_name(reg_id)`、`md.group_name(group_id)` 或 `md.insn_name(insn_id)` 查询。名称由所选架构决定，标准构建无需开启指令详情就能查到。
