# 错误处理与解码中断

遍历 `md.disasm()` 时，循环结束并不保证输入已经全部解码。程序如果要求完整解码，需要核对实际消耗的字节数。库报告的错误则可以通过 `CsError` 捕获。

## 判断输入是否已全部解码 {#partial}

[入门示例](../guide/python.md#decode)的最后一个字节是 `add` 指令的立即数。下面的程序去掉了这个字节。

<<< @/../examples/python/incomplete.py

<<< @/../examples/python/incomplete.txt

第一条指令仍能正常解码。第二条指令不完整，迭代在偏移量 3 处结束，没有抛出异常。如果连第一条指令都不完整，迭代器可能一条记录也不返回。

<!-- versions: v5 v6 -->
这里用的是默认的 `count=0`，也没有开启跳过数据。指定条数上限后，即使剩余指令都能解码，循环也可能提前结束。如果设置了[跳过数据的回调](./options.md#skipdata)，实际跳过的字节数还可能超过数据记录的 `size`。
<!-- endversions -->
<!-- versions: v4 -->
这里用的是默认的 `count=0`，也没有开启跳过数据。指定条数上限后，即使剩余指令都能解码，循环也可能提前结束。
<!-- endversions -->

## 捕获 CsError {#cserror}

把 `Cs(...)` 和遍历指令的循环都放在 `try` 块里。`disasm()` 返回生成器，解码错误可能到迭代时才会抛出。程序可以将 `err.errno` 与 `capstone` 模块中的错误常量比较，用 `str(err)` 打印错误说明。

| 错误码 | 如何排查 |
| --- | --- |
| `CS_ERR_ARCH` | 用 `cs_support(arch)` 确认库中是否包含该架构。即使支持该架构，也可能不支持某项查询。 |
| `CS_ERR_MODE` | 检查传给 `Cs` 的[模式标志](../guide/modes.md)是否适用于所选架构。 |
| `CS_ERR_OPTION` | 检查该架构是否接受传入的选项值。 |
| `CS_ERR_DETAIL` | 开启 `md.detail` 后重新解码。已经生成的指令不会自动补上详情。 |
| `CS_ERR_SKIPDATA` | 请确认查询的是指令。若遇到 EVM 的 `STOP`，请参阅[跳过数据时的注意事项](./options.md#skipdata)。 |
| `CS_ERR_DIET` | 检查 `md.diet`。精简版库不提供汇编文本和部分元数据。 |
| `CS_ERR_VERSION` | 按下文的方法核对原生库和 Python 绑定的 API 版本。 |

## 核对安装包和原生库 {#versions}

用运行程序的同一个 Python 解释器执行下面两条命令。

```sh
python -m pip show capstone
python -c "import capstone as cs; print(cs.__file__); print(cs.cs_version(), cs.version_bind())"
```

第一条命令显示安装包的版本。第二条命令先打印实际导入的模块路径，再依次打印已加载的原生库和绑定各自的 API 版本。每个元组包含主版本号、次版本号和两者合并后的数值。请比较两个元组的前两项。

如果导入 `capstone` 时出现 `ModuleNotFoundError`，先确认是否在当前环境中[安装了绑定](../guide/python.md#install)。如果 Python 能找到模块，却在加载原生库时抛出 `ImportError`，请核对解释器的架构，并检查是否设置了 `LIBCAPSTONE_PATH`。绑定会优先在这个目录里查找原生库，之后才会查找安装包自带的库。
