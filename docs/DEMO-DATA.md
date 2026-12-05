# 演示数据和示例游戏代码

当天放在仓库的 `docs/DEMO-DATA.md`。Codex 照这一页生成演示用的报告和两款示例游戏的代码。数字和原文都照抄，不多不少。

## 一、总数

| 项目 | 数量 |
|---|---|
| 游戏 | 2 款 |
| 报告 | **20 条** |
| 玩家报出来的问题 | **7 个** |
| 举一反三额外找到的问题 | **1 个** |
| 带截图的报告 | **8 条**（Sky Island 6 条，Forest Rally 2 条；其中 2 条只有截图没有字） |
| 示例游戏代码 | **13 个小文件**（9 加 4） |

两款游戏：

| 游戏 | 状态 | Discord 频道 | 报告 | 问题 | 代码 |
|---|---|---|---|---|---|
| Sky Island | 已上线 | `#sky-island-bugs` | 16 条 | 5 个，举一反三后变 6 个 | `demo_game/sky-island/`，9 个文件 |
| Forest Rally | 内测 | `#forest-rally-bugs` | 4 条 | 2 个 | `demo_game/forest-rally/`，4 个文件 |

台上只演 Sky Island。Forest Rally 用来证明「每款游戏各管各的」，切过去看一眼就行。

## 二、Sky Island 的 16 条报告

| 编号 | 语言 | 截图 | 属于 | 玩家原文 | 英文意思 |
|---|---|---|---|---|---|
| R01 | 泰 | 有 | 付费没到账 | จ่ายเงินซื้อเพชรแล้ว แต่เพชรไม่เข้าเลยค่ะ | Paid for gems but the gems never arrived. |
| R02 | 中 | | 付费没到账 | 充了 648，扣款成功，钻石没到账。 | Topped up, the charge succeeded, no gems. |
| R03 | 马来 | | 付费没到账 | Dah bayar tapi permata tak masuk. | Already paid but the gems did not come in. |
| R04 | 英 | | 付费没到账 | Charged twice for the gem pack and got nothing. | 同原文 |
| R05 | 泰 | 只有截图 | 付费没到账 | （没有字） | 截图内容：收据显示已付款，钻石余额没变，报错码 PAY-302 |
| R06 | 泰 | 有 | 启动黑屏 | พอโลโก้หายไป หน้าจอก็ดำค้าง เข้าเกมไม่ได้เลย | After the logo disappears the screen stays black. Cannot enter the game. |
| R07 | 马来 | | 启动黑屏 | Lepas logo hilang, skrin hitam sahaja. Dah cuba buka semula. | After the logo the screen is just black. Tried reopening. |
| R08 | 中 | | 启动黑屏 | 更新后打开游戏，过了 Logo 就一直黑屏。 | After the update, the game stays black once the logo is gone. |
| R09 | 英 | | 启动黑屏 | The logo fades out and I just get a black screen. | 同原文 |
| R10 | 泰 | 只有截图 | 启动黑屏 | （没有字） | 截图内容：黑屏，加载圈不动 |
| R11 | 中 | | 战斗黑屏 | 匹配成功后进战斗就黑屏，只能强退。 | After matching, the battle screen is black. Have to force quit. |
| R12 | 马来 | | 每日奖励重置 | Ganjaran harian reset balik bila buka semula game. | The daily reward resets when I reopen the game. |
| R13 | 英 | | 每日奖励重置 | Daily reward countdown starts over every time I relaunch. | 同原文 |
| R14 | 马来 | 有 | 每日奖励重置（拿不准） | Timer hadiah harian jadi 24 jam semula. | The daily gift timer goes back to 24 hours. |
| R15 | 泰 | 有 | 泰文设置被截断 | ตัวหนังสือในหน้าตั้งค่าโดนตัด อ่านไม่ครบ | Text on the settings page is cut off and cannot be read in full. |
| R16 | 泰 | | 泰文设置被截断 | เมนูตั้งค่าภาษาไทยตัวอักษรล้นกรอบ | In the Thai settings menu the letters overflow the box. |

R14 是故意放的「拿不准」：它也可能是时区问题。它仍然归在每日奖励这个问题里，但把握度要低于 85，页面上标成橙色，提醒人看一眼。

## 三、Sky Island 应该整理出的问题（答案表）

| 问题 | 报告 | 语言 | 等级 | 该谁修 | 说明 |
|---|---|---|---|---|---|
| Paid for gems but nothing arrived | R01–R05 | 泰、马来、中、英 | P0 | 人 | 涉及钱，不许进 Codex 修复，出交接单 |
| Game stays on a black screen after the logo | R06–R10 | 泰、马来、中、英 | P1 | Codex | 演示的主线。举一反三的起点 |
| Battle screen goes black when a match starts | R11 | 中 | P1 | Codex | 单条报告。主线举一反三时会连到它 |
| Daily reward timer resets after reopening the game | R12–R14 | 马来、英 | P2 | Codex | R14 拿不准 |
| Settings label is cut off in Thai | R15–R16 | 泰 | P3 | Codex | |
| Guild hall may go black on entry | 没有 | | P2 | Codex | **不是玩家报的**，只有对主线做了举一反三才出现 |

数一下：16 条报告里，4 个问题有重复报告（5、5、3、2 条），1 个问题只有 1 条。

## 四、Forest Rally 的 4 条报告

| 编号 | 语言 | 截图 | 属于 | 玩家原文 | 英文意思 |
|---|---|---|---|---|---|
| F01 | 英 | 有 | 桥掉下去 | My car drops straight through the wooden bridge on Canyon. | 同原文 |
| F02 | 马来 | | 桥掉下去 | Kereta jatuh tembus jambatan dalam trek Canyon. | The car falls through the bridge on the Canyon track. |
| F03 | 中 | | 桥掉下去 | 峡谷赛道那座木桥，车开上去直接掉下去了。 | On the Canyon track the car falls straight through the wooden bridge. |
| F04 | 泰 | 有 | 计时器挡住小地图 | ตัวจับเวลารอบทับกับแผนที่เล็ก มองไม่เห็นทาง | The lap timer sits on top of the minimap and hides the road. |

应该整理出 2 个问题：`Car falls through the bridge on the Canyon track`（P1，3 条）和 `Lap timer overlaps the minimap`（P3，1 条）。都交给 Codex，都没有同类位置。

## 五、示例游戏代码

每个文件 15 到 30 行，只要够让「找代码」和「举一反三」跑出下面的结果。

### `demo_game/sky-island/`（9 个文件）

| 文件 | 里面放什么 | 用来干什么 |
|---|---|---|
| `assets.js` | `assets.load(name)` 和 `showScene(name)` 两个函数 | 别的文件都调它 |
| `startup.js` | `afterLogo()` 里**先** `showScene("home")` **后** `assets.load("home")` | 启动黑屏的起点 |
| `battle.js` | `startMatch()` 里同样的先后顺序，场景名 `battle` | 同类位置，已有 1 条报告（R11） |
| `guild.js` | `openGuildHall()` 里同样的先后顺序，场景名 `guild` | 同类位置，还没人报 |
| `shop.js` | 顺序是对的：先 `await assets.load("shop")` 再 `showScene("shop")` | 举一反三**不应该**把它找出来 |
| `mailbox.js` | 顺序也是对的，场景名 `mailbox` | 同上 |
| `wallet.js` | `onPaid(order)` 里有一行 `await grantGems(order);`，在 `try/catch` 里捕获失败后只记错误码 `PAY-302` 并直接 `return false`（吞掉异常、不重试也不退款，注释写明 no retry or refund）。`grantGems` 从别的文件引入，不在这个文件里定义 | 付费没到账。只定位，不让 Codex 修 |
| `daily.js` | `onLaunch()` 里用了 `timer.start(DAY)`，应该是接着上次的倒计时 | 每日奖励重置 |
| `settings.css` | `.label` 这条规则分三行写：`height: 20px;` 一行，`overflow: hidden;` 一行 | 泰文被截断 |

`afterLogo()`、`startMatch()`、`openGuildHall()` 这三个函数的函数体只有这两行调用，没有别的语句；函数前面不写 `async`。文件里其余的行数用别的小函数凑。

举一反三从 `startup.js` 出发，应该正好找到 `battle.js` 和 `guild.js` 两处，不多不少。三处都勾上让 Codex 修，改动应该是 3 个文件，每个文件都把两行的顺序换过来并加上 `await`。

### `demo_game/forest-rally/`（4 个文件）

| 文件 | 里面放什么 |
|---|---|
| `main.js` | 载入赛道 |
| `canyon_track.js` | `addBridge("canyon", { mesh: "wood_bridge" });` 木桥只设了外观，没设碰撞体。桥掉下去的起点 |
| `desert_track.js` | `addBridge("desert", { mesh: "stone_bridge", collider: "box" });` 另一座桥，碰撞体设对了 |
| `hud.css` | `.lap-timer` 和 `.minimap` 两条规则的位置重叠 |

## 六、截图

一共 8 张（R01、R05、R06、R10、R14、R15、F01、F04），由脚本用 Pillow 画出来（深色游戏界面加几行字，720×405），不用真截图。R05 和 R10 两张只有图没有字，图里的内容照第二节表格里「截图内容」那一栏画，产品要能从图里读出来。

## 七、台上现场发的两条消息

这两条都不放进数据里，台上由队员用手机在 Discord 里真的发，产品实时收进来。

**1. 玩家在我们回复之后又回了一句。** 长按机器人的回复点「回复」，回在 R07 那位玩家的名下，建议回这句马来文：

> Masih sama selepas pasang semula. Telefon saya Android 12.

意思是：重装以后还是一样，我的手机是 Android 12。

**2. 整理完以后又进来一条新报告，而且是第五种语言。** 在 `#sky-island-bugs` 里直接发（不是回复），建议发这句日文：

> ロゴが消えたあと、画面が真っ黒のままでゲームに入れません。

意思是：Logo 消失以后画面一直是黑的，进不了游戏。点 `Import` 以后它应该自己并进启动黑屏那个问题，语言标成 `JA`，给这位玩家的回复草稿是日文，原来那些问题的编号和进度都不动。

这一条要接了真模型才并得准。替身模式下想试这一段，发英文的 `Black screen right after the logo again`。

## 八、文件怎么放

| 文件 | 内容 |
|---|---|
| `data/games.json` | 两项的数组，每项 `id`（`sky`、`forest`）、`name`、`stage`（`Live`、`Beta`）、`chan`、`repo`（`demo_game/sky-island`、`demo_game/forest-rally`） |
| `data/sky/reports.json`、`data/forest/reports.json` | 报告数组，顺序照上面的表。每条：`id`（`R01`…、`F01`…）、`lang`（`TH`、`MS`、`ZH`、`EN`）、`text`（玩家原文，只有截图的写空字符串）、`shot`（截图文件名如 `R01.png`，没有截图就不写这个键）、`chan`（这款游戏的频道名）、`mock_en`（表里的英文意思；「同原文」的就写原文；只有截图的写「截图内容」那句的英文） |
| `data/sky/answers.json`、`data/forest/answers.json` | 答案表，只给测试用：`issues` 数组，每项 `title`、`reports`（编号数组）、`pri`、`route`；Sky Island 另有 `look_ahead`：`from` 是 `startup.js`，`found` 是 `["battle.js","guild.js"]` |
| `data/sky/shots/`、`data/forest/shots/` | 截图，文件名是报告编号加 `.png` |
| `data/make_shots.py` | 画 8 张截图的脚本，重跑结果不变 |

只有截图的两条，`mock_en` 分别写：R05 `Receipt shows the payment went through, gem balance unchanged, error code PAY-302.`；R10 `Black screen after the logo, the loading spinner is not moving.`

## 九、做完怎么算对

1. Sky Island 导入后是 16 条，跑完是 5 个问题，等级和「该谁修」和第三节一致。
2. R14 的把握度低于 85，其余每条不低于 85。
3. 对启动黑屏做举一反三，多出第 6 个问题（公会大厅），「抢在玩家前面找到」从 0 变成 1。
4. 付费问题点不出 Codex 修复，只能出交接单。
5. Forest Rally 导入后是 4 条，跑完是 2 个问题。切换游戏后，两边的数字互不影响。
6. Sky Island 整理完以后（修到哪一步都行），在频道里发第七节那句日文，点 `Import`：收件箱变成 17 条，它并进启动黑屏那个问题（6 条报告），语言是 `JA`，草稿是日文；原来问题的编号、等级、进度一个没变，不用点 `Start over`。
