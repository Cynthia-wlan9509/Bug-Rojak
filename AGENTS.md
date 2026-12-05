这个仓库四个人同时在做，每人一个 Codex 对话。

- 规格在 docs/ 里：API-SPEC.md（后端）、UI-SPEC.md（界面）、DEMO-DATA.md（演示数据）。只照规格做。规格里没有的功能不做，签名、字段名、接口名不改。
- 每个文件只有一个主人，名单在 docs/API-SPEC.md 第 2 节。不改别人的文件。需要别人改时停下来，用一句话说清要改什么。
- 公共类型只在 app/schema.py 里，只有 Xin 改。别人还没写完的函数，测试里用 monkeypatch 顶替，不许自己另写一份。
- 只写代码和测试。不写日志、审查、计划、总结这类文档，不生成截图（data/ 里的演示截图除外）。
- 只写、只跑自己的测试文件 tests/test_{自己的文件名}.py，不建 tests/conftest.py。跑法：.venv\Scripts\python -m pytest tests/test_xxx.py -q
- 只读提示词里点到的规格章节和自己名下的文件。不通读整个仓库。
- 每次开工先拉最新 main，从它开一条新分支。一轮一个 PR，不往已经合并的分支上接着推。
- 做完后提交、推到自己的分支、开 PR。回复不超过五行：改了哪些文件、测试结果、有什么没做。
- 所有文件存成 UTF-8（不带 BOM）。含中文或其他非英文字符的文件只用 apply_patch 写，不用 PowerShell 的重定向、Set-Content、Out-File。写完读回来看一眼，中文不能变成问号。
- 测试不许受本机环境变量影响：每个测试自己用 monkeypatch 把 DISCORD_BOT_TOKEN、DISCORD_CHANNELS 删掉或设成要测的值，BR_MOCK、BR_STATE、CODEX_BIN、OPENAI_API_KEY、BR_API_MODEL 同样。
- 在对话里启动产品的服务器只许带 BR_MOCK=1。要用真 Codex 时由人双击 start.bat 启动。
- 测试不许因为换行符不同而失败（Windows 上的 git 可能把 LF 换成 CRLF）：比较文件内容之前先把回车符去掉，或者按字节读。
- Python 3.12，用仓库里的 .venv。只用 requirements.txt 里的库。
