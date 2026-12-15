# 数据类型

C API 用[句柄](#csh)保存解码器的设置，用 [cs_insn](#cs-insn) 保存每条指令的解码结果。开启指令详情后，还可以通过 [cs_detail](#cs-detail) 读取寄存器 ID、指令组 ID 和架构专用字段。

类型定义以所链接的库提供的 `<capstone/capstone.h>` 为准。用其他语言声明这些结构体时，尤其要核对字段类型和顺序。

选项结构体的字段说明见 [cs_opt_mnem](./options.md#cs-opt-mnem)、[cs_opt_skipdata](./options.md#skipdata-fields) 和 [cs_opt_mem](./options.md#memory-fields)。

## csh

```c
<!-- versions: v4 v5 -->
typedef size_t csh;
<!-- endversions -->
<!-- versions: v6 -->
typedef uintptr_t csh;
<!-- endversions -->
```

`csh` 是不透明的引擎句柄。[cs_open](./engine.md#cs-open) 和 [cs_close](./engine.md#cs-close) 接收句柄变量的地址，操作已打开的引擎时传入句柄值。复制句柄值后，两个变量仍共用同一份状态。若需要独立设置，请分别打开句柄。

## cs_arch

<!-- versions: v4 v5 -->
指定架构后端。例如，`CS_ARCH_X86` 同时支持 16、32 和 64 位 x86，`CS_ARCH_ARM` 和 `CS_ARCH_ARM64` 则选择两个不同的后端。`CS_ARCH_ALL` 用于[查询库的支持范围](./engine.md#cs-support)。`CS_ARCH_MAX` 表示单个架构 ID 的上界，不包含该值。
<!-- endversions -->
<!-- versions: v6 -->
指定架构后端。例如，`CS_ARCH_X86` 同时支持 16、32 和 64 位 x86，`CS_ARCH_ARM` 和 `CS_ARCH_AARCH64` 则选择两个不同的后端。`CS_ARCH_ALL` 用于[查询库的支持范围](./engine.md#cs-support)。`CS_ARCH_MAX` 表示单个架构 ID 的上界，不包含该值。
<!-- endversions -->

## cs_mode

模式标志的含义取决于 `cs_arch`。兼容的标志可以按位或组合。不同架构可能共用同一数值。`CS_MODE_LITTLE_ENDIAN` 和 `CS_MODE_ARM` 的值均为零，因此将它们与现有掩码按位或，无法清除原有标志。

| 目标 | 架构 | 模式 |
| --- | --- | --- |
| x86-64 | `CS_ARCH_X86` | `CS_MODE_64` |
| 小端 Thumb | `CS_ARCH_ARM` | `CS_MODE_THUMB` |
<!-- versions: v4 v5 -->
| 小端 AArch64 | `CS_ARCH_ARM64` | `CS_MODE_LITTLE_ENDIAN` |
<!-- endversions -->
<!-- versions: v6 -->
| 小端 AArch64 | `CS_ARCH_AARCH64` | `CS_MODE_LITTLE_ENDIAN` |
<!-- endversions -->
| 大端 MIPS32 | `CS_ARCH_MIPS` | `CS_MODE_MIPS32` 与 `CS_MODE_BIG_ENDIAN` 按位或 |
<!-- versions: v5 -->
| 支持压缩指令的 RV64 | `CS_ARCH_RISCV` | `CS_MODE_RISCV64` 与 `CS_MODE_RISCVC` 按位或 |
<!-- endversions -->
<!-- versions: v6 -->
| 支持压缩指令的 RV64 | `CS_ARCH_RISCV` | `CS_MODE_RISCV64` 与 `CS_MODE_RISCV_C` 按位或 |
<!-- endversions -->

## cs_insn

[批量和迭代反汇编](./disassembly.md)都使用这一结构体保存单条记录。定长数组属于记录本身。

| 字段 | 类型 | 含义与使用条件 |
| --- | --- | --- |
| `id` | `unsigned int` | 当前架构的指令 ID。[数据记录](../guide/skipdata.md#behavior)和 EVM 指令 `STOP` 的 ID 都是零。 |
<!-- versions: v6 -->
| `alias_id` | `uint64_t` | 架构定义的别名 ID。仅在 `is_alias` 为真时读取。 |
<!-- endversions -->
| `address` | `uint64_t` | 指令首字节的地址，按调用方指定的起始地址和已消耗的字节数计算。 |
| `size` | `uint16_t` | `bytes` 中的有效字节数。对普通指令而言，这就是指令编码长度，与操作数宽度无关。 |
<!-- versions: v5 v6 -->
| `bytes` | `uint8_t[24]` | 按输入顺序保存的原始字节。只读下标 `0` 到 `size - 1`，中间可能包含零字节。 |
<!-- endversions -->
<!-- versions: v4 -->
| `bytes` | `uint8_t[16]` | 按输入顺序保存的原始字节。只读下标 `0` 到 `size - 1`，中间可能包含零字节。 |
<!-- endversions -->
| `mnemonic` | `char[CS_MNEMONIC_SIZE]` | 显示的助记符，受[自定义助记符](./options.md#cs-opt-mnemonic)影响。32 字节的容量包含字符串结束符。 |
| `op_str` | `char[160]` | 按所选语法格式化的操作数文本。没有要显示的操作数时为空字符串。需要带类型的值时应读 `detail`。 |
<!-- versions: v6 -->
| `is_alias` | `bool` | 解码器识别出了指令别名。 |
| `usesAliasDetails` | `bool` | 开启详情后，该值为真表示操作数对应别名，为假表示对应原始指令。 |
| `illegal` | `bool` | 解码器识别了编码，但后端判定该编码违反指令集规范。 |
<!-- endversions -->
| `detail` | `cs_detail *` | 可选的[指令详情](#cs-detail)。仅在开启详情并成功解码出普通指令后读取。复用指令对象或释放结果后，原内容不再有效。 |

<!-- versions: v5 v6 -->
精简版库的两个文本字段都为空。[跳过数据](./options.md#cs-opt-skipdata-setup)时，实际消耗的字节数可能超过 24。这种情况下可通过迭代接口的输入指针计算实际前进的距离。
<!-- endversions -->
<!-- versions: v4 -->
精简版库的两个文本字段都为空。[跳过数据的回调](./options.md#cs-opt-skipdata-setup)每次最多应跳过 16 字节。
<!-- endversions -->

`CS_INSN_OFFSET(items, position)` 返回指定记录与第一条记录的地址差。位置从 1 开始，所以 `CS_INSN_OFFSET(items, 2)` 对应 `items[1]`。使用前请检查数组长度。

## cs_detail

解码前先开启指令详情。只有确认记录是已解码的指令，且 `insn->detail` 非空时，才能读取详情。迭代接口[跳过数据](../guide/skipdata.md#behavior)后仍可能保留这个指针。

| 字段 | 类型 | 含义与使用条件 |
| --- | --- | --- |
<!-- versions: v5 -->
| `regs_read` | `uint16_t[MAX_IMPL_R_REGS]` | 隐式读取的寄存器 ID。要包含显式读取，请用 [cs_regs_access](./details.md#cs-regs-access)。 |
| `regs_read_count` | `uint8_t` | `regs_read` 的有效元素数，最多 20 个。为零时不读取该数组。 |
| `regs_write` | `uint16_t[MAX_IMPL_W_REGS]` | 隐式写入的寄存器 ID。例如，x86 的 `add` 会更新标志寄存器。 |
| `regs_write_count` | `uint8_t` | `regs_write` 的有效元素数，最多 20 个。读写列表分别计数。 |
| `groups` | `uint8_t[MAX_NUM_GROUPS]` | 指令组 ID。可逐个传给 [cs_group_name](./details.md#cs-group-name)。一条指令可以属于多个组。 |
| `groups_count` | `uint8_t` | `groups` 的有效元素数，最多 8 个。为零表示后端没有报告所属指令组。 |
| `writeback` | `bool` | 后端报告操作数写回时为真，例如访存后更新基址寄存器。该标志只描述写回，无法涵盖所有寄存器写入。 |
<!-- endversions -->
<!-- versions: v4 -->
| `regs_read` | `uint16_t[12]` | 隐式读取的寄存器 ID。要包含显式读取，请用 [cs_regs_access](./details.md#cs-regs-access)。 |
| `regs_read_count` | `uint8_t` | `regs_read` 的有效元素数，最多 12 个。为零时不读取该数组。 |
| `regs_write` | `uint16_t[20]` | 隐式写入的寄存器 ID。例如，x86 的 `add` 会更新标志寄存器。 |
| `regs_write_count` | `uint8_t` | `regs_write` 的有效元素数，最多 20 个。读写列表分别计数。 |
| `groups` | `uint8_t[8]` | 指令组 ID。可逐个传给 [cs_group_name](./details.md#cs-group-name)。一条指令可以属于多个组。 |
| `groups_count` | `uint8_t` | `groups` 的有效元素数，最多 8 个。为零表示后端没有报告所属指令组。 |
<!-- endversions -->
<!-- versions: v6 -->
| `regs_read` | `uint16_t[MAX_IMPL_R_REGS]` | 隐式读取的寄存器 ID。要包含显式读取，请用 [cs_regs_access](./details.md#cs-regs-access)。 |
| `regs_read_count` | `uint8_t` | `regs_read` 的有效元素数，最多 20 个。为零时不读取该数组。 |
| `regs_write` | `uint16_t[MAX_IMPL_W_REGS]` | 隐式写入的寄存器 ID。例如，x86 的 `add` 会更新标志寄存器。 |
| `regs_write_count` | `uint8_t` | `regs_write` 的有效元素数，最多 47 个。读写列表分别计数。 |
| `groups` | `uint8_t[MAX_NUM_GROUPS]` | 指令组 ID。可逐个传给 [cs_group_name](./details.md#cs-group-name)。一条指令可以属于多个组。 |
| `groups_count` | `uint8_t` | `groups` 的有效元素数，最多 16 个。为零表示后端没有报告所属指令组。 |
| `writeback` | `bool` | 后端报告操作数写回时为真，例如访存后更新基址寄存器。该标志只描述写回，无法涵盖所有寄存器写入。 |
<!-- endversions -->

### 各架构对应的联合体成员 {#architecture-members}

其余字段组成一个匿名联合体，共用一块存储空间。请根据 [cs_open](./engine.md#cs-open) 的架构参数选择成员。例如，ARM 和 Thumb 都读 `detail->arm`。仅凭模式无法确定应读取哪个成员。

| 架构 | 成员 | 类型与定义 |
| --- | --- | --- |
| `CS_ARCH_ARM` | `arm` | [`cs_arm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/arm.h) |
<!-- versions: v4 v5 -->
| `CS_ARCH_ARM64` | `arm64` | [`cs_arm64`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/arm64.h) |
<!-- endversions -->
<!-- versions: v6 -->
| `CS_ARCH_AARCH64` | `aarch64` | [`cs_aarch64`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/aarch64.h) |
<!-- endversions -->
| `CS_ARCH_MIPS` | `mips` | [`cs_mips`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/mips.h) |
| `CS_ARCH_X86` | `x86` | [`cs_x86`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/x86.h) |
| `CS_ARCH_PPC` | `ppc` | [`cs_ppc`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/ppc.h) |
| `CS_ARCH_SPARC` | `sparc` | [`cs_sparc`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/sparc.h) |
<!-- versions: v4 v5 -->
| `CS_ARCH_SYSZ` | `sysz` | [`cs_sysz`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/systemz.h) |
<!-- endversions -->
<!-- versions: v6 -->
| `CS_ARCH_SYSTEMZ` | `systemz` | [`cs_systemz`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/systemz.h) |
<!-- endversions -->
| `CS_ARCH_XCORE` | `xcore` | [`cs_xcore`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/xcore.h) |
| `CS_ARCH_M68K` | `m68k` | [`cs_m68k`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/m68k.h) |
| `CS_ARCH_TMS320C64X` | `tms320c64x` | [`cs_tms320c64x`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/tms320c64x.h) |
| `CS_ARCH_M680X` | `m680x` | [`cs_m680x`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/m680x.h) |
| `CS_ARCH_EVM` | `evm` | [`cs_evm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/evm.h) |
<!-- versions: v5 -->
| `CS_ARCH_MOS65XX` | `mos65xx` | [`cs_mos65xx`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/mos65xx.h) |
| `CS_ARCH_WASM` | `wasm` | [`cs_wasm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/wasm.h) |
| `CS_ARCH_BPF` | `bpf` | [`cs_bpf`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/bpf.h) |
| `CS_ARCH_RISCV` | `riscv` | [`cs_riscv`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/riscv.h) |
| `CS_ARCH_SH` | `sh` | [`cs_sh`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/sh.h) |
| `CS_ARCH_TRICORE` | `tricore` | [`cs_tricore`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/tricore.h) |
<!-- endversions -->
<!-- versions: v6 -->
| `CS_ARCH_MOS65XX` | `mos65xx` | [`cs_mos65xx`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/mos65xx.h) |
| `CS_ARCH_WASM` | `wasm` | [`cs_wasm`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/wasm.h) |
| `CS_ARCH_BPF` | `bpf` | [`cs_bpf`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/bpf.h) |
| `CS_ARCH_RISCV` | `riscv` | [`cs_riscv`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/riscv.h) |
| `CS_ARCH_SH` | `sh` | [`cs_sh`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/sh.h) |
| `CS_ARCH_TRICORE` | `tricore` | [`cs_tricore`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/tricore.h) |
| `CS_ARCH_ALPHA` | `alpha` | [`cs_alpha`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/alpha.h) |
| `CS_ARCH_HPPA` | `hppa` | [`cs_hppa`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/hppa.h) |
| `CS_ARCH_LOONGARCH` | `loongarch` | [`cs_loongarch`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/loongarch.h) |
| `CS_ARCH_XTENSA` | `xtensa` | [`cs_xtensa`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/xtensa.h) |
| `CS_ARCH_ARC` | `arc` | [`cs_arc`](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/arc.h) |
<!-- endversions -->

以 [x86 操作数](./x86.md)为例，`detail->x86.op_count` 给出 `detail->x86.operands` 的有效元素数。

## cs_op_type

先检查操作数类型，再读取联合体。调用架构相关的查询接口时，使用对应[架构头文件](#architecture-members)中的枚举值。

| 枚举值 | 含义 |
| --- | --- |
| `CS_OP_INVALID` | 操作数无效，不能读取联合体。 |
| `CS_OP_REG` | 寄存器 ID，可用 [cs_reg_name](./details.md#cs-reg-name) 查询名称。 |
| `CS_OP_IMM` | 指令中的立即数。 |
| `CS_OP_MEM` | 内存操作数，寻址字段由架构决定。 |
| `CS_OP_FP` | 浮点数，仅部分架构提供此类型。 |
<!-- versions: v6 -->
| `CS_OP_PRED` | 谓词操作数。 |
| `CS_OP_SPECIAL` | 架构专用操作数类型的起始值。 |
| `CS_OP_BOUND` | 该操作数与前一个操作数相关联，例如 AArch64 的 SME 操作数。 |
| `CS_OP_MEM_REG`、`CS_OP_MEM_IMM` | 通过寄存器或立即数引用内存。 |
<!-- endversions -->

例如，`cs_x86_op` 的类型为 `X86_OP_MEM` 时，可读取 `mem.segment`、`mem.base`、`mem.index`、`mem.scale` 和 `mem.disp`。缺少基址或变址寄存器时，相应字段为 `X86_REG_INVALID`。操作数的 `size` 表示以字节为单位的操作数宽度。

## cs_ac_type

操作数的访问方式用位掩码表示。一个操作数可能既读又写，应分别检查 `access & CS_AC_READ` 和 `access & CS_AC_WRITE`。`CS_AC_INVALID` 的值为零。缺少访问标志时，无法据此判断指令是否使用了该操作数。
<!-- versions: v6 -->

`CS_AC_READ_WRITE` 等于 `CS_AC_READ | CS_AC_WRITE`，表示同一个操作数既被读取又被写入。
<!-- endversions -->

## cs_group_type

用 [cs_insn_group](./details.md#cs-insn-group) 判断指令是否属于某个组。各后端还可在架构头文件中定义专用指令组。

| 枚举值 | 含义 |
| --- | --- |
| `CS_GRP_INVALID` | 无效指令组。 |
| `CS_GRP_JUMP` | 跳转，包括条件跳转和间接跳转。 |
| `CS_GRP_CALL` | 调用子程序。 |
| `CS_GRP_RET` | 从子程序返回。 |
| `CS_GRP_INT` | 中断或系统调用。 |
| `CS_GRP_IRET` | 从中断返回。 |
| `CS_GRP_PRIVILEGE` | 后端标记的特权指令。 |
| `CS_GRP_BRANCH_RELATIVE` | 相对寻址的分支指令，也可以同时属于其他分支组。 |

## cs_regs

```c
typedef uint16_t cs_regs[64];
```

调用方为 [cs_regs_access](./details.md#cs-regs-access) 提供的输出数组。读取和写入各用一个数组，函数分别通过两个 `uint8_t` 变量返回实际数量。

## cs_err

`CS_ERR_OK` 的值为零。可用 [cs_strerror](./engine.md#cs-strerror) 获取诊断信息。

| 错误码 | 含义 |
| --- | --- |
| `CS_ERR_MEM`、`CS_ERR_MEMSETUP` | 内存分配失败或缺少内存回调。 |
| `CS_ERR_ARCH`、`CS_ERR_MODE`、`CS_ERR_OPTION` | 不支持指定的架构、模式或操作。 |
| `CS_ERR_CSH`、`CS_ERR_HANDLE` | 句柄值无效，或查询函数不支持该句柄。 |
| `CS_ERR_DETAIL`、`CS_ERR_SKIPDATA`、`CS_ERR_DIET` | 当前设置、数据记录或构建方式无法提供所需信息。 |
| `CS_ERR_VERSION` | 语言绑定与库的 API 版本不兼容。 |
| `CS_ERR_X86_ATT`、`CS_ERR_X86_INTEL`、`CS_ERR_X86_MASM` | 所选的 x86 语法不可用。 |

`cs_opt_type`、`cs_opt_value` 和选项结构体见[选项与回调](./options.md)。
