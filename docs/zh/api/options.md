# 选项与回调

用 [cs_option](./engine.md#cs-option) 可以调整解码结果的内容和显示方式。例如，需要查询操作数和寄存器时开启 `CS_OPT_DETAIL`，需要切换汇编语法时设置 `CS_OPT_SYNTAX`。

每次调用设置一个选项。除了作用于整个库的 [CS_OPT_MEM](#cs-opt-mem)，其余选项只影响当前句柄。设置后请检查返回值。

## CS_OPT_DETAIL

开启[结构化指令详情](./types.md#cs-detail)，默认值为 `CS_OPT_OFF`。请在调用 `cs_disasm` 或用 `cs_malloc` 分配指令对象之前开启。更改选项不会为已有记录补充详情。

```c
cs_err err = cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON);
```

<!-- versions: v4 v5 -->
设置开关请用 `CS_OPT_ON` 和 `CS_OPT_OFF`。C 中的 `true` 转换为整数后是 `1`，而 `CS_OPT_ON` 是 `3`。例如，[CS_OPT_SKIPDATA](#cs-opt-skipdata) 会检查传入的值是否等于 `CS_OPT_ON`，传 `true` 无法开启。
<!-- endversions -->
<!-- versions: v6 -->
要读取别名对应的原始操作数，传入 `CS_OPT_ON | CS_OPT_DETAIL_REAL`。RISC-V 还支持 `CS_OPT_DETAIL_ALIAS`（别名的操作数）和 `CS_OPT_DETAIL_UNCOMPRESSED_REAL`（可展开时使用展开后的操作数）。引擎会累积多次设置的详情标志。要清空这些标志，请新建句柄。
<!-- endversions -->

## CS_OPT_MODE

<!-- versions: v4 v5 -->
传入当前架构的完整[模式掩码](./types.md#cs-mode)。例如，可在小端 ARM 句柄上传入 `CS_MODE_THUMB`，切换到 Thumb 指令解码。句柄对应的架构保持不变。若掩码包含不允许的模式位，核心库会返回 `CS_ERR_OPTION`。能否在运行时切换模式取决于后端。
<!-- endversions -->
<!-- versions: v6 -->
模式标志只适用于当前架构。若掩码包含不支持的位，核心库会返回 `CS_ERR_OPTION`。ARM、AArch64、SPARC、SystemZ、TMS320C64x 和 Xtensa 会将新标志与原掩码按位或。PowerPC 也会累加模式位，但单独传入 `CS_MODE_LITTLE_ENDIAN` 可以清除大端标志。

从 Thumb 切回 ARM 时，请用 `CS_MODE_ARM` 另开一个句柄。向 `cs_option` 传入零无法清除 Thumb 标志。示例见 [ARM 模式](../guide/modes.md#arm)。
<!-- endversions -->

## CS_OPT_SYNTAX

<!-- versions: v4 v5 -->
选择一种输出语法。支持恢复默认语法的后端可使用 `CS_OPT_SYNTAX_DEFAULT`。
<!-- endversions -->
<!-- versions: v6 -->
ARM、AArch64、ARC、LoongArch、MIPS、RISC-V、TMS320C64x 和 Xtensa 会保留历次调用设置的语法标志。在这些后端上，传入 `CS_OPT_SYNTAX_DEFAULT` 无法清除已有标志。要恢复默认语法，请新建句柄。
<!-- endversions -->

| 后端 | 可选值 |
| --- | --- |
| x86 | `CS_OPT_SYNTAX_INTEL`（默认）、`CS_OPT_SYNTAX_ATT`、`CS_OPT_SYNTAX_MASM` |
<!-- versions: v4 v5 -->
| ARM 和 PowerPC | `CS_OPT_SYNTAX_NOREGNAME` 用数字表示寄存器 |
<!-- endversions -->
<!-- versions: v6 -->
| ARM、AArch64、PowerPC、MIPS、LoongArch、RISC-V、SPARC | `CS_OPT_SYNTAX_NOREGNAME` 用数字表示寄存器 |
<!-- endversions -->
<!-- versions: v5 -->
| MOS65XX | `CS_OPT_SYNTAX_MOTOROLA` 用 `$` 作为十六进制数的前缀 |
<!-- endversions -->
<!-- versions: v6 -->
| MOS65XX | `CS_OPT_SYNTAX_MOTOROLA` 用 `$` 作为十六进制数的前缀 |
| ARM 和 AArch64 | `CS_OPT_SYNTAX_CS_REG_ALIAS` 使用寄存器别名 |
| AArch64 | `CS_OPT_SYNTAX_AARCH64_EXPLICIT_WIDE_IMM` 显示带移位的 `movn` 或 `movz` |
| PowerPC | `CS_OPT_SYNTAX_PERCENT` 在寄存器名前加 `%` |
| MIPS 和 LoongArch | `CS_OPT_SYNTAX_NO_DOLLAR` 省略 `$` 前缀 |
| RISC-V | `CS_OPT_SYNTAX_ALIAS`（默认）、`CS_OPT_SYNTAX_REAL` 或 `CS_OPT_SYNTAX_UNCOMPRESSED_REAL` |
<!-- endversions -->

如果构建 x86 后端时排除了 AT&T 语法支持，选择该语法会返回 `CS_ERR_X86_ATT`。精简版库会返回 `CS_ERR_DIET`。输出语法可能影响操作数顺序，使用操作数下标时要考虑当前语法。

## CS_OPT_UNSIGNED

请求后端以无符号形式显示立即数，默认值为 `CS_OPT_OFF`。具体支持情况取决于后端。需要计算时，请按操作数字段声明的类型直接读取数值，避免解析输出文本。
<!-- versions: v5 -->

## CS_OPT_NO_BRANCH_OFFSET

头文件为 ARM 分支立即数声明了这一选项。该版本的 ARM 后端会忽略它，仍可能返回 `CS_ERR_OK`。请勿依赖此选项改变分支指令的输出。
<!-- endversions -->
<!-- versions: v6 -->

## CS_OPT_ONLY_OFFSET_BRANCH

在 ARM、AArch64、PowerPC 和 RISC-V 上，传入 `CS_OPT_ON` 可直接显示分支位移，不加程序计数器的值。

## CS_OPT_LITBASE

解码 Xtensa 指令时，传入 LITBASE 寄存器的 32 位值。默认值为零。
<!-- endversions -->

## CS_OPT_MNEMONIC

<!-- versions: v4 v5 -->
将 `cs_opt_mnem` 的地址转成 `size_t` 传入。即使要恢复默认助记符，也要传入有效的结构体地址。
<!-- endversions -->
<!-- versions: v6 -->
将 `cs_opt_mnem` 的地址转成 `uintptr_t` 传入。即使要恢复默认助记符，也要传入有效的结构体地址。
<!-- endversions -->

### cs_opt_mnem

| 字段 | 类型 | 含义与使用条件 |
| --- | --- | --- |
| `id` | `unsigned int` | 要改名的指令 ID，例如 `X86_INS_JE`。使用当前架构的枚举值。引擎会忽略 ID 零。 |
| `mnemonic` | `const char *` | 可选，指向以零结尾的字符串。Capstone 会复制文本。保留原 ID 并将此字段设为 `NULL` 即可恢复原助记符。 |

自定义助记符只影响显示，指令 ID 和 [cs_insn_name](./details.md#cs-insn-name) 的结果不变。

```c
cs_opt_mnem spelling = { X86_INS_JE, "jz" };
<!-- versions: v4 v5 -->
cs_err err = cs_option(handle, CS_OPT_MNEMONIC, (size_t)&spelling);
<!-- endversions -->
<!-- versions: v6 -->
cs_err err = cs_option(handle, CS_OPT_MNEMONIC, (uintptr_t)&spelling);
<!-- endversions -->
```

恢复默认助记符时，设置 `spelling.mnemonic = NULL`，再传入同一个结构体。

## CS_OPT_SKIPDATA

默认值为 `CS_OPT_OFF`。开启后，遇到无法解码的字节时，Capstone 可以生成 `id == 0` 的数据记录，默认助记符为 `.byte`。不要读取这类记录的 `detail`。成功解码的指令仍按正常方式返回。如果数据恰好能解码成有效指令，此选项无法识别它。用 ID 判断数据记录时，请留意 [EVM 的例外情况](../guide/skipdata.md#behavior)。

首次在句柄上开启此选项时，引擎会确定默认步长。如果剩余字节数小于该步长，解码会在调用自定义回调**之前**停止。如果要切换到默认步长不同的模式，请新建句柄。

| 字节数 | 架构或模式 |
| --- | --- |
<!-- versions: v5 -->
| 1 | x86、M680X、EVM、WASM、MOS65XX |
| 2 | Thumb、SystemZ、XCore、M68K、开启 `CS_MODE_RISCVC` 的 RISC-V、SH、TriCore |
| 4 | ARM 状态、ARM64、MIPS、PowerPC、SPARC、TMS320C64x、未开启 `CS_MODE_RISCVC` 的 RISC-V |
| 8 | BPF |
<!-- endversions -->
<!-- versions: v4 -->
| 1 | x86、M680X、EVM |
| 2 | Thumb、SystemZ、XCore、M68K |
| 4 | ARM 状态、ARM64、MIPS、PowerPC、SPARC、TMS320C64x |
<!-- endversions -->
<!-- versions: v6 -->
| 1 | x86、M680X、EVM、WASM、MOS65XX |
| 2 | Thumb、SystemZ、XCore、M68K、开启 `CS_MODE_RISCV_C` 的 RISC-V、SH、TriCore、ARC |
| 4 | ARM 状态、AArch64、MIPS、PowerPC、SPARC、TMS320C64x、Alpha、HPPA、LoongArch、未开启 `CS_MODE_RISCV_C` 的 RISC-V |
| 8 | BPF |
<!-- endversions -->

<!-- versions: v6 -->
引擎没有为 Xtensa 指定默认步长，会使用回退值 255 字节。剩余输入不足 255 字节时，解码会直接停止，回调也不会执行。如果已知数据区的位置，请分段解码两侧的指令。
<!-- endversions -->

## CS_OPT_SKIPDATA_SETUP

配置跳过数据的方式。还需单独开启 `CS_OPT_SKIPDATA`。配置结构体和回调的声明如下。

```c
typedef size_t (CAPSTONE_API *cs_skipdata_cb_t)(
    const uint8_t *code, size_t code_size, size_t offset, void *user_data);

typedef struct cs_opt_skipdata {
    const char *mnemonic;
    cs_skipdata_cb_t callback;
    void *user_data;
} cs_opt_skipdata;
```

### cs_opt_skipdata {#skipdata-fields}

| 字段 | 类型 | 含义与使用条件 |
| --- | --- | --- |
<!-- versions: v5 v6 -->
| `mnemonic` | `const char *` | 可选，数据记录使用的助记符。`NULL` 表示使用 `.byte`。句柄会保留该字符串指针。 |
<!-- endversions -->
<!-- versions: v4 -->
| `mnemonic` | `const char *` | 配置跳过规则时必须提供以零结尾的字符串。要沿用默认助记符，请传入 `".byte"`。句柄会保留该指针。 |
<!-- endversions -->
| `callback` | `cs_skipdata_cb_t` | 可选，解码失败时调用的[回调函数](#cs-skipdata-cb-t)。传 `NULL` 时按架构的默认步长跳过。 |
| `user_data` | `void *` | 可选，由调用方管理的上下文，原样传给 `callback`。不用时传 `NULL`。Capstone 不会释放它。 |

Capstone 复制结构体，保留其中的指针。更换配置或关闭句柄前，请确保这些指针所指的内容一直有效。

```c
cs_opt_skipdata setup = { ".data", NULL, NULL };
<!-- versions: v4 v5 -->
cs_err err = cs_option(handle, CS_OPT_SKIPDATA_SETUP, (size_t)&setup);
<!-- endversions -->
<!-- versions: v6 -->
cs_err err = cs_option(handle, CS_OPT_SKIPDATA_SETUP, (uintptr_t)&setup);
<!-- endversions -->
if (err == CS_ERR_OK)
    err = cs_option(handle, CS_OPT_SKIPDATA, CS_OPT_ON);
```

### cs_skipdata_cb_t

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `code` | 输入 | 本次回调收到的只读缓冲区首地址。无法解码的字节位于 `code[offset]`。 |
| `code_size` | 输入 | 本次缓冲区的字节数。最多可跳过 `code_size - offset` 个字节。 |
| `offset` | 输入 | 相对 `code` 的字节偏移，从零开始。迭代接口始终传零。 |
| `user_data` | 输入 | 来自 `cs_opt_skipdata.user_data` 的指针。解引用前先判断是否为 `NULL`。 |

返回要跳过的字节数。返回零或超过剩余长度时停止解码。完整示例见[跳过数据](../guide/skipdata.md)。

| 调用接口 | `code` 和 `code_size` | `offset` |
| --- | --- | --- |
| [cs_disasm](./disassembly.md#cs-disasm) | 原始缓冲区及其总长度 | 相对于缓冲区起点的字节偏移量 |
| [cs_disasm_iter](./disassembly.md#cs-disasm-iter) | 当前读取位置及剩余长度 | 始终为零 |

<!-- versions: v5 v6 -->
一条记录最多保存 24 个字节。回调请求跳过更多字节时，实际读取位置仍按请求长度前移。
<!-- endversions -->
<!-- versions: v4 -->
回调返回的跳过长度不能超过 `cs_insn.bytes` 的 16 字节容量，也不能超过剩余输入长度。
<!-- endversions -->

## CS_OPT_MEM

<!-- versions: v4 v5 -->
为整个库设置内存管理和格式化回调。请在调用任何其他 Capstone 接口之前一次性配置全部五个回调。准备好 `cs_opt_mem mem` 后，句柄传零，选项值传 `(size_t)&mem`。库会复制这些函数指针。
<!-- endversions -->
<!-- versions: v6 -->
为整个库设置内存管理和格式化回调。请在调用任何其他 Capstone 接口之前一次性配置全部五个回调。准备好 `cs_opt_mem mem` 后，句柄传零，选项值传 `(uintptr_t)&mem`。库会复制这些函数指针。
<!-- endversions -->

```c
typedef void *(CAPSTONE_API *cs_malloc_t)(size_t size);
typedef void *(CAPSTONE_API *cs_calloc_t)(size_t nmemb, size_t size);
typedef void *(CAPSTONE_API *cs_realloc_t)(void *ptr, size_t size);
typedef void (CAPSTONE_API *cs_free_t)(void *ptr);
typedef int (CAPSTONE_API *cs_vsnprintf_t)(char *str, size_t size,
                                           const char *format, va_list ap);

typedef struct cs_opt_mem {
    cs_malloc_t malloc;
    cs_calloc_t calloc;
    cs_realloc_t realloc;
    cs_free_t free;
    cs_vsnprintf_t vsnprintf;
} cs_opt_mem;
```

回调应遵循对应的 C 标准库函数语义，例如 `calloc` 返回清零后的内存，`free` 接受 `NULL`。在所有句柄和结果释放前，请保持这些回调可用。中途替换回调可能让不同的分配器和释放函数处理同一块内存。若库未内置默认内存函数，必须先完成此配置，否则 [cs_open](./engine.md#cs-open) 会返回 `CS_ERR_MEMSETUP`。

### cs_opt_mem {#memory-fields}

这五个函数指针均须提供。标准构建默认使用系统提供的函数。

| 字段 | 类型 | 含义与使用条件 |
| --- | --- | --- |
| `malloc` | `cs_malloc_t` | 分配一块未初始化的内存。 |
| `calloc` | `cs_calloc_t` | 为数组分配内存并清零。解码器依赖这一步初始化。 |
| `realloc` | `cs_realloc_t` | 调整同一套分配器分配的内存块大小。 |
| `free` | `cs_free_t` | 释放内存块。收到 `NULL` 时直接返回。 |
| `vsnprintf` | `cs_vsnprintf_t` | 按指定的缓冲区容量格式化文本。 |

### cs_malloc_t

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `size` | 输入 | 要分配的字节数。 |

成功时返回满足对齐要求的内存块，失败时返回 `NULL`。无需初始化内存内容。

### cs_calloc_t

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `nmemb` | 输入 | 要分配的元素个数。 |
| `size` | 输入 | 每个元素的字节数。 |

成功时返回可容纳 `nmemb` 个元素的内存块，所有字节清零。分配失败或总大小超出可表示范围时返回 `NULL`。

### cs_realloc_t

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `ptr` | 输入输出 | 要调整大小的内存块。传 `NULL` 时分配新内存。 |
| `size` | 输入 | 调整后的总字节数。 |

成功时返回新指针，保留新旧长度范围内共有的内容。内存块可能移动。请求大小非零且分配失败时，返回 `NULL` 并保留原内存块。

### cs_free_t

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `ptr` | 输入 | 由这组回调分配的内存块，也可以是 `NULL`。 |

释放该内存块一次，无返回值。

### cs_vsnprintf_t

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `str` | 输出 | 输出缓冲区。只有 `size` 为零时才可传 `NULL`。 |
| `size` | 输入 | 容量以字节为单位，包含字符串结束符。传零时只计算所需长度。 |
| `format` | 输入 | 以零结尾的 `printf` 格式字符串。 |
| `ap` | 输入 | 与 `format` 匹配的参数列表。需要多次遍历时，用 `va_copy` 创建副本。 |

返回完整输出所需的字节数，不含结束符。非负返回值大于或等于 `size` 时，缓冲区不足以容纳完整字符串。发生编码错误时返回负值。
