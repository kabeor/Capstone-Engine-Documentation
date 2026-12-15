# C API 参考

用 C API 可以配置解码器、反汇编字节缓冲区，并查询指令信息。下表按用途列出函数。第一次使用时，可以先看[完整的 C 示例](../guide/c.md)。

在程序中包含 `<capstone/capstone.h>`。下文的函数声明以[公开头文件](https://github.com/capstone-engine/capstone/blob/@capstone-tag@/include/capstone/capstone.h)为准，省略了控制符号可见性的 `CAPSTONE_EXPORT` 宏。

## 引擎 {#engine}

| 用途 | 函数 |
| --- | --- |
| 查询 API 版本和可用后端 | [cs_version](./engine.md#cs-version)、[cs_support](./engine.md#cs-support) |
| 打开和关闭句柄 | [cs_open](./engine.md#cs-open)、[cs_close](./engine.md#cs-close) |
<!-- versions: v6 -->
| 在需要手动注册的构建中启用架构后端 | [cs_arch_register_*](./engine.md#registration) |
<!-- endversions -->
| 设置[选项](./options.md) | [cs_option](./engine.md#cs-option) |
| 读取最近一次错误并获取说明 | [cs_errno](./engine.md#cs-errno)、[cs_strerror](./engine.md#cs-strerror) |

## 解码指令 {#decode}

| 用途 | 函数 |
| --- | --- |
| 批量解码，得到 [cs_insn](./types.md#cs-insn) 数组 | [cs_disasm](./disassembly.md#cs-disasm) |
<!-- versions: v4 -->
| 查阅旧代码中的批量反汇编接口 | [cs_disasm_ex](./disassembly.md#cs-disasm-ex) |
<!-- endversions -->
| 分配一条记录并逐条解码 | [cs_malloc](./disassembly.md#cs-malloc)、[cs_disasm_iter](./disassembly.md#cs-disasm-iter) |
| 释放上述任一种结果 | [cs_free](./disassembly.md#cs-free) |

## 查询指令信息 {#inspect}

按 ID 查询名称时无需开启指令详情。下表中的其他查询都需要在反汇编前启用 [CS_OPT_DETAIL](./options.md#cs-opt-detail)。

| 用途 | 函数 |
| --- | --- |
| 查询寄存器、指令或指令组的名称 | [cs_reg_name](./details.md#cs-reg-name)、[cs_insn_name](./details.md#cs-insn-name)、[cs_group_name](./details.md#cs-group-name) |
| 判断指令是否属于某个组 | [cs_insn_group](./details.md#cs-insn-group) |
| 判断指令是否隐式读取或写入指定寄存器 | [cs_reg_read](./details.md#cs-reg-read)、[cs_reg_write](./details.md#cs-reg-write) |
| 列出显式和隐式读写的寄存器 | [cs_regs_access](./details.md#cs-regs-access) |
| 统计或定位指定类型的操作数 | [cs_op_count](./details.md#cs-op-count)、[cs_op_index](./details.md#cs-op-index) |

## 结构体与回调 {#structures}

从[指令记录](./types.md#cs-insn)读取原始字节和汇编文本，从[指令详情](./types.md#cs-detail)查询隐式寄存器、指令组和[各架构对应的联合体成员](./types.md#architecture-members)。[x86 指令详情](./x86.md)逐项说明操作数和编码字段。

配置结构体的字段、回调参数和生命周期见[自定义助记符](./options.md#cs-opt-mnem)、[跳过数据的配置](./options.md#skipdata-fields)与[回调](./options.md#cs-skipdata-cb-t)，以及[内存管理回调](./options.md#memory-fields)。
