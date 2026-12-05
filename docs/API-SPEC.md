# 后端规格

当天放在仓库的 `docs/API-SPEC.md`。另外两份规格：`docs/UI-SPEC.md`（下面叫「界面规格」）和 `docs/DEMO-DATA.md`（下面叫「演示数据」）。

这一份规定服务器给页面什么数据、页面点按钮时服务器做什么、每个人写哪些函数。

## 1. 总规则

1. Python 3.12，FastAPI。状态存成一个 JSON 文件 `state/state.json`，不用数据库。
2. 只用五个库：`fastapi`、`uvicorn`、`httpx`、`pillow`、`pytest`。`requirements.txt` 就这五行，谁都不加别的。Discord 和官方 API 都用 `httpx` 直接调。
3. `.gitignore` 四行：`.venv/`、`state/`、`__pycache__/`、`.pytest_cache/`。`.gitattributes` 两行：`* text=auto eol=lf` 和 `*.bat text eol=crlf`（这样每台电脑检出的文本文件都是 LF，只有 `.bat` 保持 Windows 的换行；没有它，Windows 上的 git 会把换行改成 CRLF，拿文件内容和接口返回内容比较的测试就会在别人的电脑上挂）。
4. 启动：在仓库根目录跑 `python -m uvicorn app.server:app --port 8000`。接口都在 `/api/` 下；`app/static/` 挂在 `/`（`html=True`），所以打开 `/` 就是页面。仓库根目录另有一个 `start.bat`（Xin 开场写，内容只用 ASCII 字符），双击就启动：`cd /d %~dp0`；第一个参数是 `mock` 就 `set BR_MOCK=1`，否则 `set BR_MOCK=`；没设 `CODEX_BIN` 时：`where codex` 找得到，就把 `CODEX_BIN` 设成它打出的第一行（完整路径）；找不到，就用 `powershell -NoProfile -Command "(Get-AppxPackage OpenAI.Codex).InstallLocation"` 查出安装目录，把 `CODEX_BIN` 设成它下面的 `app\resources\codex.exe`；端口用 8000，8000 已经有程序在听（`netstat -ano | findstr LISTENING | findstr :8000` 有结果）就用 8010；接着各打一行 `echo Codex: %CODEX_BIN%` 和 `echo Port: {端口}`；另开一个最小化的 `cmd` 等 3 秒后 `start http://127.0.0.1:{端口}`；最后在本窗口跑 `.venv\Scripts\python -m uvicorn app.server:app --host 127.0.0.1 --port {端口}`。要用真 Codex 的时候一律用它启动，不要让 Codex 对话替你启动服务器：那样起来的服务器再去调 Codex，Codex 的沙箱起不来，修复会失败。
5. 页面自己不存业务状态。每个接口做完事，都返回第 3 节的**完整状态**，页面拿到就重画。
6. 要等很久的两件事（整理报告、Codex 修复）在后台线程里做，接口立刻返回。页面每 2 秒调一次 `GET /api/state`。别的要问 agent 的接口（找代码、举一反三）等做完才返回；页面在等的时候把按钮置灰并显示等待条（界面规格第 5 节），要等多久由第 3 节的 `eta` 告诉页面。
7. 所有需要「读懂」「判断」「写」的事都交给 agent，统一走 `app/llm.py`。agent 有三种：`mock`（规则替身）、`desktop`（这台电脑上登录着的 Codex）、`api`（官方 API）。
8. 每款游戏的数据互不相干：渠道、仓库、报告、问题各存各的。模型选择全局共用。
9. 出错时接口返回 400，JSON 里 `detail` 写一句英文原因，状态不变。页面用 `Message.error` 原样显示。接口里调别人的函数时接住的异常，`detail` 末尾要带上异常本身那句话（`... : {异常}`），不许吞掉。
10. 环境变量：

| 名字 | 作用 |
|---|---|
| `BR_MOCK` | 是 `1` 时，不管页面上选了哪个模型，全部走规则替身，Codex 修复也走规则。测试和断网时用 |
| `BR_STATE` | 状态目录，默认 `state`。测试里指到临时目录 |
| `CODEX_BIN` | Codex 命令的位置，默认 `codex` |
| `OPENAI_API_KEY`、`BR_API_MODEL` | `api` 用的 key 和模型名。页面的 Agent 页上填了，就以页面填的为准 |
| `DISCORD_BOT_TOKEN`、`DISCORD_CHANNELS` | 机器人令牌；频道名到频道编号的对应（JSON，如 `{"#sky-island-bugs": "123"}`）。没有令牌就不连 Discord，只用 `data/` 里的报告 |

11. 测试：每人只写 `tests/test_{自己的文件名}.py`，不建 `tests/conftest.py`。每个测试用 `monkeypatch.setenv` 把 `BR_MOCK` 设成 `1`、`BR_STATE` 指到 `tmp_path`。跑法：`.venv\Scripts\python -m pytest tests/test_xxx.py -q`。
12. 类型都用 pydantic 的 `BaseModel`，写在 `app/schema.py`。变成 JSON 时去掉值是 `None` 的键（`exclude_none=True`）。

## 2. 谁写哪个文件

开场时每个 `.py` 都已经有空壳（签名加 `raise NotImplementedError`；只有 `connectors/discord.py` 的三个空壳是直接返回空）。轮到你的那一轮，把空壳写成真的，签名不改。

| 文件 | 主人 | 哪一轮 | 里面的函数 |
|---|---|---|---|
| `app/schema.py` | Xin | 开场 | `Report`、`Issue`、`CodeLine`、`CodeSpot`、`Variant`、`Code`、`Fix`、`Followup`（字段见第 3 节和界面规格第 12 节，名字一字不差；`Variant.issue` 可以是空；`Variant` 另有一个页面不用的 `title`，可以没有；`Report.lang` 的类型就是 `str`，不加任何校验：读过的报告是两个大写字母的语言代码，哪种语言都行，不限于演示数据里的四种；刚从 Discord 进来、还没读过的是空串）；存档用的 `GameState`、`State`（见第 3 节末尾）。`Issue` 除 `title` 外每个字段都有默认值（空串、0、空数组、空字典或 `None`），别人可以先建出来再分步填；`CodeLine.n` 的类型是 `int \| str` |
| `app/llm.py` | Xin | 开场 | `is_mock() -> bool`；`set_agent(name, key=None, model=None)`；`check() -> None`；`ask(prompt, images=[]) -> str`；`ask_json(prompt, images=[])`；`MOCK_TOPICS`；`mock_topic(text) -> dict \| None`。见第 10 节 |
| `app/extract.py` | Xin | 一 | `read_reports(reports) -> None`：给每条报告填 `en`（一句英文意思）。原文是英文的直接抄；只有截图的看图写。`lang` 是空串的报告（从 Discord 新来的）顺便让 agent 判断 `lang`：玩家用哪种语言写的就填哪种，用 ISO 639-1 的两个大写字母（`TH`、`MS`、`ZH`、`EN`、`JA`、`VI`、`ID`、`KO`……），哪种语言都收，认不出填 `EN`。截图文件在 `data/{游戏编号}/shots/{shot}`：拿报告的 `chan` 去 `data/games.json` 里对出游戏编号（`sky` 或 `forest`）；找不到文件的图跳过，不许因此报错 |
| `app/link.py` | Xin | 一 | `group(reports) -> list[Issue]`：归组。每个问题填 `title`、`conf`、`confWhy`、`reports`，`state` 是 0，`code` 是 `{"variants": []}`；每条报告填 `conf`、`why`。`attach(reports, issues) -> list[Issue]`：把新来的报告并进已有的问题，并不进去的另建问题返回。见第 10 节第 10 条 |
| `app/triage.py` | Xin | 一 | `grade(issues, stage, origin=None) -> None`：按第 5 节给每个问题填 `score`、`pri`、`factors`、`route`、`routeWhy`。`stage` 是 `Live` 或 `Beta`。`origin` 只在给举一反三新建的问题定级时传，是出发的那个问题。`recount(issue, stage) -> None`：问题的报告多了以后重算分数，见第 5 节末尾 |
| `app/pipeline.py` | Xin | 一 | `import_reports(gs) -> int`；`run_all(gs, progress) -> None`。见第 4 节 |
| `app/connectors/discord.py` | Xin | 二 | `fetch_new(chan) -> list[Report]`：频道里最近 50 条消息里玩家发的（跳过机器人发的、没有文字的、回复别的消息的；回复是追问，归 `fetch_followups`），每条变成一个 `Report`：`id` 是 `D` 加消息编号后四位，`text` 是原文，`lang` 是空串，`msg` 是消息编号，`chan` 是频道名；哪些已经导入过由 `import_reports` 按 `msg` 去重；频道里有玩家消息、但每一条都既没有文字也没有附件时，抛异常 `Discord returned messages without text. Turn on Message Content Intent for the bot.`（机器人没开读消息内容的权限就是这个样子）；`send_reply(chan, report, text) -> str \| None`：报告有 `msg` 就回在那条消息下面，没有就在频道里新发一条（开头写 `Player {报告编号}: `），返回我们这条消息的编号；`fetch_followups(chan, since) -> list[dict]`：`since` 之后、回复了某条消息的玩家消息（`since` 是 `None` 时查最近 20 条），每条 `{"id": 消息编号, "ref": 被回复的消息编号, "text": 原文}`。没有令牌时三个函数什么都不做，返回空 |
| `app/codesearch.py` | 黄晨禹 | 一 | `find_origin(issue, repo_dir) -> CodeSpot \| None` |
| `app/variants.py` | 黄晨禹 | 一 | `recommend(issue, repo_dir) -> tuple[bool, str]`；`look_ahead(issue, repo_dir, issues) -> list[Variant]`；`new_issue(issue, variant, repo_dir) -> Issue`。见第 6 节 |
| `app/agentfix.py` | 黄晨禹 | 二 | `run_fix(issue, spots, repo_dir, work_dir) -> Fix`；`approve(issue, work_dir) -> None`；`reject(issue, work_dir) -> None`。见第 8 节 |
| `demo_game/` | 黄晨禹 | 开场 | 照演示数据第五节，13 个文件 |
| `app/store.py` | 叶健钦 | 一 | `load() -> State`；`save(state) -> None`；`reset() -> State`。存盘要先写临时文件再改名，并且加锁（后台线程也会存）。服务器进程里只有一份 `State`：启动时 `load()` 一次，之后所有请求和后台线程改的都是这同一个对象，改完 `save`；不要每个请求重新 `load`，那样后台整理和别的请求会互相盖掉 |
| `app/notify.py` | 叶健钦 | 一、二 | 第一轮：`handoff_note(issue) -> str`。第二轮：`stage_of(issue) -> int`；`drafts(issue) -> list[int]`；`send(gs, issue, player, stage) -> None`；`send_all(gs, issue) -> int`；`take_followup(gs, message) -> bool`；`reply_templates(lang) -> dict`。见第 9 节 |
| `app/server.py` | 叶健钦 | 一、二、三 | 第 4 节的接口和第 7 节的把关 |
| `app/static/` | 叶健钦 | 一、二、三 | 照界面规格。`vendor/` 里的六个库文件开场时已经放好 |
| `data/` | 戈天成 | 开场 | 照演示数据第八节 |
| `README.md`、`docs/SUBMISSION.md` | 戈天成 | 三 | |
| `start.bat` | Xin | 开场 | 双击启动，见第 1 节第 4 条 |
| `scripts/accuracy.py`、`accuracy.bat` | Xin | 加做 | 拿一套有人工答案的报告跑归组，算出 `accuracy`，见第 12 节。没做就没有这两个文件 |

别人这一轮才写的函数还是空壳，你的代码要调它时照签名调就行；你的测试里用 `monkeypatch` 把那个函数顶替掉，返回 `schema.py` 里的类型。不许自己另写一份别人的模块。

## 3. 服务器返回的状态

每个接口返回的都是这个形状。它不是存档本身，是 `server.py` 里的 `view(state) -> dict` 每次从存档现算出来的：

```json
{
  "cur": "sky",
  "agent": null,
  "api": {"key": false, "model": ""},
  "running": 0,
  "eta": {"import": 1, "run": 1, "sort": 1, "find-code": 1, "look-ahead": 1, "fix": 1, "send": 1, "agent": 1},
  "games": [
    {"id": "sky", "name": "Sky Island", "stage": "Live", "chan": "#sky-island-bugs", "repo": "demo_game/sky-island", "files": 9,
     "discord": false, "code": false, "imported": false, "ran": false, "reports": 0, "issues": 0}
  ],
  "reports": [],
  "issues": [],
  "replies": {"S1": {"TH": "", "MS": "", "ZH": "", "EN": ""}, "S2": {}, "S3": {}},
  "accuracy": null
}
```

后台的「全部跑一遍」失败时，顶层多一个 `error`（一句英文原因），每次开始整理时清掉（点 `run`，或者导入以后服务器自己接着整理）。

| 字段 | 含义 |
|---|---|
| `cur` | 当前游戏，`sky` 或 `forest`。服务器记着 |
| `agent` | 全局选的模型：`null`、`desktop` 或 `api` |
| `api` | `key`：服务器存着 API key 没有（真或假；key 本身永远不返回）。`model`：存着的模型名，没有就是空串 |
| `eta` | 每件要等的事大概要几秒，页面的等待条用。键固定这八个。`State.took` 里有这个键就用它（上一次真的用了几秒），没有就用下面「默认要等几秒」那张表 |
| `running` | 当前游戏：0 没在跑，1、2、3 是正在读、正在整理、正在定级 |
| `games` | 两款都给，顺序 `sky`、`forest`。`name`、`stage`、`chan`、`repo` 来自 `data/games.json`；`files` 是那个文件夹里的文件个数（接没接都给）；`discord`、`code` 是渠道和仓库接了没有；`imported`、`ran`；`reports` 是导入的报告条数；`issues` 是问题个数 |
| `reports` | 当前游戏导入的全部报告，顺序照导入的先后（先是 `reports.json` 里的顺序，后面是从 Discord 来的）。每条：`id`、`lang`、`text`（只有截图的，导入时写成 `(screenshot only)`）、`en`、`shot`（截图文件名，没有截图就没有这个键，页面只看有没有）、`chan`、`issue`（跑过以后是它所在问题的编号）。`Report` 类型另有页面不用的 `mock_en`、`msg`（玩家那条 Discord 消息的编号）、`our_msg`（我们最后一次回复的消息编号），`view` 返回时去掉这三个键；整理过的报告，`issue`、`conf`、`why` 在顶层 `reports` 和问题里的 `reports` 上都带；还没整理的（刚导入的）没有 `issue`。收件箱用它找还没整理的报告 |
| `issues` | 当前游戏的全部问题，按 `score` 从高到低。每个问题的字段照界面规格第 12 节。举一反三新找到的问题在找到之前不存在 |
| `replies` | 三段回复的固定原文。`TH`、`MS`、`ZH`、`EN` 四种照界面规格第 9 节末尾那十二句；当前游戏的 `gs.replies` 里别的语言（agent 译好的三句）也并进来，如 `"S1": {"TH": "", "MS": "", "ZH": "", "EN": "", "JA": ""}` |
| `accuracy` | 没测过是 `null`。测过是 `{"reports": 55, "right": 100, "wrong": 0, "alone": 33, "confirmed": 85, "found": 33, "total": 39}`（七个数怎么算见第 12 节）。`reset` 不清它 |

默认要等几秒（`eta` 用）：

| 键 | 是什么 | 走替身 | `desktop` | `api` |
|---|---|---|---|---|
| `import` | 导入 | 1 | 3 | 3 |
| `run` | 第一次整理 | 1 | 90 | 25 |
| `sort` | 整理新来的报告 | 1 | 45 | 15 |
| `find-code` | 找代码 | 1 | 20 | 8 |
| `look-ahead` | 举一反三 | 1 | 20 | 8 |
| `fix` | Codex 修复 | 1 | 60 | 60 |
| `send` | 发回复 | 1 | 2 | 2 |
| `agent` | 选模型时的连通检查 | 1 | 1 | 5 |

问题对象在界面规格那张表之外多三个键：

- `working`：Codex 正在修这个问题时才有，值是已经等了多少秒（整数，刚开始就是 1）。没在修时没有这个键。
- `error`：上一次 Codex 修复失败时才有，一句英文原因。再点一次修复就清掉。
- `handoff`：交给工程师以后才有，交接单全文。

问题里每条报告多一个 `id`（如 `R06`）。「玩家序号」就是这条报告在这个问题的 `reports` 里排第几，从 0 数。`code` 永远有：没找代码之前是 `{"variants": []}`，没有 `origin`，问题上也没有 `rec` 和 `pattern` 这两个键。文件名一律是相对这款游戏代码文件夹的路径（如 `startup.js`），行号从 1 数。`fixedBy`、`followup.handled` 服务器只存英文，页面显示时自己换语言。

存档（`store` 读写的东西，和上面返回的形状不是一回事）：

- `State`：`cur`、`agent`、`api_key`、`api_model`（这两个可以没有）、`took`（字典，接口名到秒数，默认空）、`took_for`（这些秒数是哪个模型测出来的：agent 名加模型名，如 `desktop:`、`api:gpt-x`，默认空串）、`accuracy`、`games`（字典，键是 `sky`、`forest`，值是 `GameState`）。
- `GameState`：`id`、`name`、`stage`、`chan`、`repo`（这五个来自 `data/games.json`）、`discord`、`code`、`imported`、`ran`（四个真假值，默认假）、`running`（默认 0）、`error`、`reports`（`Report` 的列表）、`issues`（`Issue` 的列表）、`last_seen`（查 Discord 用的最后一条消息编号）、`replies`（字典，键是语言代码，值是 `{"S1": "", "S2": "", "S3": ""}`，默认空；只放四种固定语言之外的）。
- `store.load()` 在没有存档时，照 `data/games.json` 建两个空的 `GameState` 返回。`reset()` 也是这样重建（保留 `accuracy`、`api_key`、`api_model`、`took`、`took_for`）并存盘。

问题编号：第一次 `run_all` 定完级以后，按分数从高到低编 `I-1`、`I-2`……（Forest Rally 是 `F-1`……），分数一样的按第一条报告的编号先后。编好以后不再变：之后改等级、举一反三、整理新来的报告，都不动已有的编号；新建的问题（举一反三找到的、新报告归不进已有问题的）接着已有的最大编号往后编（一次新建好几个时按返回的先后；一个已有的问题都没有就从 1 开始）。只有 `reset` 会清掉重来。

## 4. 接口

除了第一个都是 `POST`，请求体是 JSON（没有参数时不用带），返回第 3 节的完整状态。`{g}` 是 `sky` 或 `forest`，`{id}` 是问题编号（在当前游戏里找）。

| 接口 | 哪一轮 | 请求体 | 做什么 |
|---|---|---|---|
| `GET /api/state` | 一 | | 只返回状态。第二轮起：每次调用时，如果当前游戏接了渠道且距上次查超过 5 秒，调 `fetch_followups(gs.chan, gs.last_seen)`，把每条交给 `take_followup`；拿到的列表不空时把 `gs.last_seen` 改成最后一条的消息编号并存盘 |
| `/api/agent` | 一 | `agent`：`desktop` 或 `api`；选 `api` 时可带 `key`、`model` | 选模型。选 `desktop`：`CODEX_BIN` 指的命令找不到（`shutil.which` 是空）就返回 400 `Codex was not found on this computer. Install the Codex CLI or set CODEX_BIN.`；找得到就调 `llm.set_agent("desktop")`。选 `api`：key 依次取请求里的、存档里的、`OPENAI_API_KEY`；模型名依次取请求里的、存档里的、`BR_API_MODEL`（请求里是空串当没带）；没有 key 返回 400 `Enter an API key first.`，没有模型名返回 400 `Enter a model name first.`；都有就调 `llm.set_agent("api", key, model)` 再调 `llm.check()`，`check` 抛异常时把模型恢复成原来的，返回 400 `Could not reach the API : {异常}`；成功后把 key 和模型名存进存档。`BR_MOCK` 是 `1` 时不查命令在不在，也不调 `check`。选成功以后，这一次的「agent 名加模型名」和存档里的 `took_for` 不一样，才把 `took` 清空并把 `took_for` 改成这一次的；一样就不动（所以 `Start over` 以后重选同一个模型，原来测出来的秒数还在） |
| `/api/games/{g}/open` | 一 | | 把当前游戏换成这一款 |
| `/api/games/{g}/channel` | 一 | | 接入这款游戏的 Discord 频道，`discord` 设真 |
| `/api/games/{g}/repo` | 一 | | 接入这款游戏的代码文件夹，`code` 设真 |
| `/api/games/{g}/import` | 一 | | 可以反复点，每次只加新的。调 `import_reports`：读 `data/{g}/reports.json`（`id` 已经在 `gs.reports` 里的不再加），加上 `fetch_new` 拿到的、`msg` 还没导入过的消息，接在 `gs.reports` 后面（`text` 是空的一律改成 `(screenshot only)`），`imported` 设真，返回这一次新加的条数。这款游戏已经整理过（`ran` 是真）而且这一次新加的条数大于 0：服务器先把 `running` 设成 1、把要返回的状态算好，再和 `run` 一样开后台线程整理（所以返回的 `running` 一定是 1） |
| `/api/games/{g}/run` | 一 | | 先把 `running` 设成 1、清掉 `error`、把要返回的状态算好，再开后台线程调 `run_all(gs, progress)`，立刻返回（所以返回的 `running` 一定是 1）。`progress(n)` 由服务器传进去，作用是把 `running` 改成 n 并存盘。`run_all` 做什么见表后面的「整理」。`run_all` 用 `try/finally` 保证出错也调 `progress(0)`，异常照样往外抛；服务器的后台线程接住异常，把一句英文原因写进 `gs.error` 并存盘 |
| `/api/reset` | 一 | | 两款游戏都清空，模型清空，当前游戏回到 `sky`，删掉 `{BR_STATE}/work/`（删目录时兼容 Windows 只读 `.git` 文件：遇权限错先 `chmod` 可写再删） |
| `/api/issues/{id}/merge` | 一 | | 人确认归并。`state` 0 变 1 |
| `/api/issues/{id}/handoff` | 一 | | 交给工程师。`route` 是 `codex` 时把 `manual` 设真（涉及钱的不设）；`handoff` 填 `handoff_note` 的结果；`state` 变 4 |
| `/api/issues/{id}/find-code` | 二 | | 先调 `find_origin`，把结果写进 `code.origin`，再调 `recommend`（它读 `issue.code.origin`）；填 `code.variants`（空数组）、`rec`、`pattern`。`state` 1 变 2。`find_origin` 返回 `None` 时报 400 `Could not find the line behind this bug.` |
| `/api/issues/{id}/look-ahead` | 二 | `yes`：真或假 | 真：调 `look_ahead`，结果放进 `code.variants`；对其中 `issue` 是空的每一处，调 `new_issue(issue, variant, repo_dir)` 建新问题、给它编号、调 `grade([新问题], stage, origin=issue)`、加进问题列表，再把编号填回那一处的 `issue`；`ahead` 设 `done`。假：`ahead` 设 `skipped`。`state` 2 变 3 |
| `/api/issues/{id}/variant` | 二 | `file`、`on` | 勾上或取消一个同类位置 |
| `/api/issues/{id}/reply` | 二 | `player`（从 0 数）、`stage`（1 到 3），可带 `text`，可带 `send` | 带 `text`：存进 `text["{player}-{stage}"]`。`send` 是真：调 `notify.send` |
| `/api/issues/{id}/reply-all` | 二 | | 调 `notify.send_all`：把当前这一步所有没发的草稿都发出去 |
| `/api/issues/{id}/followup` | 二 | `action`：`add` 或 `new` | `add`：`followup.handled` 写 `Added to this issue`。`new`：写 `Made a new report`。别的都不变 |
| `/api/issues/{id}/fix` | 三 | | 被修位置 = 起点，加上 `ahead` 是 `done` 时勾着的、对应问题 `state<5` 的同类位置。把这些位置都变成 `CodeSpot`（起点在前）传给 `run_fix`。开后台线程调 `run_fix`，立刻返回，此时 `working` 已经是 1：服务器记下开始修的时间，每次给状态时 `working` 现算，等于已经过去的整秒数，最小 1。成功：填 `fix`，`state` 3 变 4。失败：`state` 留在 3，`error` 写原因。两种情况都去掉 `working` |
| `/api/issues/{id}/approve` | 三 | | 调 `agentfix.approve`。本问题 `state` 变 5，`fixedBy` 写 `Codex`，`fixed` 设成被修位置的数组（`list[CodeSpot]`，起点在前）。被修位置里每个同类问题也变 5：`fixedBy` 写 `Codex, together with {id}`，`ahead` 没有就设 `none`，没有 `code.origin` 就把这一处填进去，`fixed` 设成只含它自己起点的数组，`fix` 复制一份（`diff` 只留它那个文件的几行） |
| `/api/issues/{id}/reject` | 三 | | 调 `agentfix.reject`。去掉 `fix`，`state` 4 变 3，勾选保留 |
| `/api/issues/{id}/mark-fixed` | 三 | | 工程师修好了。`state` 4 变 5，`fixedBy` 写 `A person` |

下文和第 2 节里的 `gs` 是存档里这款游戏的 `GameState`。

整理（`pipeline.run_all`）分两种：

- 第一次（`gs.ran` 是假）：`progress(1)`、`read_reports(全部报告)`；`progress(2)`、`group`；`progress(3)`、`grade`、照第 3 节编号；`ran` 设真；`progress(0)`。
- 以后（`gs.ran` 是真）：只处理还没有 `issue` 的报告，下面叫新报告。一条都没有就直接 `progress(0)` 返回。`progress(1)`、`read_reports(新报告)`；`progress(2)`、`新问题 = attach(新报告, gs.issues)`；`progress(3)`：对每个并进了新报告的已有问题调 `recount(问题, gs.stage)`，新问题不是空数组时才调 `grade(新问题, gs.stage)`（空的就不调，不问 agent）、接着已有的最大编号往后编、加进 `gs.issues`；`progress(0)`。已有问题的编号、`state`、`route`、`code`、`fix`、已经发出的回复全都不动；新并进来的玩家在 Replies 里自动得到当前这一步的草稿（第 9 节）。
- 两种都一样：读完报告以后，`gs.reports` 里出现了 `TH`、`MS`、`ZH`、`EN` 之外、`gs.replies` 里还没有的语言，就调 `notify.reply_templates(lang)`，结果存进 `gs.replies[lang]`。这一步出错就跳过，不影响整理。

计时：`import`、`run`（第一次整理记成 `run`，整理新报告记成 `sort`）、`find-code`、`look-ahead`、`fix`、`reply` 和 `reply-all`（都记成 `send`）、`agent` 这几个接口，做成功以后把这一次用的秒数（向上取整，最小 1）记进 `State.took`。走替身时不记。

## 5. 定级规则（`triage.py`）

分数是下面几项相加，超过 100 记 100。每一项写进 `factors`，三个字符串：规则名、看到了什么、带正号的分数。

| 规则名 | 怎么给分 | 「看到了什么」怎么写 |
|---|---|---|
| `Impact` | 没法进游戏或没法玩一局 `+45`；某个功能用不了 `+25`；能用但被耽误或结果不对 `+15`；只是看着不对 `+5` | agent 写的六个词以内的英文短语 |
| `Money` | 玩家丢了钱、要求赔钱、或涉及银行卡/密码等资金安全风险 `+60`，没有 `+0` | `Players lost money` 或 `No money lost` |
| `Reach` | 4 条报告以上 `+15`；2 到 3 条 `+10`；1 条 `+5`；没有报告 `+0` | `5 players`、`1 player`、`No player yet`。游戏是 `Beta` 时把 `player` 换成 `tester` |
| `Spread` | 3 种语言以上 `+10`；2 种 `+5`；1 种 `+0`。没有报告时不列这一项 | `4 languages`、`1 language` |
| `Look-ahead` | 只有举一反三新建的问题有这一项，`+10` | `Same mistake as {出发的问题编号}` |

顺序：丢了钱时 `Money` 排第一、`Impact` 第二；没丢钱时 `Impact` 第一、`Money` 第二。后面依次 `Reach`、`Spread`、`Look-ahead`。

等级：丢了钱或 80 分以上是 `P0`；50 到 79 是 `P1`；25 到 49 是 `P2`；其余 `P3`。

该谁修：丢了钱 `route` 是 `person`，`routeWhy` 写 `Money was taken. A person fixes it and decides on refunds.`；其余 `route` 是 `codex`，`routeWhy` 写 `A code bug with no money involved. The fix can be read as a diff.`

`Impact` 属于哪一档、有没有丢钱，由 agent 判断：所有问题一次问完（一次 `ask_json`）。提问照抄下面这段，末尾接问题列表的 JSON（每项 `title` 和各条报告的 `en`）：

```text
Grade each issue below. Reply with JSON only, shaped exactly like this example:
{"issues": [{"n": 0, "impact": 45, "what": "Game cannot start", "money": false}]}
n is the issue's position in the list, starting at 0.
impact is one of 45, 25, 15, 5:
45 = players cannot get into the game, or cannot play a match (a black screen when entering a battle or a match counts as 45);
25 = one feature cannot be used;
15 = it works but is delayed or gives a wrong result;
5 = it only looks wrong.
what = an English phrase of at most six words saying what players see.
money = true only if players lost money, ask for a refund, or card or password safety is at risk.
Issues:
```

agent 写的短语超过六个词就只留前六个词。其余几项直接数。举一反三新建的问题（带 `found` 而且还没有报告），`Impact` 比 `origin` 的那一项低一档（45 变 25，25 变 15，15 和 5 都记 5；还没有玩家遇到），不用问 agent，短语写 `Same mistake, not hit yet`。

`recount(issue, stage)`：问题的报告多了以后用。照上面的表重写 `Reach` 和 `Spread` 两项（原来没有 `Spread` 就按上面的顺序插进去），其余各项原样留着；`score` 重新相加（超过 100 记 100），`pri` 照新分数重定（丢了钱的仍是 `P0`）。`route`、`routeWhy` 不动。不问 agent。举一反三找出来的问题（带 `found`）后来有了报告，`Impact` 那一项也照样不动。

## 6. 找代码和举一反三（`codesearch.py`、`variants.py`）

1. `find_origin`：把这款游戏代码文件夹里所有文件的内容和这个问题的标题、报告的英文意思一起给 agent，问最可能对应的文件和行号。即使代码里看不出明显语法错误，只要涉及同一功能或错误码（如 `PAY-302`），也要返回最可能的那一行；完全无关才返回 `None`。返回 `CodeSpot`：`file`（文件名，不带文件夹）、`line`（出错那一行的行号，从 1 数）、`lines`（`line` 这一行和它前后各两行；命中的行 `k` 标 `hit`，最多标相邻两行）。找不到返回 `None`。
2. `recommend`：返回（真或假，一句英文理由）。真假和理由都不问 agent：用 `look_ahead` 找同类位置的那套查找，别的文件里找得到同样的写法就是真，找不到就是假；理由用第 10 节替身的那两句。
3. `look_ahead`：在仓库里找和起点同样的错（同样的调用、同样的先后顺序）。每找到一处是一个 `Variant`：`file`、`line`、`lines`（出错的行和它前面一行，出错的行标 `hit`，最多标相邻两行）、`on` 是真。然后看 `issues` 里有没有哪个问题说的就是这个地方：有，`issue` 填它的编号，`known` 填它的报告条数；没有，`issue` 留空，`known` 填 0。结果按文件名排序。用真模型时这一步也问 agent（一次 `ask_json`）：把找到的每一处（文件名、函数名、那几行）和 `issues` 里其余每个有报告的问题（编号、标题、报告的英文意思）一起给它，问每一处对应哪个编号或者都不对应；玩家说的现象发生在这个文件管的那个场景或功能上就算对应（比如 `battle.js` 的 `startMatch` 对应「进战斗黑屏」那个问题）。对应上的不许再新建问题。都不对应的那一处，同一次提问里顺便要一个标题，句式 `{Something} may {出发的问题的症状}`（如 `Guild hall may show a black screen`），记在那一处的 `title` 上；提问里的回答例子要把 `title` 这个键写出来。
4. 写法正确的文件不能被找出来。演示数据里的 `shop.js` 和 `mailbox.js` 就是用来检查这一条的。
5. `new_issue(issue, variant, repo_dir)`：给一处还没人报的同类位置建问题。`title`：这一处带着 `title` 就用它，没有就用第 10 节替身的句式，不再另问 agent；`found` 填出发的问题的编号；`state` 是 3；`ahead` 是 `none`；`conf` 是 0；`reports` 空；`route` 是 `codex`；`code.origin` 是这一处（`lines` 改成前后各两行）；`code.variants` 空；`rec` 假；`pattern` 写 `Found by the look-ahead from {编号}.`。编号和定级由服务器做。

## 7. 服务器的把关（`server.py`）

下面这些情况返回 400，`detail` 写英文原因，状态不变：

- 没接渠道就导入；没导入或没选模型就跑；已经整理过、又没有还没整理的报告，却调 `run`（`detail` 写 `Nothing new to sort.`）。
- 这款游戏没接仓库，却调 `find-code`、`look-ahead`、`fix`。
- `route` 是 `person` 或者 `manual` 是真，却调 `look-ahead`、`fix`、`approve`、`reject`。涉及钱的问题永远不交给 Codex。
- `route` 是 `codex` 且 `manual` 不是真，却调 `mark-fixed`。
- 问题不在该在的 `state`：`merge` 要 0；`find-code` 要 1；`look-ahead` 要 2；`variant`、`fix` 要 3；`approve`、`reject`、`mark-fixed` 要 4；`handoff` 要 1（没接仓库）或 2（`route` 是 `person`）。
- 正在跑（`running` 不是 0）或者有问题正在修（有 `working`）时，又调 `run`、`fix`、`reset`、`open`、`import`。
- 游戏编号或问题编号不存在（这一种返回 404）。

## 8. Codex 修复（`agentfix.py`）

1. `work_dir` 是 `{BR_STATE}/work/{游戏}/`，由服务器传进来。它不存在时，把 `repo_dir` 整个复制过去，在里面 `git init -b main`，设好这个仓库自己的 `user.name` 和 `user.email`，提交一次。主分支就是 `main`。以后都在这个副本里干，原文件夹不动。
2. `run_fix`：在副本里开分支 `codex/fix-{id}`（已经有就先删掉）。让 Codex 只改 `spots` 里那几个文件：`{CODEX_BIN} exec -C {work_dir} -s workspace-write --skip-git-repo-check --color never -c model_reasoning_effort=low -o {临时文件}`，提问从标准输入给（UTF-8；命令行末尾不写 `-`，不给提问参数时 Codex 自己读标准输入）。提问里写清每个位置的文件、行号、问题是什么，并且把这几个文件的全文带行号贴进去（Codex 不用再去读文件）；明确要求把列表里的**每一处同类位置都一起修掉**、只许改这几个文件、直接用 `apply_patch` 改、不需要运行任何命令；并要求最后只回一句不超过 20 个词的英文、不带链接和文件路径。超过 180 秒算失败。
3. 做完由 `run_fix` 自己 `git add`、`git commit`，取这次提交的 diff 变成 `fix.diff`：每个文件先一行 `{"n": "", "t": 文件名, "k": "file"}`，再是删掉的行（`k` 是 `del`，`n` 是旧行号）和加上的行（`k` 是 `add`，`n` 是新行号）。不带上下文行和 `@@` 行，`t` 不带开头的加减号。文件的顺序照 `spots` 的顺序（起点在前）。`fix.summary` 是 Codex 最后一句话（临时文件里的内容，取第一行）：其中的 Markdown 链接 `[名字](路径)` 换成 `名字`，只留第一句，超过 160 个字符就截断。`fix.branch` 是分支名。
4. Codex 改了别的文件、或者什么都没改、或者超时：切回主分支、删掉分支、抛出异常，异常里写一句英文原因。
5. `approve`：切回主分支，把 `codex/fix-{id}` 快进合并进来。`reject`：切回主分支，删掉分支。
6. `BR_MOCK` 是 `1` 时不调 Codex，用规则改：`showScene(x)` 在前、`assets.load(x)` 在后的两行，换成 `await assets.load(x);` 在前、`showScene(x);` 在后，函数前面没有 `async` 就加上。`fix.summary` 写 `Load the assets first, then show the scene.`。认不出这种写法就按第 4 条算失败。

## 9. 回复和交接单（`notify.py`）

1. 一共三步。`stage_of`：`state` 是 5 → 3；否则 `state>=2` 且有 `code.origin` → 2；否则 `state>=1` → 1；`state` 是 0 → 0。
2. `drafts`：当前这一步还没发的玩家序号（`sent["{玩家序号}-{步}"]` 不是真）。只起草最新那一步，前面没发的不再发。没有报告的问题没有草稿。
3. 草稿的文字：`text["{玩家序号}-{步}"]` 有就用它（人在页面上改过的），没有就用固定原文：`lang` 是 `TH`、`MS`、`ZH`、`EN` 时用界面规格第 9 节那十二句里对应的一句；别的语言用 `gs.replies[lang]` 里那一步的句子；两处都没有（比如 `lang` 是空串，或者那种语言还没译）用 `EN` 那句。人改过的文字优先，有它就不去查固定原文。
4. `send`：调 `discord.send_reply`，把返回的消息编号记在那条报告的 `our_msg` 上，然后 `sent["{玩家序号}-{步}"]` 设真。没有令牌时 `send_reply` 什么都不做，照样记账。发失败抛异常，接口报 400。
5. `take_followup(gs, message)`：`message` 是 `fetch_followups` 给的那种字典。找到 `msg` 或 `our_msg` 等于 `ref` 的那条报告和它所在的问题；找不到返回假。我们已经给这个玩家发过第 1 步、而且这个问题现在没有没处理的 `followup`，就挂上 `followup`：`who`（玩家序号）、`text`、`en`（替身直接抄原文；否则调 `llm.ask`，提问是 `Translate this player message into one short English sentence:` 换行接原文）。挂上返回真。
6. `handoff_note(issue)`：纯文字，行间用换行。第一行 `Issue {id} · {pri} · {title}`；第二行 `Reports: {条数} ({语言去重，按报告顺序，", " 连接}) · Discord`；第三行：有 `code.origin` 时 `Likely place: {file}:{line}`，否则 `Code: no repository connected, not searched`；`route` 是 `person` 时加一行 `Money is involved: fix delivery, then decide refunds.`；最后一行 `The "fixed" reply to players waits until you mark this fixed.`
7. `reply_templates(lang) -> dict`：给四种固定语言之外的语言备好三句回复，返回 `{"S1": "", "S2": "", "S3": ""}`。替身直接返回三句 `EN` 原文。否则问一次 agent（`ask_json`），提问照抄下面这段，`{lang}` 换成语言代码；哪一句没译出来就用那一句的 `EN` 原文：

   ```text
   Translate these three customer support messages into the language whose ISO 639-1 code is {lang}. Keep the version number 1.4.2 as it is. Reply with JSON only, shaped exactly like this example:
   {"S1": "...", "S2": "...", "S3": "..."}
   S1: We got your report. The team is looking into it.
   S2: We found the cause. A fix is on the way.
   S3: Thanks for the report. This is fixed in version 1.4.2.
   ```

## 10. agent 和规则替身（`llm.py`）

1. `set_agent(name, key=None, model=None)`：记在模块变量里，`name` 是 `None`、`desktop` 或 `api`；`key` 和 `model` 只有 `api` 用。`llm.py` 自己不读写存档；服务器在启动时（把存档里的 `agent`、`api_key`、`api_model` 传进来）和选模型时调它。
2. `is_mock()`：`BR_MOCK` 是 `1`，或者还没选模型，就是真。
3. `ask`：`is_mock()` 是真时抛异常（替身不走 `ask`，见第 6 条）。
   - `desktop`：`{CODEX_BIN} exec -s read-only --skip-git-repo-check --color never -c model_reasoning_effort=low -o {临时文件}`，后面每张图片加一个 `-i 路径`。提问从标准输入给（UTF-8）。命令行末尾不写 `-`：`-i` 会把跟在它后面的 `-` 也当成一张图片；不给提问参数时 Codex 自己读标准输入。答案读临时文件，超过 180 秒算失败。
   - `api`：用 `httpx` 向 `https://api.openai.com/v1/responses` 发 `POST`，头 `Authorization: Bearer {key}`，请求体 `{"model": 模型名, "input": [{"role": "user", "content": [{"type": "input_text", "text": 提问}, {"type": "input_image", "image_url": "data:image/png;base64,..."}]}]}`（每张图片一项 `input_image`，没有图片就只有 `input_text`），超时 180 秒。答案是返回 JSON 的 `output` 里 `type` 是 `message` 的各项、其 `content` 里 `type` 是 `output_text` 的 `text`，连在一起。返回不是 200 时抛异常，异常里写状态码和返回体里的 `error.message`。key 和模型名用 `set_agent` 传进来的，没传就读 `OPENAI_API_KEY`、`BR_API_MODEL`。
   - `check()`：替身和 `desktop` 什么都不做。`api`：发一条不带图、不走缓存的提问 `Reply with the single word OK.`，失败就抛异常。
4. 同样的模型（agent 名加模型名）、提问和图片，答案存在 `{BR_STATE}/cache/` 里，第二次直接读，不再问。`reset` 不清缓存：同一套演示数据走第二遍时，读、归组、定级、找代码都是秒出。
5. `ask_json`：在提问末尾加一句只回 JSON，把答案解析成对象；解析不了再问一次，还不行就抛异常。
6. 规则替身：每个模块自己写。函数开头看 `llm.is_mock()`，是真就走本模块的规则，不调 `ask`。规则都建在下面这张表上，表写在 `llm.py` 的 `MOCK_TOPICS` 里（一个字典的列表，键是 `topic`、`words`、`impact`、`what`、`money`、`find`），顺序照表：

| `topic` | `words`（英文转小写后，包含就算命中） | `impact` | `what` | `money` | `find` |
|---|---|---|---|---|---|
| `payment` | `paid`、`gem`、`charge`、`topped up`、`receipt`、`payment` | 25 | `Purchase unusable` | 真 | `await grantGems(order)` |
| `startup` | `logo`、`black` | 45 | `Cannot start the game` | 假 | `showScene("home")` |
| `battle` | `battle`、`match` | 45 | `Cannot play a match` | 假 | `showScene("battle")` |
| `daily` | `daily`、`reward`、`reset`、`countdown`、`relaunch`、`reopen` | 15 | `A reward is delayed` | 假 | `timer.start(DAY)` |
| `settings` | `settings`、`cut off`、`overflow`、`letters`、`label` | 5 | `Looks wrong, still usable` | 假 | `overflow: hidden` |
| `bridge` | `bridge`、`canyon`、`falls`、`drops` | 45 | `A race cannot be finished` | 假 | `addBridge("canyon"` |
| `hud` | `lap timer`、`minimap` | 5 | `Looks wrong, still playable` | 假 | `.lap-timer` |

   - `mock_topic(text)`：返回命中 `words` 个数最多的那一行；一样多取靠前的；一个都没命中返回 `None`。
   - `read_reports`：`en` 直接用那条报告的 `mock_en`，没有 `mock_en`（从 Discord 来的）就抄 `text`。`lang` 是空串时看 `text` 里的字：有泰文字母填 `TH`，有日文假名填 `JA`，有韩文字母填 `KO`，有汉字填 `ZH`，都没有填 `EN`。
   - `attach`：新报告的 `mock_topic(en)` 和某个已有问题标题的 `mock_topic` 是同一行，就并进那个问题，`conf` 和 `why` 的写法同 `group`；否则算并不进去。新报告没有主题（`mock_topic` 是 `None`）一律算并不进去。
   - `group`：`mock_topic(en)` 相同的报告归成一个问题，没有主题的各自成一个问题；问题按第一条报告的先后排。每条报告的 `conf`：命中 2 个以上的词是 95，只命中 1 个是 70。`why`：`Mentions {命中的词，", " 连接}.`。`title`：这一组第一条报告的 `en`，去掉句末的句号。`confWhy`：一条，`{n} reports mention the same thing: {topic}`。
   - `grade`：用问题标题的 `mock_topic` 那一行的 `impact`、`what`、`money`；没有主题按 15、`Works, but not as expected`、假。
   - `find_origin`：在代码文件夹里找第一处包含 `find` 的行。
   - `recommend`：`look_ahead` 能找到东西就是真，理由 `The same call order appears in other files, so the same mistake is likely elsewhere.`；否则假，理由 `Only one place is written this way, so a look-ahead is unlikely to find more.`
   - `look_ahead`：只认一种写法：一行 `showScene(x)`，后面两行之内有 `assets.load(x)`。起点那几行不是这种写法时，什么都找不到；是这种写法时，在起点以外的文件里找。判断「已有问题说的是不是这个地方」：那个问题的 `code.origin.file` 就是这个文件，或者它标题的 `mock_topic` 的 `find` 出现在这个文件里。
   - `new_issue` 的标题：`{文件名去掉扩展名，首字母大写} may have the same bug as {编号}`。
   - 替身不许读 `answers.json`，答案表只给测试用。
7. 问题的 `conf`：只有一条报告是 100，这条报告的 `conf` 也是 100，`why` 写 `The only report of this problem.`，`confWhy` 是空数组。多条报告时是各条 `conf` 的平均数，四舍五入；`confWhy` 最多三句英文。每条报告的 `conf` 是 0 到 100 的整数，意思是「这条属于这个问题」有多大把握；拿不准的（比如也可能是别的原因）必须低于 85。归组的提问照抄下面这段，末尾接报告列表的 JSON（每项 `id` 和 `en`）。agent 回的 `conf` 不大于 1 时当成比例，乘 100 再取整。

   ```text
   Group these player bug reports: reports describing the same problem go into one issue. Reply with JSON only, shaped exactly like this example:
   {"issues": [{"title": "Black screen after logo", "confWhy": ["All of them describe a black screen right after the logo."], "reports": [{"id": "R06", "conf": 95, "why": "Black screen after the logo."}]}]}
   Every report id appears exactly once.
   title = a short English name of the problem, no period.
   confWhy = at most three short English sentences on why these reports belong together.
   conf = an integer from 0 to 100: how sure you are that this report belongs to this issue.
   Give 85 or more when the report states the same symptom and the same condition as the others.
   Give 60 to 84 when you are not sure: the report leaves out the key condition the others state (for example the others say "after relaunching" and this one does not), or its symptom has another explanation (for example a time zone difference).
   why = one short English sentence.
   Reports:
   ```
8. 问 agent 的次数要省，每一次都要等。第一次整理最多三次：读报告一次（所有报告和截图一起）、归组一次、定级一次。整理新报告最多四次：读一次、`attach` 一次；有并不进去的才再归组一次、定级一次。每种新语言译回复一次。`find-code` 一次，`look-ahead` 一次。
9. 真模型回的 JSON 不会每次都规矩，所以每个调 `ask_json` 的地方都要做三件事：提问里放一个完整的回答例子（键名和类型都写出来）；拿到以后先整理再用：该是数组的给了一个字符串就包成数组，该是整数的给了小数或字符串就转成整数并夹在范围里，缺的键用默认值，多的键丢掉；整理完还是用不了才算失败。测试里要有一条：喂一个「`confWhy` 是字符串、`conf` 是小数、少一个键」的假回答，结果仍然正确。
10. `attach(reports, issues)`：`reports` 是已经读过（有 `en`）的新报告，`issues` 是这款游戏已有的全部问题。问一次 agent（`ask_json`）。提问照抄下面这段，`Existing issues:` 后面接已有问题的 JSON（每项 `id`、`title`、各条报告的 `en`），再另起一行 `New reports:`，后面接新报告的 JSON（每项 `id`、`en`）：

   ```text
   New player bug reports came in. For each one, decide whether it describes the same problem as one of the existing issues. Reply with JSON only, shaped exactly like this example:
   {"reports": [{"id": "D1234", "issue": "I-2", "conf": 90, "why": "Black screen right after the logo."}, {"id": "D5678", "issue": null, "conf": 0, "why": "No existing issue is about guild chat."}]}
   Every new report id appears exactly once.
   issue = the id of the existing issue that is the same problem, or null when none fits.
   conf = an integer from 0 to 100: how sure you are that the report belongs to that issue. Give 85 or more when it states the same symptom and the same condition as that issue. Give 60 to 84 when you are not sure. When you would go below 60, use null for issue instead.
   why = one short English sentence.
   Existing issues:
   ```

   - agent 给的 `issue` 是某个已有问题的编号：把这条报告加到那个问题的 `reports` 末尾，填这条报告的 `issue`、`conf`、`why`；那个问题的 `conf` 重算成各条报告 `conf` 的平均数（四舍五入）。那个问题原来只有一条报告时，`confWhy` 改成只有一句，就是新报告的 `why`；别的字段都不动。
   - `issue` 是 `null`、是不认识的编号、或者 `conf` 低于 60：算并不进去。并不进去的报告一起交给 `group`，`group` 返回的新问题就是 `attach` 的返回值。一条并不进去的都没有就返回空数组，不调 `group`。

## 11. 测试

每个人只测自己的文件。必须有的几条：

- Xin：Sky Island 的 16 条报告跑完是 5 个问题，等级和该谁修与演示数据第三节一致，分数是 100、70、50、30、15；R14 的 `conf` 低于 85，其余每条不低于 85；Forest Rally 的 4 条跑完是 2 个问题，分数 65、10；另加一条不走替身的：把 `llm.ask_json` 顶替掉，对 Sky Island 的 16 条调 `read_reports`，传给它的 6 个图片路径每个都真的存在；再加三条不走替身、同样顶替 `llm.ask_json` 的：`group` 的提问里有 `Give 60 to 84`，假回答里 `conf` 给 `0.95` 时结果是 95；`grade` 的提问里有 `cannot play a match`；`factors` 每项第三个字符串以 `+` 开头。整理新报告（走替身）：Sky Island 跑完以后往 `gs.reports` 加一条 `text` 是 `Black screen right after the logo again`、`lang` 是空串的报告，再调 `run_all`：它并进启动黑屏那个问题（变成 6 条报告，`Reach` 那一项写 `6 players`），原来五个问题的编号、`state`、`route` 一个没变；再加一条 `text` 是 `ギルドチャットの名前が違う` 的再跑：这条报告的 `lang` 是 `JA`，新建了一个问题，编号 `I-6`，`state` 是 0。`llm`：选 `desktop` 时顶替 `subprocess.run`，检查命令行里有 `model_reasoning_effort=low`、最后一个参数不是 `-`；选 `api` 时顶替 `httpx.post`，检查请求体的形状和取答案的办法；替身下 `check()` 不抛异常。
- 黄晨禹：13 个示例文件里该有的那一行都在；`find_origin` 对启动黑屏找到 `startup.js`；从它举一反三正好找到 `battle.js` 和 `guild.js`，不包括 `shop.js` 和 `mailbox.js`；规则修复把三个文件都改对；修复失败时分支被删掉；`work_dir` 不存在时 `run_fix` 自己把仓库复制过去并建好 git，原文件夹一个字不变；`fix.diff` 里只有 `file`、`del`、`add` 三种行，没有 `@@`；用真模型那条路（顶替 `ask_json`）时，`battle.js` 那一处连到已有的战斗问题，不新建，`guild.js` 那一处带着 agent 给的 `title`，`new_issue` 拿它当标题；`run_fix` 走真 Codex 那条路时（顶替 `subprocess.run`），提问里有被修的每个文件的全文，命令行最后一个参数不是 `-`。
- 叶健钦：第 7 节每一种不该放行的情况都返回 400；`import` 点第二次，没有新消息时报告条数不变（第二轮写，那时 Xin 的 `pipeline` 已经是真的）；整理过以后再导入进来新报告（顶替 `discord.fetch_new`），返回时 `running` 是 1，整理完那条报告有 `issue`，原来问题的编号和 `state` 没变（第二轮写）；选 `api` 而没有 key 时返回 400；返回的状态里找不到 key 本身，`eta` 有八个键；`lang` 是 `JA`、`gs.replies` 里有 `JA` 时，草稿用的是那一句（第二轮写）；第三轮加一条从导入一路调到发出第 3 步回复的测试；每一轮都有一条：按 UTF-8 读 `app/static/app.js`，里面有 `收件箱` 和 `→ Person`，没有 `? Person`，没有连着两个问号后面跟引号或空格的地方（`??` 运算符两边是变量，不算）。
- 戈天成：两款游戏的报告条数和原文、每条属于哪个问题、8 张截图都在。

## 12. 加做：归组准不准（`scripts/accuracy.py`、`accuracy.bat`）

全部正常以后才做，Xin 写。别的轮次不读这一节。

1. 输入是一个文件夹，里面有 `reports.json` 和 `answers.json`，格式和 `data/sky/` 里那两个一样（演示数据第八节）。`reports.json` 是报告数组，每条用到 `id`、`lang`、`text`、`chan`，`mock_en` 和 `shot` 可以没有。`answers.json` 只用 `issues` 里每项的 `reports`（编号数组，人分好的同一个问题），别的键不看。没出现在 `answers.json` 里的报告算它自己单独一个问题。
2. `scripts/accuracy.py`，在仓库根目录这样跑：`.venv\Scripts\python -m scripts.accuracy {文件夹}`。它依次做：`state = store.load()`；`llm.set_agent(state.agent, state.api_key, state.api_model)`；打印一行 `Agent: mock`、`Agent: desktop` 或 `Agent: api`（`llm.is_mock()` 是真就是 `mock`，否则是 `state.agent`）；把 `reports.json` 读成 `Report` 列表；`extract.read_reports(reports)`；`issues = link.group(reports)`；照第 4 条算出七个数，放进 `state.accuracy`；`store.save(state)`；最后打印一行这七个数的 JSON。不带文件夹参数时不跑归组，只把 `state.accuracy` 设回 `None` 存盘，打印 `null`。
3. 里面有一个不碰存档、不问 agent 的函数 `score(issues, answers) -> dict`：`issues` 是 `link.group` 返回的列表，`answers` 是编号数组的列表（`answers.json` 里每个问题的 `reports`），返回那七个数的字典，键的顺序是 `reports`、`right`、`wrong`、`alone`、`confirmed`、`found`、`total`。
4. 七个数都是整数。先说「一对」：两条不同的报告，不分先后。
   - 答案里的对：`answers` 里同一个问题下的任意两条报告。
   - 产品归出来的对：`issues` 里同一个问题下的任意两条报告。两条的 `conf` 都不低于 85，叫「自己归的」；至少一条低于 85，叫「要问人的」（页面上是橙色，等人确认）。
   - `reports`：报告条数（`issues` 里所有报告的条数）。
   - `total`：答案里的对的个数。
   - `wrong`：自己归的对里，不在答案里的个数。
   - `right`：自己归的对里，在答案里的占百分之几；一对自己归的都没有时是 100。
   - `alone`：自己归的、又在答案里的对，占 `total` 的百分之几。
   - `found`：产品归出来的对（自己归的和要问人的都算）里，在答案里的个数。意思是人把要问的都答完以后一共找回多少对：答案里是同一个问题的，人点确认；不是的，人拆开。
   - `confirmed`：`found` 占 `total` 的百分之几。
   - 百分数都用 `round(100 * a / b)`；`total` 是 0 时 `alone` 和 `confirmed` 都是 0。
   - 例子：六条报告 `A1` 到 `A6`，答案是 `[["A1","A2","A3"],["A4","A5"]]`。产品归成三个问题：`A1`（`conf` 95）、`A2`（90）、`A3`（70）；`A4`（95）、`A6`（95）；`A5`（100）。结果是 `{"reports": 6, "right": 50, "wrong": 1, "alone": 25, "confirmed": 75, "found": 3, "total": 4}`。
5. `accuracy.bat`（仓库根目录，内容只用 ASCII 字符）：`cd /d %~dp0`；`set BR_MOCK=`；找 `CODEX_BIN` 的那几行和 `start.bat` 一字不差（第 1 节第 4 条）；`echo Codex: %CODEX_BIN%`；`.venv\Scripts\python -m scripts.accuracy %*`；最后 `pause`。用法：把装着那两个文件的文件夹拖到 `accuracy.bat` 上，就是测这个文件夹；直接双击（不带文件夹）就是把 `accuracy` 清掉。
6. 跑的时候服务器必须是关着的：服务器内存里那一份存档不知道这次改动，它下次存盘会把 `accuracy` 盖掉。跑完再双击 `start.bat`。
7. 测试 `tests/test_accuracy.py`（不问真 agent）：`score` 对第 4 条的例子算出一样的七个数；`answers` 是空数组时 `total`、`found`、`alone`、`confirmed` 都是 0，`right` 是 100；走替身拿 `data/sky` 跑一遍脚本的主函数，存档里的 `accuracy` 有七个键、`reports` 是 16、存档里别的字段不变；不带参数再跑一遍，`accuracy` 变回 `None`；`accuracy.bat` 里有 `scripts.accuracy` 和 `pause`，全是 ASCII。
