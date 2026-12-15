# 跳过数据

默认情况下，Capstone 遇到无法解码的字节序列就会停止。启用 [CS_OPT_SKIPDATA](../api/options.md#cs-opt-skipdata) 后，Capstone 可以把跳过的字节记为一条数据记录，然后继续解码。如果数据恰好能解码成合法指令，这个选项就不会生效。

Python 示例见 [md.skipdata 和回调函数](../python/options.md#skipdata)。

## 默认跳过多少字节 {#enable}

在下面的 x86 32 位示例里，第一个 `90` 可以解码为 `nop`，接下来的 `f0 90` 无法解码。加上 `-s` 后，cstool 会跳过一个字节，从偏移量 2 处继续。

```sh
cstool -s x32 "90 f0 90 90"
```

```text
 0  90  nop
 1  f0  .byte  0xf0
 2  90  nop
 3  90  nop
```

[默认跳过的字节数](../api/options.md#cs-opt-skipdata)取决于架构和模式。如果剩余字节数不足这个长度，解码就会停止，即使设置了回调也不会调用它。

## 自定义跳过长度 {#customize}

假设输入格式用 `f0 90` 这两个字节作标记。下面的回调一次跳过整个标记，遇到其他无法解码的字节则停止。可以按[示例工程的编译步骤](./iterator.md#build)构建并运行 `skipdata`。

<<< @/../examples/skipdata.c

<<< @/../examples/skipdata.txt

[cs_disasm](../api/disassembly.md#cs-disasm) 把整个缓冲区传给回调。读到标记时，`size` 为 4，`offset` 为 1。[cs_disasm_iter](../api/disassembly.md#cs-disasm-iter) 从标记处开始传递剩余的缓冲区，此时 `size` 为 3，`offset` 为 0。两种情况下都能用 `size - offset` 算出剩余字节数。

## 识别数据记录 {#behavior}

在上面的 x86 示例中，`id == 0` 表示数据记录。`cs_disasm` 的返回条数包含这些记录。`cs_disasm_iter` 成功跳过数据时也会返回 `true`，即使此时 `detail` 指针非空，也不能读取其中的内容。

EVM 的合法指令 `STOP`（字节 `00`）的 ID 也是零。要区分 `STOP` 和数据，请关闭跳过数据功能，分别解码已知的代码区。

<!-- versions: v5 v6 -->
回调一次可以跳过超过 24 个字节。读取位置按实际跳过的长度前移，但 `cs_insn` 的 `size` 和 `bytes` 最多只记录前 24 个字节。
<!-- endversions -->
<!-- versions: v4 -->
回调返回的跳过长度不能超过 `cs_insn.bytes` 的 16 字节容量，也不能超过剩余输入长度。
<!-- endversions -->

如果已经知道数据区的起止位置，直接分开解码前后的代码即可。否则，数据区里的某些字节可能被解码成指令，回调也就没有机会处理它们。
