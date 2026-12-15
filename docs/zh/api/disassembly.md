# 反汇编

需要保留整批结果时使用 `cs_disasm`，逐条处理时使用 `cs_disasm_iter`。两个接口都从调用方提供的缓冲区读取字节。起始地址表示这些字节在目标程序中的位置，会影响 PC 相对寻址的计算。它可以与当前进程中缓冲区的地址不同。

## cs_disasm

```c
size_t CAPSTONE_API cs_disasm(csh handle, const uint8_t *code,
                              size_t code_size, uint64_t address,
                              size_t count, cs_insn **insn);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 已打开的句柄。整个缓冲区使用该句柄的架构、模式和选项。 |
| `code` | 输入 | 输入缓冲区的首地址。调用期间由调用方保证这段内存可读。 |
| `code_size` | 输入 | 从 `code` 开始可读的字节数。如果字符串末尾的零字节不属于机器码，请扣除它。 |
| `address` | 输入 | 为 `code[0]` 指定的地址。只看缓冲区偏移可传 `0`，计算 PC 相对目标时应传入实际加载地址。 |
| `count` | 输入 | 最多返回的记录数，包含[跳过的数据](./options.md#cs-opt-skipdata)。传 `0` 表示不限条数。 |
| `insn` | 输出 | 指向 `cs_insn *` 变量的指针。先把变量初始化为 `NULL`，成功时由 Capstone 分配数组并写回首地址。 |

返回实际生成的[记录](./types.md#cs-insn)数。返回值大于零时，用数组首地址和这个实际条数调用 [cs_free](#cs-free)。

```c
cs_insn *items = NULL;
size_t n = cs_disasm(handle, code, code_size, address, 0, &items);
if (n > 0) {
    printf("%zu records, first size %u\n", n, (unsigned)items[0].size);
    cs_free(items, n);
}
```

<!-- versions: v5 v6 -->
默认情况下，解码遇到无法识别的字节序列就会停止。即使返回值为正，也可能只处理了缓冲区开头的一部分。对于普通指令，可将最后一条记录的地址加上其长度，与 `address + code_size` 比较。若使用自定义跳过回调，实际跳过的字节数可能超过记录中保存的长度。
<!-- endversions -->
<!-- versions: v4 -->
默认情况下，解码遇到无法识别的字节序列就会停止。即使返回值为正，也可能只处理了缓冲区开头的一部分。对于普通指令，可将最后一条记录的地址加上其长度，与 `address + code_size` 比较。
<!-- endversions -->

返回零表示没有可用结果，此时不要访问数组元素。请在下一次操作前读取 [cs_errno](./engine.md#cs-errno)。输入为空或第一条指令无法解码时，错误码可能仍是 `CS_ERR_OK`。内存分配错误对应 `CS_ERR_MEM`。

## cs_malloc

```c
cs_insn *CAPSTONE_API cs_malloc(csh handle);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 分配和迭代使用同一个句柄。若需要[指令详情](./options.md#cs-opt-detail)，请在分配前开启。 |

成功时返回一个可复用的 `cs_insn *`，仅在开启详情时分配 `detail`。等 [cs_disasm_iter](#cs-disasm-iter) 成功后再读字段。分配失败时返回 `NULL` 并设置 `CS_ERR_MEM`。若更改详情选项，请释放旧对象并重新分配。

## cs_disasm_iter

```c
bool CAPSTONE_API cs_disasm_iter(csh handle, const uint8_t **code,
                                  size_t *size, uint64_t *address,
                                  cs_insn *insn);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 分配 `insn` 时使用的句柄。 |
| `code` | 输入输出 | 传入 `const uint8_t *` 变量的地址。成功后该变量指向下一个未读字节。 |
| `size` | 输入输出 | `*size` 是从 `*code` 开始的剩余字节数。成功后减去本次消耗的字节数。 |
| `address` | 输入输出 | `*address` 是当前字节的地址。成功后增加本次消耗的字节数。 |
| `insn` | 输出 | 由 [cs_malloc](#cs-malloc) 分配的可写指令对象。下次调用会复用这块内存。 |

返回 `true` 时，`insn->address` 保存本次调用前的地址，`*address` 已指向该记录之后的字节。

```c
const uint8_t *next = code;
size_t left = code_size;
uint64_t pc = address;
cs_insn *slot = cs_malloc(handle);
if (slot) {
    while (cs_disasm_iter(handle, &next, &left, &pc, slot)) {
        printf("%u bytes\n", (unsigned)slot->size);
    }
    cs_free(slot, 1);
}
```

返回 `false` 时，三个输入变量保持不变。若 `*size` 已为零，说明输入耗尽，函数会在清除旧错误前返回。若还有剩余字节，请检查 `*code` 和 `cs_errno(handle)`。普通解码失败时错误码可能仍是 `CS_ERR_OK`。用相同输入重试不会推进读取位置。

请在下一次调用前读完或复制所需字段，即使下一次调用可能失败。按值复制 `cs_insn` 时，两个对象仍共用同一个 `detail` 指针。成功跳过数据也会返回 `true`，此时 `id == 0`，没有可用的指令详情。

## cs_free

```c
void CAPSTONE_API cs_free(cs_insn *insn, size_t count);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `insn` | 输入 | 传入 [cs_disasm](#cs-disasm) 返回的数组首地址或 [cs_malloc](#cs-malloc) 返回的指针，不能传数组中间元素的地址。 |
| `count` | 输入 | 批量接口传实际返回的记录数。用 `cs_malloc` 分配的对象一律传 `1`，即使迭代未成功。 |

无返回值。函数会释放各条记录的 `detail` 和结果本身。请在[关闭句柄](./engine.md#cs-close)前释放一次，释放后指向这块内存的指针全部失效。
<!-- versions: v4 -->

## cs_disasm_ex {#cs-disasm-ex}

旧接口 `cs_disasm_ex` 将六个参数原样传给 [cs_disasm](#cs-disasm)，返回实际生成的记录数。调用成功后，用 `cs_free` 释放结果数组，第二个参数传实际返回的记录数。新代码请直接调用 `cs_disasm`。

```c
size_t CAPSTONE_API cs_disasm_ex(csh handle, const uint8_t *code,
                              size_t code_size, uint64_t address,
                              size_t count, cs_insn **insn);
```

| 参数 | 方向 | 说明 |
| --- | --- | --- |
| `handle` | 输入 | 已打开的句柄。整个缓冲区使用该句柄的架构、模式和选项。 |
| `code` | 输入 | 输入缓冲区的首地址。调用期间由调用方保证这段内存可读。 |
| `code_size` | 输入 | 从 `code` 开始可读的字节数。如果字符串末尾的零字节不属于机器码，请扣除它。 |
| `address` | 输入 | 为 `code[0]` 指定的地址。只看缓冲区偏移可传 `0`，计算 PC 相对目标时应传入实际加载地址。 |
| `count` | 输入 | 最多返回的记录数，包含[跳过的数据](./options.md#cs-opt-skipdata)。传 `0` 表示不限条数。 |
| `insn` | 输出 | 指向 `cs_insn *` 变量的指针。先把变量初始化为 `NULL`，成功时由 Capstone 分配数组并写回首地址。 |
<!-- endversions -->
