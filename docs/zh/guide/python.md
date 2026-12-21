# Python 绑定

用 Python 的 `capstone` 包可以直接反汇编一段机器码。下面从安装开始，用 `Cs` 解码两条 x86-64 指令，打印每条指令的地址、助记符和操作数。示例使用 Python 3.8 或更高版本。

## 安装 {#install}

先创建虚拟环境。Linux 和 macOS 用户可以运行下面两条命令。

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Windows 用户可以在 PowerShell 中运行以下命令。

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

将 [requirements.txt](/requirements.txt) 保存到当前目录，激活虚拟环境后运行以下命令。
<!-- versions: v4 -->

绑定在导入时依赖 `pkg_resources`。依赖文件中包含兼容的 setuptools 版本，在新建的虚拟环境里也能直接使用。
<!-- endversions -->

```sh
python -m pip install -r requirements.txt
python -c "from importlib.metadata import version; print(version('capstone'))"
```

<!-- versions: v4 v5 -->
第二条命令读取安装包的元数据，结果应与页面顶部的版本号一致。`capstone.__version__` 可能滞后于安装包。两者不一致时，可以[核对实际加载的模块和原生库](../python/errors.md#versions)。
<!-- endversions -->
<!-- versions: v6 -->
第二条命令显示已安装的包版本。Python 会缩写预发布版的后缀，请直接与 `requirements.txt` 中 `capstone==` 后面的版本号核对。如果安装包和原生库版本不一致，可以[检查 Python 实际加载的模块和库](../python/errors.md#versions)。
<!-- endversions -->

## 解码字节串 {#decode}

下面的程序把十六进制字符串转换成字节，再逐条打印解码结果。将代码保存为 `decode.py`，运行 `python decode.py`。

<<< @/../examples/decode.py

<<< @/../examples/decode.txt

`Cs(CS_ARCH_X86, CS_MODE_64)` 选择 x86 的 64 位模式。`md.disasm` 的第二个参数把首字节地址设为 `0x1000`。第一条指令占 3 个字节，下一条的地址就是 `0x1003`。

`bytes.fromhex` 把每两位十六进制数字转成一个字节。这里要注意 `b"48"` 和 `bytes.fromhex("48")` 的区别。前者包含两个 ASCII 字节 `34 38`，后者只有一个字节 `48`。

## 选择接口 {#interface}

只打印汇编列表时，可以用 [disasm_lite](../python/engine.md#listing) 逐条取得 `(address, size, mnemonic, op_str)` 元组。需要原始字节或指令 ID 时，用 `disasm` 取得 [CsInsn 对象](../python/instructions.md)。

要查询[寄存器读写](./registers.md)或读取[内存操作数](./operands.md)，先设置 `md.detail = True` 再解码。如果得到的指令比预期少，可以[检查解码停在了哪个字节](../python/errors.md#partial)。
