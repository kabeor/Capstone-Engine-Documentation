# 引擎句柄与错误处理

调用 [cs_open](#cs-open) 打开解码器后，后续调用通过[句柄](./types.md#csh)使用同一套架构、模式和选项。用完后先释放反汇编结果，再用 [cs_close](#cs-close) 关闭句柄。

如果 `cs_open` 失败，直接把返回的错误码传给 [cs_strerror](#cs-strerror) 获取说明。句柄打开后，可以用 [cs_errno](#cs-errno) 查询它保存的错误码。

## cs_open

```c
cs_err CAPSTONE_API cs_open(cs_arch arch, cs_mode mode, csh *handle);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `arch` | 输入 | 选择一种[架构](./types.md#cs-arch)，例如 `CS_ARCH_X86`。`CS_ARCH_ALL` 只用于 [cs_support](#cs-support) 查询。 |
| `mode` | 输入 | 所选架构的[模式掩码](../guide/modes.md)。多个兼容的标志可以按位或组合。 |
| `handle` | 输出 | 指向可写的 `csh` 变量。仅在成功时使用新句柄，失败时变量可能保留原值。 |

成功时返回 `CS_ERR_OK`，新句柄默认关闭指令详情。例如，`cs_open(CS_ARCH_X86, CS_MODE_64, &handle)` 打开 x86-64 句柄。

常见错误有架构不可用（`CS_ERR_ARCH`）、模式不受支持（`CS_ERR_MODE`）、内存分配失败（`CS_ERR_MEM`）和内存回调尚未配置（`CS_ERR_MEMSETUP`）。失败时直接把返回值传给 [cs_strerror](#cs-strerror)。

## cs_close

```c
cs_err CAPSTONE_API cs_close(csh *handle);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入输出 | 传入已打开的句柄变量的地址。成功时 `*handle` 变为零，原句柄的所有副本都随之失效。 |

成功时返回 `CS_ERR_OK`。若 `*handle` 已经是零，返回 `CS_ERR_CSH`。请先用 [cs_free](./disassembly.md#cs-free) 释放结果，再调用 `cs_close(&handle)`。`handle` 本身不能为 `NULL`。

## cs_version

```c
unsigned int CAPSTONE_API cs_version(int *major, int *minor);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `major` | 输出 | 可选，指向接收 API 主版本号的 `int` 变量。只有 `minor` 同时非空时才写入。 |
| `minor` | 输出 | 可选，指向接收 API 次版本号的 `int` 变量。只有 `major` 同时非空时才写入。 |

`cs_version(NULL, NULL)` 直接返回按 `CS_MAKE_VERSION(major, minor)` 编码的 API 版本号。任一指针为空时，两项都不写入。补丁版本号由编译时头文件中的 `CS_VERSION_EXTRA` 单独给出。

## cs_support

```c
bool CAPSTONE_API cs_support(int query);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `query` | 输入 | 每次传入下表中的一个架构 ID 或功能查询常量。 |

已加载的库支持所查询的功能时返回 `true`，不支持或查询项未知时返回 `false`。无需打开句柄。

| 查询项 | 返回 `true` 的条件 |
| --- | --- |
| 具体的 `CS_ARCH_*` 值 | 库包含该架构的后端。 |
| `CS_ARCH_ALL` | 库包含当前 API 版本的全部架构。 |
| `CS_SUPPORT_DIET` | 库以精简模式构建，部分文本和元数据不可用。 |
| `CS_SUPPORT_X86_REDUCE` | 库包含裁剪版 x86 后端。 |

要确认某种模式能否使用，请检查 `cs_open` 的返回值。

## cs_option

```c
<!-- versions: v4 v5 -->
cs_err CAPSTONE_API cs_option(csh handle, cs_opt_type type, size_t value);
<!-- endversions -->
<!-- versions: v6 -->
cs_err CAPSTONE_API cs_option(csh handle, cs_opt_type type, uintptr_t value);
<!-- endversions -->
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 要配置的句柄。设置全局选项 [CS_OPT_MEM](./options.md#cs-opt-mem) 时传 `0`。 |
| `type` | 输入 | 一个 [cs_opt_type](./options.md) 枚举值。每次调用设置一项。 |
<!-- versions: v4 v5 -->
| `value` | 输入 | 根据选项传入常量、模式掩码或转成 `size_t` 的结构体地址。开启开关时用 `CS_OPT_ON`。 |
<!-- endversions -->
<!-- versions: v6 -->
| `value` | 输入 | 根据选项传入常量、模式掩码或转成 `uintptr_t` 的结构体地址。开启开关时用 `CS_OPT_ON`。 |
<!-- endversions -->

例如，`cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON)` 开启指令详情。使用迭代接口时，请在分配指令对象前设置。

请直接检查返回值。成功时返回 `CS_ERR_OK`。除全局选项 `CS_OPT_MEM` 外，句柄为零时返回 `CS_ERR_CSH`。切换模式或语法时，如果后端拒绝该值，可能返回 `CS_ERR_OPTION`。部分后端会忽略未实现的选项。

## cs_errno

```c
cs_err CAPSTONE_API cs_errno(csh handle);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 传入刚才执行操作的句柄。操作结束后立即查询。 |

返回句柄保存的最近一次 `cs_err`。句柄为零时返回 `CS_ERR_CSH`。读取错误码不会清除它，后续调用可能清除错误，也可能保留旧值。

[反汇编](./disassembly.md)遇到无法解码的字节时，可能停止并留下 `CS_ERR_OK`。要判断是否处理了全部输入，还要检查剩余字节数。

## cs_strerror

```c
const char *CAPSTONE_API cs_strerror(cs_err code);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `code` | 输入 | 函数直接返回的 [cs_err](./types.md#cs-err) 或从 [cs_errno](#cs-errno) 取得的错误码。 |

返回库持有的说明字符串。未知值对应 `"Unknown error code"`。请勿修改或释放字符串。程序判断应比较错误码，说明文字可用于诊断。
<!-- versions: v6 -->

## 手动注册架构后端 {#registration}

默认构建会自动注册架构后端。如果构建时设置了 `CAPSTONE_USE_ARCH_REGISTRATION=ON`，请在查询架构支持情况或创建句柄前注册所需的后端。例如，在 `cs_open(CS_ARCH_X86, ...)` 前调用 `cs_arch_register_x86()`。这些函数都不接收参数，也没有返回值。构建时未编入的后端无法通过注册启用。

使用 HPPA 或 Xtensa 时，请保留默认的自动注册方式。这两个后端没有公开的手动注册函数。

```c
void CAPSTONE_API cs_arch_register_arm(void);
void CAPSTONE_API cs_arch_register_aarch64(void);
void CAPSTONE_API cs_arch_register_mips(void);
void CAPSTONE_API cs_arch_register_x86(void);
void CAPSTONE_API cs_arch_register_powerpc(void);
void CAPSTONE_API cs_arch_register_sparc(void);
void CAPSTONE_API cs_arch_register_systemz(void);
void CAPSTONE_API cs_arch_register_xcore(void);
void CAPSTONE_API cs_arch_register_m68k(void);
void CAPSTONE_API cs_arch_register_tms320c64x(void);
void CAPSTONE_API cs_arch_register_m680x(void);
void CAPSTONE_API cs_arch_register_evm(void);
void CAPSTONE_API cs_arch_register_mos65xx(void);
void CAPSTONE_API cs_arch_register_wasm(void);
void CAPSTONE_API cs_arch_register_bpf(void);
void CAPSTONE_API cs_arch_register_riscv(void);
void CAPSTONE_API cs_arch_register_sh(void);
void CAPSTONE_API cs_arch_register_tricore(void);
void CAPSTONE_API cs_arch_register_alpha(void);
void CAPSTONE_API cs_arch_register_loongarch(void);
void CAPSTONE_API cs_arch_register_arc(void);
```
<!-- endversions -->
