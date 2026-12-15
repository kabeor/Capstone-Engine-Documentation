# 内存操作数

指令访问内存时，内存操作数描述了地址的计算方式。以 x86 为例，Capstone 会分别给出基址寄存器、变址寄存器、比例因子和位移量。程序可以直接读取这些字段，无需解析 `op_str` 中的汇编文本。

## 读取位移量 {#displacement}

下面用 x86-64 的 RIP 相对寻址演示如何计算一条 `mov` 指令读取数据的起始地址。安装 [Python 绑定](./python.md)后，把代码保存为 `operands.py`，运行 `python operands.py`。

<<< @/../examples/operands.py

<<< @/../examples/operands.txt

示例中的 `mov rax, qword ptr [rip + 0x10]` 使用 RIP 相对寻址，基址是下一条指令的地址。当前指令从 `0x1000` 开始，占 7 个字节。下一条指令的地址是 `0x1007`，加上位移量 `0x10`，得到 `0x1017`。位移量可以是负数，取模后结果始终在 64 位无符号整数的范围内。这里假定程序使用平坦地址空间。

示例中有两个容易混淆的长度。`insn.size` 是指令编码的长度，`op.size` 是这次内存访问的宽度。仅靠反汇编无法知道该地址存放的内容，也就无法得知 `rax` 最终会读到什么值。

## 检查操作数类型 {#type}

先判断 `op.type`，确认是内存操作数后再读取 `op.mem`。遇到 `[rbx + rcx*4]` 这样的寻址方式时，字段中记录的是寄存器编号和比例因子。要算出地址，还得知道程序运行时 `rbx` 和 `rcx` 的值。

使用 C API 时，先启用 [CS_OPT_DETAIL](../api/options.md#cs-opt-detail)。通过 `insn->detail->x86.operands` 访问 [cs_detail](../api/types.md#cs-detail) 中的 x86 操作数数组。要找第一个内存操作数，可以调用 [cs_op_index](../api/details.md#cs-op-index)，传入类型 `X86_OP_MEM` 和序号 `1`。查询失败或找不到匹配项时，函数返回 `-1`。
