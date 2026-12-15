# 名称与指令详情

Capstone 用 ID 表示寄存器、指令和指令组。要把 ID 转换成名称，分别调用 [cs_reg_name](#cs-reg-name)、[cs_insn_name](#cs-insn-name) 和 [cs_group_name](#cs-group-name)。这些函数按句柄指定的架构解释 ID，无需开启指令详情。

要查询一条指令属于哪些组、读写哪些寄存器或使用了哪些操作数，请在反汇编前开启 [CS_OPT_DETAIL](./options.md#cs-opt-detail)，并保持开启直到查询结束。

## cs_reg_name

```c
const char *CAPSTONE_API cs_reg_name(csh handle, unsigned int reg_id);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 已打开的句柄，其架构决定如何解释该 ID。 |
| `reg_id` | 输入 | 寄存器 ID，例如 `X86_REG_RAX`。不同架构下同一数值可能指向不同的寄存器。 |

返回只读名称。句柄为零或名称不可用时返回 `NULL`。请勿释放返回的指针。

## cs_insn_name

```c
const char *CAPSTONE_API cs_insn_name(csh handle, unsigned int insn_id);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 已打开的句柄，其架构决定如何解释该 ID。 |
| `insn_id` | 输入 | 当前架构的指令 ID。查询名称前先排除[数据记录](../guide/skipdata.md#behavior)。 |

返回指令名称。句柄为零或名称不可用时返回 `NULL`。要看实际输出的助记符，包括[自定义助记符](./options.md#cs-opt-mnemonic)，请读 `insn->mnemonic`。

## cs_group_name

```c
const char *CAPSTONE_API cs_group_name(csh handle, unsigned int group_id);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 已打开的句柄，其架构决定如何解释该 ID。 |
| `group_id` | 输入 | 指令组 ID。传入 `insn->detail->groups[i]` 的值，其中 `i < groups_count`。 |

返回只读名称。句柄为零或名称不可用时返回 `NULL`。请勿释放返回的指针。

## cs_insn_group

```c
bool CAPSTONE_API cs_insn_group(csh handle, const cs_insn *insn,
                                unsigned int group_id);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 解码该指令所用的句柄，须保持[指令详情](./options.md#cs-opt-detail)开启。 |
| `insn` | 输入 | 指向尚未释放的[指令记录](./types.md#cs-insn)。要求 ID 非零且 `detail` 有效。 |
| `group_id` | 输入 | 通用或架构专用的指令组 ID，例如 `CS_GRP_CALL`。 |

指令所属的任一组匹配时返回 `true`。未匹配、句柄为零或详情不可用时返回 `false`。

## cs_reg_read

```c
bool CAPSTONE_API cs_reg_read(csh handle, const cs_insn *insn,
                              unsigned int reg_id);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 解码该指令所用的句柄，须保持[指令详情](./options.md#cs-opt-detail)开启。 |
| `insn` | 输入 | 指向尚未释放的[指令记录](./types.md#cs-insn)。要求 ID 非零且 `detail` 有效。 |
| `reg_id` | 输入 | 在 `insn->detail->regs_read` 中查找的寄存器 ID。 |

指令隐式读取该寄存器时返回 `true`。若只有显式读取，或句柄为零、详情不可用，则返回 `false`。要同时查询显式和隐式访问，请用 [cs_regs_access](#cs-regs-access)。

## cs_reg_write

```c
bool CAPSTONE_API cs_reg_write(csh handle, const cs_insn *insn,
                               unsigned int reg_id);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 解码该指令所用的句柄，须保持[指令详情](./options.md#cs-opt-detail)开启。 |
| `insn` | 输入 | 指向尚未释放的[指令记录](./types.md#cs-insn)。要求 ID 非零且 `detail` 有效。 |
| `reg_id` | 输入 | 在 `insn->detail->regs_write` 中查找的寄存器 ID。 |

指令隐式写入该寄存器时返回 `true`。若只有显式写入，或句柄为零、详情不可用，则返回 `false`。要同时查询显式和隐式访问，请用 [cs_regs_access](#cs-regs-access)。

## cs_regs_access

```c
cs_err CAPSTONE_API cs_regs_access(csh handle, const cs_insn *insn,
                                    cs_regs regs_read, uint8_t *regs_read_count,
                                    cs_regs regs_write, uint8_t *regs_write_count);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 解码该指令所用的句柄，须保持[指令详情](./options.md#cs-opt-detail)开启。 |
| `insn` | 输入 | 指向尚未释放的[指令记录](./types.md#cs-insn)。要求 ID 非零且 `detail` 有效。 |
| `regs_read` | 输出 | 调用方提供的 [cs_regs](./types.md#cs-regs) 数组，接收读取的所有寄存器 ID，包括显式操作数。 |
| `regs_read_count` | 输出 | 指向可写的 `uint8_t` 变量。成功时写入 `regs_read` 的有效元素数。 |
| `regs_write` | 输出 | 另一个 `cs_regs` 数组，接收写入的寄存器 ID，包括标志寄存器等隐式写入。 |
| `regs_write_count` | 输出 | 指向另一个 `uint8_t` 变量，接收 `regs_write` 的有效元素数。 |

即使只关心读取或写入，也要提供全部四个输出参数。计数变量无需预先填入数组容量。返回 `CS_ERR_OK` 时，同一寄存器可能同时出现在两个列表中。

```c
cs_regs reads, writes;
uint8_t nr, nw;
cs_err err = cs_regs_access(handle, insn, reads, &nr, writes, &nw);
if (err == CS_ERR_OK) {
    printf("%u reads, %u writes\n", (unsigned)nr, (unsigned)nw);
}
```

<!-- versions: v5 -->
ARM、ARM64、x86、BPF、M680X、SH 和 TriCore 支持此查询。后端未提供寄存器访问回调时返回 `CS_ERR_ARCH`。其他错误包括 `CS_ERR_DIET`、`CS_ERR_DETAIL` 和 `CS_ERR_SKIPDATA`。调用失败时请忽略所有输出。
<!-- endversions -->
<!-- versions: v4 -->
ARM、ARM64、x86、M680X 支持此查询。后端未提供寄存器访问回调时返回 `CS_ERR_ARCH`。其他错误包括 `CS_ERR_DIET`、`CS_ERR_DETAIL` 和 `CS_ERR_SKIPDATA`。调用失败时请忽略所有输出。
<!-- endversions -->
<!-- versions: v6 -->
ARM、AArch64、ARC、Alpha、BPF、HPPA、LoongArch、M680X、M68K、MIPS、RISC-V、SH、TriCore、x86、Xtensa 支持此查询。后端未提供寄存器访问回调时返回 `CS_ERR_ARCH`。其他错误包括 `CS_ERR_DIET`、`CS_ERR_DETAIL` 和 `CS_ERR_SKIPDATA`。调用失败时请忽略所有输出。
<!-- endversions -->

## cs_op_count

```c
int CAPSTONE_API cs_op_count(csh handle, const cs_insn *insn,
                             unsigned int op_type);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 解码该指令所用的句柄，须保持[指令详情](./options.md#cs-opt-detail)开启。 |
| `insn` | 输入 | 指向尚未释放的[指令记录](./types.md#cs-insn)。要求 ID 非零且 `detail` 有效。 |
| `op_type` | 输入 | 当前架构的操作数类型，例如 `X86_OP_MEM` 或 `ARM_OP_REG`。 |

返回匹配的操作数个数。一个内存操作数即使同时包含基址和变址寄存器，也只计一次。

<!-- versions: v5 -->
没有匹配项时返回零。句柄为零、详情不可用或记录为跳过的数据时返回 `-1`。此函数未处理 SH 架构，因此会返回 `-1` 并设置 `CS_ERR_HANDLE`。EVM 分支返回零。
<!-- endversions -->
<!-- versions: v4 -->
没有匹配项时返回零。句柄为零、详情不可用或记录为跳过的数据时返回 `-1`。EVM 分支返回零。
<!-- endversions -->
<!-- versions: v6 -->
没有匹配项时返回零。句柄为零、详情不可用或记录为跳过的数据时返回 `-1`。此函数未处理 SH 和 Xtensa 架构，因此会返回 `-1` 并设置 `CS_ERR_HANDLE`。EVM 分支返回零。
<!-- endversions -->

## cs_op_index

```c
int CAPSTONE_API cs_op_index(csh handle, const cs_insn *insn,
                             unsigned int op_type, unsigned int position);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 解码该指令所用的句柄，须保持[指令详情](./options.md#cs-opt-detail)开启。 |
| `insn` | 输入 | 指向尚未释放的[指令记录](./types.md#cs-insn)。要求 ID 非零且 `detail` 有效。 |
| `op_type` | 输入 | 当前架构的操作数类型，例如 `X86_OP_MEM` 或 `ARM_OP_REG`。 |
| `position` | 输入 | 要查找第几个符合 `op_type` 的操作数。第一个传 `1`，第二个传 `2`，依此类推。 |

返回值是完整操作数数组中**从零开始**的下标。以 Intel 语法的 `mov eax, 7` 为例，第一个寄存器的下标是 `0`，第一个立即数的下标是 `1`。这两次查询的 `position` 都传 `1`。

```c
int i = cs_op_index(handle, insn, X86_OP_IMM, 1);
if (i >= 0) {
    int64_t value = insn->detail->x86.operands[i].imm;
    printf("%lld\n", (long long)value);
}
```

`position` 必须为正。有效查询未找到匹配项时，函数返回 `-1`，错误码为 `CS_ERR_OK`。句柄为零、详情不可用或记录为跳过的数据时也会返回 `-1`。请用有符号整数接收返回值，确认非负后再访问数组。

## 查询失败时 {#errors}

名称查询可能返回 `NULL`，例如精简版库可能没有保留名称。使用前先检查返回值。返回的字符串由库管理，请勿修改或释放。

请传入由同一句柄解码且尚未释放的指令。详情不可用时，错误码为 `CS_ERR_DETAIL`。开启详情后，部分查询会把 ID 为零的记录视为跳过的数据，因此查询 EVM 指令 `STOP` 也可能得到 `CS_ERR_SKIPDATA`。

[cs_insn_group](#cs-insn-group)、[cs_reg_read](#cs-reg-read) 和 [cs_reg_write](#cs-reg-write) 返回 `false` 时，[cs_errno](./engine.md#cs-errno) 可能仍保留上次调用的错误码。请先确认记录有效、详情可用，再判断查询结果。
