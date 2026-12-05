# 界面规格
当天放在仓库的 `docs/UI-SPEC.md`。它是网页长什么样、点了会怎样的唯一依据；服务器的接口和数据形状在 `docs/API-SPEC.md`（下面叫「后端规格」）。只照这一份做，不自己发挥；没写到的地方选最朴素的做法。界面上的英文、类名、组件名、变量名、数字都照抄，不改写。正文里只写英文的地方，中文在第 16 节附表；附表里没有的文字不要自己加。
## 1. 总原则
1. 三个文件：`app/static/index.html`、`styles.css`、`app.js`。不经构建，不写 JSX，没有 npm。
2. 一次只有一个蓝色主按钮（`Button type="primary"`）表示「下一步点这个」，其余是默认灰（`secondary`）或文字按钮（`type="text"`）。例外只有四处：顶栏 `Run all` 变蓝时，Inbox 清单里的 `Run all` 和 Issues 空状态的 `Run all` 也是蓝的（同一个动作）；Repository 页的 `Connect`；Replies 里每条草稿的小 `Send`。别处不许有第二个蓝按钮。
3. 整页只有一个竖向滚动条，在 `.page` 上，顶栏和左栏不动。例外：Inbox（跑过以后）、Issues、Replies、Summary 四页整页不滚，内容固定铺到大白板的底，长了在自己那一块里滚（第 4 节「铺满」），这样点开哪一页、哪个问题版面都一样；代码块、交接单、步骤条可以横向滚。
4. 界面默认英文，可切中文。所有文字走一个函数：`let lang="en"; const L=(en,zh)=>lang==="en"?en:zh;`。带变量的用模板字符串，如 ``L(`Codex is ${n}% sure`,`Codex 有 ${n}% 的把握`)``。切语言整页重画。`<html lang="en">` 不变，`<title>` 是 `Bug Rojak`。
5. 玩家原文（`reports[].text`、`followup.text`）照原样显示，不翻译不改写。服务器给的英文数据（`title`、`routeWhy`、`pattern`、`confWhy`、`why`、`en`、`factors`、`fix.summary`、代码行）也原样显示，页面不翻译。
6. 页面不存业务状态。问题的所有字段（第 12 节）都由服务器给；点按钮就是请服务器把状态改一格，然后重画。页面只记界面状态：当前页面、语言、每款游戏各自选中的问题 `sel`、等级分栏 `filter`、正在看的视图 `tab`、Replies 的 `rsel` 和 `rplayer`、Inbox 的渠道标签 `chan`、正在等什么（`busy`、`runT0`、`runKey`，见第 5 节「等待」）、Agent 页上点中的选项 `pick` 和两个输入框里的字。
7. 不加动画，不自己换颜色。颜色全用 Arco 自带变量（如 `rgb(var(--arcoblue-6))`、`var(--color-fill-2)`），写死的只有 `.thumb` 的两个色和第 3 节「玻璃」那一段列出的几个值。半透明、模糊、阴影只许用在「玻璃」那一段点到的地方。
8. 界面用 `htm` 写：``<${Tag} color="purple">…<//>``。下文写「用 `Tag`，`color="purple"`」就是这个意思。
## 2. 加载哪些文件
`index.html` 的 `<head>` 里一个 `<link>`，`<body>` 末尾五个 `<script>`，顺序固定；之后再引 `styles.css`、`app.js`；`<body>` 里只有 `<div id="root"></div>`。
```
<link rel="stylesheet" href="vendor/arco.css">
<script src="vendor/react.production.min.js"></script>
<script src="vendor/react-dom.production.min.js"></script>
<script src="vendor/arco.min.js"></script>
<script src="vendor/arco-icon.min.js"></script>
<script src="vendor/htm.umd.js"></script>
```
这六个文件已经放在 `app/static/vendor/` 里（Arco Design React 2.66.19、React 18.2.0、ReactDOM 18.2.0、htm 3.1.1），不要改它们，也不要从网上加载任何东西。全局变量：`React`、`ReactDOM`、`arco`（所有组件）、`arcoicon`（图标）、`htm`。`app.js` 开头：
- `const {Layout,Menu,Badge,Tag,Button,Tabs,Steps,Statistic,Progress,Checkbox,Input,Radio,Switch,Space,Table,Empty,Message,Select}=arco;` 和 `const html=htm.bind(React.createElement);`（所有界面都用它写）。
- 图标函数 `Ic(name)`：`arcoicon[name]` 存在就画 ``<${arcoicon[name]} style=${{fontSize:17}}/>``，不存在返回 null。
- 整页是一个 `App` 组件，`ReactDOM.createRoot(document.getElementById("root")).render(html`<${App}/>`)`。数据一变就整页重画（`React.useReducer(x=>x+1,0)` 的 force）。
- `app.js` 从第一行到最后一行都包在一个 `(() => { … })();` 里（上面这几行也写在里面），括号外面不留任何函数和变量；规格里说的「全局」指的是这个括号里面的最外层。原因：写在括号外面的名字会变成浏览器的全局名字，只要有一个和浏览器自带的撞名（如 `top`、`parent`、`self`、`location`、`history`），整个文件一行都不执行，页面一片空白，而后端测试照样全过。
## 3. 整体骨架
```
#root
└─ Layout.shell                      高 100%，必须写 hasSider
   ├─ Layout.Sider.sider             width=sideW（默认 224，可以拖），collapsedWidth=60
   │   ├─ div.brand
   │   └─ Menu                       两组八项
   └─ div.main                       竖向 flex，整页唯一的一张大白板
      ├─ div.sgrip                   左栏的拖动线，左栏收起时不画（第 4 节「拖动线」）
      ├─ div.top                     顶栏
      ├─ div.wait                    等待条，忙的时候才有（第 5 节「等待」）
      └─ div.page                    这里滚动；铺满的四页再加 .fill，不滚（第 4 节）
         └─ div.wrap                 当前页面
```
`Layout.Sider` 必须直接写在 `Layout` 的 `html` 模板里（`<${Layout} className="shell" hasSider><${Layout.Sider} …>…<//><div class="main">…</div><//>`），不要把 `Sider` 包进另一个组件再放进去，否则左栏会掉到页面上方。

全局先写一条：`*, *::before, *::after { box-sizing: border-box }`。这份规格里所有的宽、高、最大宽度，都是含内边距和边框的总尺寸。

按钮的说法：「蓝按钮」就是 `Button type="primary"`；「灰按钮」就是不写 `type` 的 `Button`；「小按钮」再加 `size="small"`；文字按钮是 `type="text"`。规格里写了蓝的就必须是蓝的。

粗体后面接文字时（如 `<b>…</b> Tick the ones…`），`</b>` 和后面的字之间留一个空格。

组件的说法：规格写了用哪个 Arco 组件（`Space`、`Tag`、`Table`、`Steps`……），就直接用那个组件和写明的属性，不要自己另写一个作用相同的小函数或 `div` 来代替。

`body`：`font:15px/1.65 "Segoe UI Variable Text","Segoe UI","Noto Sans Thai","Leelawadee UI","PingFang SC","Microsoft YaHei UI",system-ui,sans-serif`，字 `var(--color-text-1)`；`html,body,#root{height:100%;margin:0}`。`body` 的底是一张固定不动的淡彩底图，照抄：`background:radial-gradient(520px 420px at 0 0,rgba(var(--green-2),.5),transparent 70%),radial-gradient(520px 520px at 0 100%,rgba(var(--magenta-2),.45),transparent 70%),var(--color-fill-2);background-attachment:fixed`（浅灰底，左上一点绿、左下一点粉，都很淡）。这张底图从左栏和大白板的四周透出来：`#root`、`.shell` 不许有底色（`background:transparent`）；右边 `.main` 是一张实心的大白板（见下），`.top`、`.page` 不另写底色。

玻璃（左边透明、右边实心：半透明只有左栏一处，右边是一张实心的大白板；照抄，不加别的）：
- `:root` 上定义两个变量：`--glass:rgba(255,255,255,.55)`、`--glass-shadow:0 0 0 1px rgba(15,23,42,.05),0 10px 30px rgba(15,23,42,.06)`。
- 「玻璃条」= 底 `var(--glass)`，`backdrop-filter:blur(24px) saturate(1.6)`（同时写一份 `-webkit-backdrop-filter`）。只有左栏是玻璃条。
- 「大白板」整页只有一张，就是 `.main`：实心底 `var(--color-bg-2)`，不写 `backdrop-filter`，不画边框，`box-shadow:var(--glass-shadow)`，`border-radius:16px`，四周留边 `margin:10px 10px 10px 0`（左边贴着左栏）。大白板里面是平的：`.pane`、`.band`、`.plain` 都没有底色、没有阴影、没有圆角、没有外框，只用来分块，块和块之间靠留白和细线分开。整页只有一种东西是框：列表里的每个问题 `.it`（第 4 节）。别的地方不许再画框、套卡片。
- 配色（绿 + 粉，只有这两个主色）：绿是主色，粉表示「等你处理」。在 `body` 上把 Arco 的蓝整套换成绿，照抄：`--arcoblue-1:var(--green-1);--arcoblue-2:var(--green-2);--arcoblue-3:var(--green-3);--arcoblue-4:var(--green-5);--arcoblue-5:var(--green-6);--arcoblue-6:var(--green-7);--arcoblue-7:var(--green-8);--arcoblue-8:var(--green-9);--arcoblue-9:var(--green-10);--arcoblue-10:var(--green-10)`。这一条写在自己的 `styles.css` 里（它排在 `arco.css` 后面）。写完以后主按钮、链接、选中的标签页、步骤条、开关、单选框自己都变绿；本文别处写的 `--arcoblue-N` 和 `color="arcoblue"` 照写不改，画出来就是绿的。粉一律用 Arco 的 `--magenta-N` 和 `color="magenta"`。页面上不许再出现蓝色的按钮、链接、选中态。
- 圆角：在 `body` 上改 Arco 的三个变量 `--border-radius-small:8px;--border-radius-medium:10px;--border-radius-large:14px`。按钮、输入框、下拉框、标签跟着变圆，不另外给它们写圆角。
- 表格：`.arco-table-th{background:rgba(15,23,42,.03)}`，`.arco-table-td{background:transparent}`，`.arco-table-cell{word-break:break-word}`（Arco 默认会把英文单词从中间拆开，这一条改成整词换行）；滚动条全站用细的：`*{scrollbar-width:thin;scrollbar-color:rgba(15,23,42,.18) transparent}`，滚动条后面不许露出一块白底。

| 类名 | 样式 |
|---|---|
| `.shell` / `.sider` | `height:100%;flex-direction:row` / 玻璃条，`box-shadow:none`，不画右边框；再写 `--color-menu-light-bg:transparent`，这样 Arco 的 `Menu`、菜单项、分组标题自己都没有白底，整个左栏只有一层半透明 |
| `.sider` 里的菜单项 | `border-radius:10px`；悬停底 `rgba(15,23,42,.05)`；选中项底 `var(--color-bg-2)`（一块白；字和图标照 Arco 自己的绿）。选择器要写到盖得住 Arco 自带的底色为止（如 `.sider .arco-menu-light .arco-menu-item.arco-menu-selected`） |
| `.brand` | flex，居中对齐，`gap:10px`，`padding:18px 20px 10px`，`font-size:17px`，`font-weight:650`，不换行，`overflow:hidden` |
| `.mark` / `.mark i` | grid，`grid-template-columns:11px 11px`，`gap:3px`，`flex:none` / `11px×11px`，`border-radius:3px`，底 `var(--color-text-1)`；最后一个 `i` 底 `rgb(var(--arcoblue-6))` |
| `.mi` / `.g` | flex，居中对齐，`gap:10px`，`font-size:15px`；`.mi .g{flex:1}`；`.mi>.arco-icon{flex:none}`（不写的话左栏收起时图标会被挤没） / `flex:1;min-width:0` |
| `.main` | 大白板（上面「玻璃」那一段）：`flex:1`，竖向 flex，`min-width:0`，`min-height:0`，`position:relative`，`margin:10px 10px 10px 0`，`border-radius:16px`，实心底 `var(--color-bg-2)`，`box-shadow:var(--glass-shadow)`；不写 `height`（它在横排里自己撑满），不写 `overflow`（写了会把 `.sgrip` 切掉一半） |
| `.top` | `min-height:56px`（含内边距，一行放得下时顶栏总高正好 56px），不写底色（透出大白板的白），下边框 `1px solid var(--color-border-1)`，flex 可换行，居中对齐，`gap:8px 12px`，`padding:8px 24px` |
| `.wait` | flex，居中对齐，`gap:12px`，`padding:7px 24px`，实心底 `rgb(var(--arcoblue-1))`，下边框 `1px solid var(--color-border-1)`，`font-size:14px`，`flex:none` |
| `.page` / `.wrap` | `flex:1;min-height:0;overflow:auto;padding:22px 24px 40px` / `max-width:1500px;margin:0 auto` |
| `.h1` / `.sub` | `font-size:22px;font-weight:650;margin:0;line-height:1.3` / `color:var(--color-text-2);font-size:13.5px` |
| `.arco-table-th,.arco-table-td` / `.arco-tag` | `font-size:14.5px` / `font-size:12.5px` |

左栏：品牌 = `.mark`（四个 `<i>`，2×2，三深一蓝在右下）+ 文字 `Bug Rojak`。窗口宽度（`window.innerWidth`，监听 `resize`）小于 1180 时左栏收成 60：品牌只剩 `.mark`（这时 `.brand` 再加类名 `collapsed`，样式表里写 `.brand.collapsed{padding:18px 0 10px;justify-content:center}`），`Menu` 加 `collapse`，分组标题为空，每项只画图标（不画文字和徽标）。`Menu`：`selectedKeys=[当前页面名]`，`onClickMenuItem` 跳页（写 `location.hash`）。两个 `Menu.ItemGroup`，每项 `Menu.Item` 里是 `<div class="mi">图标 <span class="g">文字</span> 徽标</div>`。

| 组 | key | 文字 | 图标名 | 徽标的数（还有几件事等你） | 这一页「有内容」是指 |
|---|---|---|---|---|---|
| `Workspace` | `inbox` | `Inbox` | `IconEmail` | 还没整理的报告条数（没有 `issue` 的） | 已经有报告（`S.reports` 不空） |
| `Workspace` | `issues` | `Issues` | `IconBug` | 看得见的问题里 `state<5` 的个数 | 有看得见的问题 |
| `Workspace` | `replies` | `Replies` | `IconMessage` | 看得见的问题里 `state>=1` 且（有草稿待发或有没处理的新反馈）的个数 | Replies 的列表不空（第 9 节） |
| `Workspace` | `summary` | `Summary` | `IconDashboard` | 无 | |
| `Setup` | `games` | `Games` | `IconApps` | 无 | |
| `Setup` | `channels` | `Channels` | `IconLink` | 无 | |
| `Setup` | `agent` | `Agent` | `IconRobot` | 无 | |
| `Setup` | `repo` | `Repository` | `IconCode` | 无 | |

徽标只有一个意思：这一页还有几件事等你。三选一：数大于 0 → `Badge count=数字`，一律粉 `dotStyle={{background:"rgb(var(--magenta-6))"}}`；数是 0 而且这一页有内容 → 画一个绿勾 `Ic("IconCheck")`，外面包 `<span class="done">`（`.done{color:rgb(var(--green-6));display:inline-flex}`，左栏里的再加 `.mi .done{width:20px;justify-content:center}` 和 `.sider .arco-menu .arco-menu-item .done .arco-icon{margin-right:0;color:rgb(var(--green-6))}`（Arco 给菜单里的图标都加了 16px 右边距和自己的灰色，不盖掉的话绿勾会被挤成一个点、颜色也是灰的；盖掉以后正好和数字徽标对齐））；数是 0 而且没内容 → 什么都不画。左栏不许再出现灰色的数字，也不显示总数。「看得见的问题」= 已跑过 `Run all` 后 `S.issues` 里的问题；没跑过就是 0 个。导航里不许再加项。

顶栏从左到右：
1. 游戏下拉框 `Select`，`style={{width:200}}`，选项文字 `{游戏名} · {Live 或 Beta}`（如 `Sky Island · Live`）。选了别的就切游戏（第 6 节）。
2. 面包屑 `<span class="sub">/ {当前页面标题}</span>`，再放弹性空白 `<span class="g"/>`。
3. 连接状态 `Badge`：已选模型 `status="success"`，`Codex connected`；没选 `status="default"`，`No agent yet`。
4. `Import`：默认灰，可以反复点，每次只拉新来的消息；正在导入时 `loading`。
5. `Run all`：已导入且没跑过时 `type="primary"`，否则 `secondary`；正在整理时 `loading`（只转圈，文字不变）。
6. `Start over`：`type="text"`。
7. 语言切换 `Radio.Group`，`type="button"`，`size="small"`，选项 `EN`（值 `en`）、`中文`（值 `zh`）。

忙的时候顶栏哪些变灰，见第 5 节「等待」。

内容区：`.page` 里放 `.wrap`，里面画当前页面。页面名只有八个：`inbox`（默认）、`issues`、`replies`、`summary`、`games`、`channels`、`agent`、`repo`；不认识的按 `inbox` 画。
## 4. 通用零件
| 类名 | 样式 |
|---|---|
| `.band` | 一排数字，平的：flex 可换行，`margin:16px 0 14px`，上下各一条细线（`border-top` 和 `border-bottom` 都是 `1px solid var(--color-border-1)`），没有底色、外框、圆角；每格是 `.band` 的一个直接子 `<div>`，`Statistic` 放在这个 `<div>` 里面（不要把 `Statistic` 自己当格子）；每格（`.band>div`）`flex:1 1 170px;padding:12px 22px;border-left:1px solid var(--color-border-1)`，第一格（`.band>div:first-child`）`border-left:0;padding-left:2px`；格内 `.arco-statistic-title` 是 `13.5px`、`var(--color-text-2)` |
| `.pane` | `min-width:0`（只分块，不画底、不画框） |
| `.split` | grid，三个子元素：列表 `.pane`、`.grip`、详情 `.pane`。`grid-template-columns:var(--lw,330px) 14px minmax(0,1fr)`，`grid-template-rows:minmax(0,1fr)`，`gap:0`，`align-items:stretch`，`margin-top:6px`；两个 `.pane` 都是 `min-height:0;overflow:auto`；第一个 `.pane`（列表）加 `padding:0 6px 8px 0` |
| 拖动线 `.grip` / `.sgrip` | 两块东西中间的每一条竖分割线都能拖：鼠标一碰到线，指针就变成左右箭头（`col-resize`），线变绿，按住左右拖就改宽度。一共两条：`.grip` 在 `.split` 里列表和详情中间，改列表的宽；`.sgrip` 在左栏和右边中间，改左栏的宽。共用：`.grip,.sgrip{cursor:col-resize;touch-action:none}`；线画在 `::after` 上，平时就看得见：`background:var(--color-border-3);border-radius:2px;transition:background .15s`，鼠标移上去或正在拖（加类名 `on`）变 `rgb(var(--arcoblue-6))`；`body:has(.grip.on,.sgrip.on){user-select:none;cursor:col-resize}`。`.grip`：就是那 14px 的空隙，`position:relative;z-index:2`；`.grip::before{content:"";position:absolute;top:0;bottom:0;left:0;right:-6px}`（把能碰到的范围加宽到 20px，只往右加，不挡列表的滚动条）；`.grip::after{content:"";position:absolute;top:16px;bottom:16px;left:5px;width:4px}`。`.sgrip`：`.main` 的第一个子元素，`position:absolute;left:-6px;top:0;bottom:0;width:12px;z-index:30`；`.sgrip::after{content:"";position:absolute;top:0;bottom:0;left:5px;width:2px;background:transparent}`（平时不画；移上去或拖的时候才变绿）。做法（两条一样，只是数不同）：页面里两个变量 `listW`、`sideW`（数字或空），启动时读 `localStorage` 的 `br-list-w`、`br-side-w`。`onPointerDown`（只认鼠标左键）：`setPointerCapture`，加 `on`；`onPointerMove`（按着的时候）算出新宽度，写进变量，同时直接改 DOM，拖的时候不重画整页；`onPointerUp`：去掉 `on`，把变量存进 `localStorage`；`onLostPointerCapture` 也去掉 `on`；双击：变量清空、删掉 `localStorage` 那一项，回到默认宽。`.grip`：`.split` 上有 `listW` 就写 `style={{"--lw":listW+"px"}}`，没有就不写（默认 330px）；新宽 = 鼠标的 `clientX` − `.split` 左边 − 7，夹在 260 和「`.split` 的宽 − 434，且不超过 640」之间；拖的时候 `split.style.setProperty("--lw",宽+"px")`。Issues 和 Replies 共用这一个宽度。`.sgrip`：`Layout.Sider` 的 `width` 写 `sideW`，空就是 224；新宽 = 鼠标的 `clientX`，夹在 180 和 360 之间；拖的时候直接改左栏那个 `aside` 元素的 `style.width`（它是 `.main` 的前一个兄弟元素）；松手和双击以后重画一次。左栏收起（窗口宽不到 1180）时不画 `.sgrip`，`sideW` 留着不动。两个宽度刷新以后都还在 |
| 铺满 | `.page` 在这四种时候再加类名 `fill`（别的时候不加）：页面名是 `issues`、`replies`、`summary`；或者是 `inbox` 而且 Start here 清单不画（跑过了）。`.page.fill{overflow:hidden;display:flex;flex-direction:column;padding-bottom:24px}`；`.page.fill>.wrap{flex:1;min-height:0;width:100%;display:flex;flex-direction:column}`；`.wrap` 的子元素默认都 `flex:none`，只有 `.split` 和带 `.grow` 的 `.pane` 是 `flex:1;min-height:0`；`.grow{overflow:auto}`。哪一块加 `grow`：Inbox 的报告列表 `.pane`；Summary 里放表格的 `.pane`（下面那块 `.plain` 不加，照原样高度贴在底下）。Issues、Replies 没有 `.split` 时（空状态）不用管。效果：这一块的底边永远离大白板的底 24px，内容多少都不改变它的大小，长了在块里滚。窗口太矮（`@media (max-height:640px)`）时取消：`.page.fill{overflow:auto;display:block}`、`.page.fill>.wrap{display:block}`、`.split` 的两个 `.pane` 和 `.grow` 改回 `overflow:visible`，整页滚 |
| `.it` / `.it.on` | 列表项，整页唯一的框。做没做完用深浅分，不靠小字：没做完的是白底实框，做完的是灰底淡字（`.it.fin`，见下）。`margin:0 2px 10px`，`padding:13px 14px`，`border-radius:10px`，`cursor:pointer`，底 `var(--color-bg-2)`，边线 `1px solid var(--color-border-2)`，没有阴影；悬停只换边线色 `var(--color-border-4)` / 选中：边线色 `var(--color-text-1)`，再加 `box-shadow:inset 0 0 0 1px var(--color-text-1)`（合起来是一圈 2px 的黑边），底不变。框里 `.m` 那一行的标签一律透明底细边：`.pane .it .m .arco-tag{background:transparent;border:1px solid var(--color-border-2)}`（字的颜色照标签自己的）。选择器写成 `.pane .it…`，盖得住别的规则 |
| `.it .t` / `.it .m` | `font-weight:600;line-height:1.45`，flex，`gap:8px`，`align-items:flex-start` / flex 可换行，居中对齐，`gap:6px`，`margin-top:7px`，`font-size:13.5px`，`color:var(--color-text-2)` |
| `.grp` / `.grp.fin` | 列表里的分组标题：flex，居中对齐，`gap:8px`，`padding:12px 2px 8px`，`font-size:14px`，`font-weight:700`，`color:var(--color-text-1)`；字前面一个圆点 `.grp::before{content:"";width:10px;height:10px;border-radius:50%;background:rgb(var(--magenta-6))}` / 做完那一段的标题加 `fin`：字 `var(--color-text-3)`，圆点 `rgb(var(--green-3))` |
| `.it.fin` | 做完的列表项，整块变淡：底 `var(--color-fill-1)`，边线色 `transparent`；悬停边线色 `var(--color-border-3)`；`.t` 最前面放绿勾 `<span class="done">`（`Ic("IconCheck")`，`margin-top:4px;flex:none`），`.t` 改成 `font-weight:500;color:var(--color-text-3)`；里面的 `.arco-tag` 和 `.m` 都 `opacity:.6`。选中（`.it.fin.on`）：边线色 `var(--color-text-3)`，`box-shadow:inset 0 0 0 1px var(--color-text-3)` |
| `.dt` | `padding:10px 8px 0 14px`；里面 `h2`：`19px`，`650`，`margin:0`，flex，`gap:10px`，`align-items:flex-start`，`line-height:1.35` |
| `.steps` / `.body` | `overflow-x:auto;padding-bottom:4px`，`.steps>div{min-width:540px}` / `padding:18px 8px 24px 14px` |
| `.act` | 操作条：flex 可换行，居中对齐，`gap:12px 14px`，底 `var(--color-fill-2)`，`border-radius:12px`，`padding:13px 16px`，`margin-bottom:16px`；`.act>.g{flex:1 1 260px}`；`.act b{font-weight:650}` |
| `.act.you` `.ai` `.ok` | 底分别 `rgb(var(--magenta-1))`、`rgb(var(--purple-1))`、`rgb(var(--green-1))` |
| `.row` | `display:flex;gap:12px;padding:13px 2px`，下边线 `1px solid var(--color-border-1)`，最后一行没有 |
| `.thumb` | `52px×52px`，`border-radius:10px`，底 `#272e3b`，字 `#86909c`，`font-size:11px`，flex 居中，`flex:none`，文字 `IMG` |
| `.sec` | `font-size:16px;font-weight:650;margin:22px 0 6px` |
| `.codeb` | 边框 `1px solid var(--color-border-2)`，`border-radius:10px`，`overflow-x:auto`，`font:13px/1.75 Consolas,"Cascadia Mono",monospace`，`margin-top:8px`，底 `var(--color-bg-2)` |
| `.codeb div` | 每行 `display:grid;grid-template-columns:46px 1fr;white-space:pre;min-width:max-content`；第一个 `span`（行号列）`color:var(--color-text-3);text-align:right;padding-right:12px` |
| `.codeb .hit` / `.codeb.var .hit` | 起点命中色：底 `rgb(var(--red-1))` / 变体命中色：底 `rgb(var(--purple-1))` |
| `.codeb .add` `.del` `.file` | 底 `rgb(var(--green-1))` / `rgb(var(--red-1))` / `var(--color-fill-2)` 加字 `var(--color-text-2)`（文件名行） |
| `.loc` | flex 可换行，居中对齐，`gap:6px 10px`；`.loc code{font:600 14px Consolas,monospace}` |

- 代码块 `Code(lines, cls)`：`<div class="codeb {cls}">`，每个 `lines[k]` 画 `<div class="{k}"><span>{n}</span><span>{t}</span></div>`。`cls` 是 `var`（变体块）、`diff`（修复的 diff，无额外样式）或空；`k` 是 `hit`/`add`/`del`/`file`/空，`file` 行的 `n` 是空串。
- 优先级标签 `Pri(p)`：`Tag`，`color` P0 `red`、P1 `orangered`、P2 `gold`、P3 `gray`，`style={{fontWeight:650,flex:"none"}}`，文字 `P0`…`P3`。
- 语言标签 `Lg(l)`：`Tag`，`bordered`，`style={{flex:"none"}}`，文字就是报告的 `lang`：`TH`、`MS`、`ZH`、`EN`，或者别的语言代码（如 `JA`、`VI`），哪种语言都照画；`lang` 是空串（刚导入、还没读过的报告）时不画这个标签。一个问题的语言标签先按 `TH`、`MS`、`ZH`、`EN` 的顺序，再是别的语言按字母顺序，只列报告里有的。
- 去向标签 `Rt(i)`：去向是人（`route==="person"` 或 `manual` 真）用 `Tag`，`color="arcoblue"`，`→ Person`（中文 `→ 交给人`）；否则 `Tag`，`color="purple"`，`→ Codex`（中英文都是这个）。
- 状态徽标 `Badge`：`status` 和 `text` 见第 7 节表（八种）。
- 操作条 `Act(cls, 文字, 按钮)`：`<div class="act {cls}"><div class="g">文字</div>按钮</div>`。底色含义：默认灰＝说明或自动完成的；`you` 粉＝要你决定、要你动手；`ai` 紫＝Codex 的建议、Codex 在干、Codex 先找到的；`ok` 绿＝这一步做完了。两个按钮并排时包在 `Space wrap` 里。加粗的一句（`<b>…</b>`）后面还接着字时，中间必须有一个空格，而且和后面的字写在模板的同一行里（htm 会吃掉换行处的空白，写成两行空格就没了）。
- `NotYet()`：`Empty`，`description` 为 `Not yet. Finish the step before this one.`。所有空状态都是 `Empty` 加 `description`，不画别的。
## 5. 和服务器说话，从零开始
和服务器说话：
- 全局一个 `S`：服务器上次返回的完整状态，形状见后端规格第 3 节。当前游戏 `G` = `S.games` 里 `id` 等于 `S.cur` 的那项。渠道接了没有是 `G.discord`，仓库是 `G.code`，导入过是 `G.imported`，跑过是 `G.ran`，模型是 `S.agent`，报告总数是 `S.reports.length`，问题是 `S.issues`，整理进度是 `S.running`。
- `call(path, body, key)`：`fetch("/api"+path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body||{})})`。第三个参数说这一次在等什么（见下面「等待」），不写就是 `other`。返回 200：结果存成 `S`，重画，返回真。返回 4xx：`Message.error(detail)`，`S` 不变，返回假。页面打开时先 `GET /api/state`，拿到再画。
- 下文说的「请服务器……」「→ 某个状态」都是调后端规格第 4 节对应的接口，页面自己不改问题的字段；写着的成功提示只在返回真时弹。那一轮还没做的接口，按钮照画，点了自然报错。
- 轮询：`S.running` 不是 0，或者有问题带 `working` 时，每 2 秒 `GET /api/state` 一次并重画；停在 Replies 页时每 5 秒一次；别的时候不轮询。
- 轮询后发现 `S.error`、或者某个问题的 `error` 是新出现的：`Message.error` 显示它一次。
- 没跑过时 Inbox 按 `S.reports` 的顺序画；跑过以后按 `S.issues` 里每个问题的 `reports` 画，后面再接 `S.reports` 里还没有 `issue` 的那些（刚导入、还没整理的）。
- `fixedBy` 和 `followup.handled` 服务器只给英文；当前是中文时，页面按第 16 节附表换成中文再显示。

从零开始：
服务器给的初始值（渠道、仓库、是否已导入、是否已跑过每款游戏各一份；模型两款共用）：渠道没接；模型没选（`null`）；代码仓库没接；是否已导入 否；是否已跑过 否。（共五项。）此时 Inbox 有 Start here 清单，Issues 是空状态，左栏徽标全无，顶栏 `No agent yet`，`Import` 和 `Run all` 都是灰的。

Inbox 页：
- `.h1` `Inbox`；`.sub`（`margin-top:4px`）`Every report, from every channel, exactly as the player wrote it.`；没跑过时画 Start here 清单（跑过就不画）。
- 渠道标签：`Tabs`，`margin-top:12px`，`activeTab`=`chan`，六个 `Tabs.TabPane`：`All`、`Discord`（这两个的标题后面都加一个空格和报告条数，没导入时是 `All 0` 和 `Discord 0`）、`Telegram`、`App Store`、`Play Store`、`Beta group`（后四个 `disabled`，标题后带 `Tag size="small"` `Later`）。带 `Later` 的标题写法固定为：文字、一个空格、`Tag`，`Tag` 不加任何外边距。`Tabs` 和它下面的报告列表 `.pane` 之间不加额外间距。切标签不过滤任何东西。
- 报告列表 `<div class="pane grow">`（`padding:0 2px`；类名 `grow` 一直写着，没跑过时也写）。没报告：`.pane` 里放一个 `<div style="padding:26px">`，里面只有一个 `Empty`，渠道已接 `Connected. No reports imported yet.`，没接 `No channel connected, so no reports yet.`。有报告：按问题顺序、问题里按报告顺序，每条一个 `.row`（`align-items:center`）：语言标签、`.g` 玩家原文、`.sub`（`flex:none`）渠道名、然后这条报告整理过（有 `issue`）画 `Button size="small" type="text"`（文字是问题 id，点了去 Issues 选中它，视图设成 Reports，等级分栏设成 `All`），还没整理画 `Tag color="magenta"` `Not sorted yet`；有截图再画 `.thumb`（`40px×40px`）。

Start here 清单：`.pane`（`padding:6px 2px;margin:14px 0`），先 `.sec`（`margin-top:12px`）`Start here`，再五行 `.todo`（flex 可换行，居中对齐，`gap:10px 14px`，`padding:14px 4px`，下边线 `1px solid var(--color-border-1)`，最后一行没有）。每行：圆形序号 `.num`（`26px×26px`，圆，底 `var(--color-fill-3)`，flex 居中，`font-weight:650;font-size:13px;flex:none`）；`.g`（`flex:1 1 240px`，上 `font-weight:600` 标题，下 `.sub` 说明）；按钮。`.num.ok`：底 `rgb(var(--green-6))`，字白，内容 `✓`。`.num.now`：底 `rgb(var(--arcoblue-6))`，字白，内容数字。

| # | 标题 | 说明 | 按钮 | 点了 |
|---|---|---|---|---|
| 1 | `Connect a channel` | `Where player reports come from. Discord for now.` | `Connect` | 去 `channels` 页 |
| 2 | `Choose the agent` | `Who reads, sorts and fixes. Codex desktop or Codex API.` | `Choose` | 去 `agent` 页 |
| 3 | `Connect the game's code (optional)` | `Needed to find the line behind a bug, look ahead and fix.` | `Connect` | 去 `repo` 页 |
| 4 | `Import reports` | `Pull the waiting messages from the channel.` | `Import` | 导入（下面） |
| 5 | `Run all` | `The agent reads every report, sorts them into issues and grades them.` | `Run all` | 整理（下面） |

- 第 3 步可选，永远不会被高亮成「下一步」。「下一步」= 第 1、2、4、5 步里第一个没做完的：序号用 `.num.now`，按钮 `type="primary"`；其他没做完的按钮 `secondary`。
- 做完的步骤：序号 `.num.ok`，右边按钮换成 `Tag`，`color="green"`，`Done`。五步做完（跑过）后整张清单消失。第 5 步按钮在整理时 `loading`，文字按进度换成 `Reading…`、`Sorting…`、`Grading…`。
- 导入（顶栏 `Import` 和第 4 步）：渠道没接：`Message.warning` `Connect a channel first.`，跳去 `channels`，不导入。已接：请服务器导入（`key` 是 `import`）。成功后算这一次新进来几条：n = 导入后的 `S.reports.length` 减去导入前的。n 大于 0：`Message.success` `{n} new report{s} came in from Discord.`；n 是 0：`Message.info` `No new reports.`。还没跑过时跳去 `inbox`。已经跑过而且 n 大于 0 时，服务器自己接着整理这几条新报告（返回的 `S.running` 不是 0）：页面照常每 2 秒问一次，停在原来的页面不跳；整理完（`S.running` 回到 0）而且没有 `S.error` 时弹 `Message.success` `New reports sorted. {m} issues now.`（m 是看得见的问题个数；有 `S.error` 就只显示那句错误），`sel` 和 `rsel` 不清。新报告并进了哪个问题，那个问题在 Replies 里就多一个玩家和一条草稿。
- Run all（顶栏、第 5 步、Issues 空状态里的按钮是同一个动作）：没导入：`Message.warning` `There are no reports yet. Import first.`，停在原页。没选模型：`Message.warning` `Choose an agent first.`，跳去 `agent`（先判断导入，再判断模型）。都满足：请服务器开始，服务器分三段做（读、整理、定级），页面每 2 秒问一次现在第几段，在第 5 步按钮上显示三段文字（其他位置的按钮只转圈）。服务器说做完了：`Message.success` `{n} reports sorted into {m} issues.`（n 报告条数，m 看得见的问题个数），清空 `sel` 和 `rsel`，跳去 `issues`。已经跑过以后再点 `Run all`：还有没整理的报告（`S.reports` 里没有 `issue` 的）就请服务器整理，做完的提示和导入后那一句相同，不跳页；没有就只弹 `Message.info` `Everything is already sorted.`，不请服务器。
- Start over：请服务器把两款游戏都重置回初始值（含模型），页面切回 Sky Island，`chan` 设回 `all`，跳去 `inbox`。没有确认弹窗，语言不变。

等待（凡是要等服务器的地方都照这一段，各视图里不再重复写）：
- 页面记 `busy`：平时是 `null`。`call(path, body, key)` 发请求前设成 `{key, path, body, t0: Date.now()}` 并重画，请求回来以后（成功或失败）设回 `null` 并重画。
- 页面记 `runT0` 和 `runKey`：发现 `S.running` 从 0 变成不是 0 的那一刻（页面第一次拿到状态时它已经不是 0，也算这一刻），`runT0=Date.now()`；那一刻 `G.ran` 是真，`runKey` 是 `sort`（整理新报告），否则是 `run`（第一次整理）。
- 「忙」= `busy` 不是 `null`，或 `S.running` 不是 0，或有问题带 `working`。
- 忙的时候：凡是点了会请服务器做事的按钮、`Checkbox`、`Radio`、草稿的 `Input.TextArea`，加上顶栏的游戏下拉框和 `Start over`，一律 `disabled`，防止重复点。正在等的那一个按钮（它要发的地址和请求体与 `busy` 里记的 `path`、`body` 一样；只有这一个）不禁用，画成 `loading`（文字不变；各视图另写了文字的照各视图）。只跳页面、只改界面状态的照常能点：左栏、`Steps`、列表项、`Tabs`、语言切换、`Open replies`、`← Back to Start here`、`Copy`。
- 等待条 `.wait`：忙了满 1 秒才画，不忙就不画。一行三样：`Progress`（`percent`，`showText={false}`，`size="small"`，`style={{width:180,flex:"none"}}`）；`<b>{文字}… {已等}s</b>`；`.sub`：已等没超过 `eta` 时 `usually about {eta}s`，超过了 `taking longer than usual`。忙的时候开一个每秒一次的定时器重画，不忙就停掉。
- `percent` = `min(95, round(已等 / eta * 100))`。已等（整秒）、`eta`、文字怎么取看下表，从上往下第一条符合的算数。`S.eta` 是服务器给的（后端规格第 3 节）。

| 情况 | 已等 | `eta` | 文字 |
|---|---|---|---|
| 有问题带 `working` | 那个问题的 `working` | `S.eta.fix` | `Codex is fixing` |
| `S.running` 是 1、2、3 | 现在减 `runT0` | `S.eta[runKey]` | 依次 `Reading the reports`、`Sorting into issues`、`Grading` |
| `busy.key` 是 `import` | 现在减 `busy.t0` | `S.eta.import` | `Importing reports` |
| `busy.key` 是 `find-code` | 同上 | `S.eta["find-code"]` | `Looking for the line in the code` |
| `busy.key` 是 `look-ahead` | 同上 | `S.eta["look-ahead"]` | `Looking for the same mistake elsewhere` |
| `busy.key` 是 `send` | 同上 | `S.eta.send` | `Sending` |
| `busy.key` 是 `agent` | 同上 | `S.eta.agent` | `Checking the agent` |
| `busy.key` 是 `other` | 同上 | 2 | `Working` |

- 哪个请求带哪个 `key`：导入 `import`；`Find in code` `find-code`；`Look ahead` 和 `Look ahead anyway` `look-ahead`；`Send` 和 `Send all …` `send`；选模型 `agent`；其余都不写。`Run all` 和 `Run Codex fix` 的请求马上就回来，之后靠 `S.running` 和 `working` 算忙。
## 6. 多款游戏
| key | name | stage | chan | repo | files |
|---|---|---|---|---|---|
| `sky` | `Sky Island` | `Live` | `#sky-island-bugs` | `demo_game/sky-island` | 9 |
| `forest` | `Forest Rally` | `Beta` | `#forest-rally-bugs` | `demo_game/forest-rally` | 4 |
- 每款游戏各有自己的：渠道是否已接、仓库是否已接、是否已导入、是否已跑过、报告和问题、选中的问题 `sel`/`rsel`、等级分栏 `filter`。模型选择两款共用：一边选了，另一边也算选了。
- 切换（顶栏下拉框，或 Games 页的 `Open`）：换成另一款的数据；`tab` 清空；当前页面不变（`Open` 还会再跳去 `inbox`）。
- 忙的时候（第 5 节「等待」）不能切：顶栏下拉框和 Games 页的 `Open` 都是 `disabled`。
- Forest Rally 只有两个问题（`F-1`、`F-2`），字段形状和 Sky Island 一样。
## 7. 问题的状态机
`state` 只会按下面的方式变。

| state | 这时等什么 | 列表状态文字 | `Badge` status | 默认视图 | 进度条（完成的步 / 当前步） |
|---|---|---|---|---|---|
| 0 | 你确认归并 | `Confirm the merge` | `warning` | Reports | 无 / Reports |
| 1 | 找代码，或交给工程师 | `Ready for code` | `default` | Priority | Reports / Priority |
| 2 | 你决定举不举一反三 | `Look-ahead?` | `processing` | Code | Reports、Priority / Code |
| 3 | 点让 Codex 修 | `Ready for Codex` | `processing` | Look-ahead | 前三步 / Look-ahead |
| 4 | 你批准修复（人工路线：等工程师修好） | `Approve the fix` | `warning` | Fix | 前四步 / Fix |
| 5 | 完成 | `Fixed` | `success` | Fix | 五步全完成 / 无 |

另两种覆盖上面的文字：Codex 正在修且是选中的问题、`state` 3：`Codex working`，`processing`；去向是人且 `state` 4：`With an engineer`，`processing`；去向是人且 `state` 2：`Needs an engineer`，`warning`；`state` 1 且这款游戏没接仓库：`No code connected`，`warning`。默认视图 = `min(state,4)`。你点过 `Steps` 某一步（`tab`）就停在那一步，直到你选了别的问题、切了游戏、或状态变化（`tab` 清空）。去向是人 `person(i)` = `route==="person"` 或 `manual` 真。

| 操作 | 在哪、条件 | 结果 |
|---|---|---|
| `Confirm merge`（单条报告时按钮叫 `Continue`） | Reports，`state` 0 | → 1 |
| `Find in code` | Priority，`state` 1，仓库已接 | → 2 |
| `Hand off to an engineer` | Priority，`state` 1，没接仓库 | `route` 是 `codex` 时 `manual` 设真，→ 4 |
| `Connect a repository` | Priority，`state` 1，没接仓库 | 只跳去 `repo`，不改状态 |
| `Hand off to an engineer` | Code，`state` 2，去向是人 | → 4 |
| `Look ahead` / `Look ahead anyway` | Code，`state` 2 | `ahead`=`done`，→ 3，显示举一反三新找到的问题 |
| `Skip, fix this line only` / `Fix this line only` | Code，`state` 2 | `ahead`=`skipped`，→ 3 |
| 勾选同类位置 | Look-ahead，`state` 3 | 改该位置 `on` |
| `Run Codex fix · N places` | Look-ahead，`state` 3 | 等待，修完 → 4 |
| `Reject` | Fix，`state` 4，Codex 路线 | → 3，勾选保留 |
| `Approve fix` | Fix，`state` 4，Codex 路线 | → 5，一起修的同类问题也 → 5 |
| `Mark as fixed` | Fix，`state` 4，人工路线 | → 5，服务器把 `fixedBy` 写成 `A person` |

- 单条报告：Reports 只有蓝按钮 `Continue`，没有 `Not the same`。没接仓库：Priority 只有灰 `Hand off to an engineer` 和蓝 `Connect a repository`。去向是人（涉及钱，如 `I-1`）的问题到 Code（`state` 2）只能蓝 `Hand off to an engineer`。
- 举一反三：Codex 建议（`rec` 真）时按钮是灰 `Skip, fix this line only`、蓝 `Look ahead`；不建议时是灰 `Look ahead anyway`、蓝 `Fix this line only`。选了「做」：服务器返回后，`S.issues` 里比点之前多出来的每个问题，弹一条 `Message.info` `Look-ahead found a bug no player has reported: {id}.`。
- `N` = 起点（1）+ `ahead` 是 `done` 时同类位置里 `on` 真且对应问题 `state<5` 的个数；N 为 1 写 `place`，大于 1 写 `places`。点了之后按钮 `loading`，文字 `Codex working… {n}s`（n 是那个问题的 `working`）；Fix 视图显示 `Empty` `Codex working… {n}s`；列表徽标 `Codex working`；页面每 2 秒问一次服务器修完没有，修完 → 4，回到默认视图。等待时不能切游戏。
- `Approve fix`：本问题 `fixedBy` 写 `Codex`，`fixed` 记下被修位置。位置里除起点外的每个同类问题，若还没修好：也 → 5，`fixedBy` 写 `Codex, together with {本问题id}`（中文 `Codex，和 {本问题id}一起`），`ahead` 没有就设 `none`，`fixed` 设成它自己的起点。这些都由服务器做。
## 8. Issues 页
没有问题时：`.h1` `Issues`；`.pane`（`margin-top:14px;padding:30px`）里 `Empty`（已导入：`{n} reports are waiting. Run all to sort them into issues.`；没导入：`No issues yet. Start in the Inbox.`），下面居中（`text-align:center`）一个蓝按钮：已导入 `Run all`（整理时 `loading`），没导入 `Go to Inbox`（去 `inbox`）。

有问题时从上到下：`.h1` `Issues`；`.band` 四格 `Statistic`（`title`、`value`）；等级分栏；`.split`。

| 标题 | 数字 | 颜色 |
|---|---|---|
| `Reports received` | 所有报告条数 | 默认 |
| `Sorted into issues` | 看得见的问题个数 | 默认 |
| `Must be handled by a person` | 去向是人且 `state<5` 的个数 | `styleValue={{color:"rgb(var(--orangered-6))"}}` |
| `Found before any player reported it` | 有 `found` 的问题个数 | `styleValue={{color:"rgb(var(--purple-6))"}}` |

- 等级分栏：`Tabs`，`type="rounded"`，`activeTab`=`filter`，五个 `Tabs.TabPane`：`All`、`P0`、`P1`、`P2`、`P3`，标题 = 名字 + 空格 + 个数（`All` 是全部，其余是该等级的问题数，没有就是 0）。
- 左边列表分两段，没做完的在上，做完的在下：先 `.grp` `Open · {n}`，下面是当前分栏里 `state<5` 的问题；再 `.grp.fin` `Fixed · {n}`，下面是 `state` 5 的问题。两段里都按 `score` 从高到低排。哪一段一个也没有，就连它的 `.grp` 一起不画。
- 左边每项 `.it`（选中加 `.on`，点了选中并清空 `tab`）。`Open` 段的三行：`.t` = `Pri` + 标题 `<span>`；`.m` = 左 `<span class="g" style="display:flex;flex-wrap:wrap;gap:4px;align-items:center">`（有报告：`{n} report{s}` 加各语言标签；没报告：`Tag color="purple"` `No report yet · look-ahead`），右 `Rt`；`.m` = 状态徽标。`Fixed` 段的每项再加 `.fin`，只有两行：`.t` = 绿勾 + `Pri` + 标题；第一条 `.m` 同上；不画状态徽标那一行（分组标题已经说了）。
- 选中谁：`sel` 在当前分栏里就是它，不在就取列表里排在最上面的一项（先 `Open` 段，没有再 `Fixed` 段）；分栏里一项也没有时，左边放 `Empty`（`padding:24px`）`No issue at this level.`，右边显示全部问题的第一项。
- 详情：`.dt` 里 `h2`（`Pri` + 标题）；去向行 `.sub`（`margin:8px 0 16px`，flex 可换行，`gap:8px`，居中对齐）：`Rt` + `<span>`，内容是 `Handed to an engineer by you.`（去向是人且 `manual` 真时）或 `routeWhy`；`<div class="steps"><div>` 里的 `Steps`：`size="small"`，`current`=正在看的视图序号+1，`onChange` 把 `tab` 设成点的那步（可点击切换），五个 `Steps.Step`，`title` 依次 `Reports`、`Priority`、`Code`、`Look-ahead`、`Fix`；`status`：`state` 5 时全 `finish`，否则序号小于 `state` 的 `finish`、等于的 `process`、大于的 `wait`；正在看的那步加 `style={{fontWeight:650}}`。`.body` 里画当前视图。五步条和五个视图的位置从第一轮就排好，没做的视图先画 `NotYet()`。

**Reports 视图**（每条报告一个 `.row`）。顶上 `Act`：
- 没报告（举一反三新找到的问题）：`Act("ai")`，`<b>No player has reported this.</b> The look-ahead from {found} found it in the code first.`，无按钮。
- 一条报告：`state` 0 底 `you`，其余底 `ok`；`One report. Nothing to merge.`；`state` 0 时蓝 `Continue`。
- 多条：底同上。左边 flex（`gap:16px`，居中对齐）：把握度圆环 `Progress`，`type="circle"`，`size="small"`，`percent`=`conf`，`color` 为 `conf>=85` 时 `rgb(var(--green-6))`，否则 `rgb(var(--orange-6))`；右边 `<b>Codex is {conf}% sure these {n} reports are one issue.</b>` 和最多三条理由（`<ul style="margin:4px 0 0;padding-left:18px">`，每条 `confWhy` 一个 `<li>`）。按钮：`state` 0 时 `Space wrap` 里灰 `Not the same`、蓝 `Confirm merge`；之后 `Tag color="green"` `Merged by you`。`Not the same` 先放按钮，点了弹 `Message.info` `Splitting a group is not in this preview.`。
- 每条报告 `.row`：语言标签；`.g` 三行：原文、`.sub`（`font-size:14.5px`）`en`、`.sub` `Why it belongs here: {why}`；多条时再放 `Tag`（`flex:none`，`conf>=85` 用 `color="green"` 否则 `color="orange"`，文字 `{conf}%`）；有截图（`shot`）放 `.thumb`。单条不放百分比。

**Priority 视图**：
- 顶上：`state` 1 且仓库已接：`Act("")`，`<b>Graded automatically.</b> A repository is connected, so the agent can look for the line behind this bug.`，蓝 `Find in code`。`state` 1 且没接：`Act("you")`，`<b>No repository is connected.</b> The agent cannot look for the code. Connect one, or hand this issue to an engineer.`，`Space wrap` 里灰 `Hand off to an engineer`、蓝 `Connect a repository`。其他状态无操作条。
- `.sub`（`margin-bottom:10px`）：`Graded the way security teams grade a vulnerability: fixed rules, every point has a reason.`
- 一行 flex（可换行，居中对齐，`gap:18px`）：大号等级文字 `{pri}`（`font-size:42px`，`font-weight:650`，`line-height:1`，颜色 P0 `rgb(var(--red-6))`、P1 `rgb(var(--orangered-6))`、P2 `rgb(var(--gold-6))`、P3 `rgb(var(--gray-6))`）；`<div style="flex:1 1 240px;max-width:440px">`：`Progress`，`percent`=`score`，`color` 同等级色，`formatText` 显示 `{score} / 100`；下面 `.sub` `P3 0 · P2 25 · P1 50 · P0 80 or any money lost`（刻度）。
- `Table`：`style={{marginTop:14}}`，`size="small"`，`pagination={false}`，`border={false}`，`rowKey="0"`，数据是 `factors`（每行 `[规则, 看到了什么, 分数]`，列的 `dataIndex` 是 `"0"`、`"1"`、`"2"`）。三列：`Rule`（宽 130）、`What we saw`、`Points`（宽 80，右对齐）。
- `.sec` `Who should fix it`；下面 flex 可换行（`gap:10px`，居中对齐）：`Rt` + `<span>{routeWhy}</span>`。

**Code 视图**：
- 没到（没有 `code.origin`）：`state>=4` 时画 `Empty` `No repository connected, so no code was searched.`（没接仓库就交给了工程师）；否则 `NotYet()`。
- 顶上（只在 `state` 2）：去向是人：`Act("you")`，`<b>Money is involved.</b> This goes to an engineer, not to Codex. A hand-off note is ready.`，蓝 `Hand off to an engineer`。`rec` 真：`Act("ai")`，`<b>{IconRobot 图标} Codex recommends a look-ahead.</b> {pattern}`，灰 `Skip, fix this line only`、蓝 `Look ahead`。其他：`Act("ai")`，`<b>{IconRobot 图标} Codex does not recommend a look-ahead here.</b> {pattern}`，灰 `Look ahead anyway`、蓝 `Fix this line only`。
- 起点块 `.origin`（`border-left:3px solid rgb(var(--red-5));padding-left:16px`）：`.sec`（`margin-top:0`）`Where it breaks`；`.loc` = `<code>{file}:{line}</code>` + `.sub`（有报告 `{n} report{s} point here`，没有 `No player report yet`）；`Code(origin.lines)`（命中行红底）。

**Look-ahead 视图**：
- 没到：去向是人时（任何 `state`）`Empty` `Not used: this issue went to an engineer.`；否则 `state<3` 时 `NotYet()`。
- `run` 按钮（只在 `state` 3 有）：蓝，Codex 在修时 `loading`，文字 `Run Codex fix · {k} place{s}`，等待时 `Codex working… {n}s`（k 的算法见第 7 节）。
- 情况 A（`ahead` 不是 `done`，或没有同类位置）：`Act("")`，文字三选一：`ahead` 是 `skipped` → `You skipped the look-ahead. Codex will fix this one line.`；有 `found` → `This line was found by the look-ahead from {found}.`；否则 `The look-ahead found no other place with this pattern.`；右边 `run`。下面 `.origin`，里面 `.loc`（`<code>{file}:{line}</code>`）和 `Code(origin.lines)`。
- 情况 B（`ahead` 是 `done` 且有同类位置）：`Act`，`state` 3 时底 `ai`，否则默认灰，`<b>The same mistake in {n} more place{s}.</b> Tick the ones to fix together.`（n 是同类位置总数），右边 `run`；`.sub`（`margin-bottom:12px`）`Borrowed from security teams: once one bug is confirmed, hunt for its variants before the next player finds them.`；`.origin`（`.loc` = `<code>{file}:{line}</code>` + `.sub` `the confirmed bug`，再 `Code(origin.lines)`）；`.tree`（`border-left:3px solid rgb(var(--purple-4));padding-left:16px;margin:14px 0 0 22px`）。
- `.tree` 里每个同类位置一个 `.vr`（`margin-top:16px`，第一个 `0`）：`.loc` 里依次 `Checkbox`（`checked`=`on` 且没被修好；`disabled`=`state` 不是 3 或已修好）、`<code>{file}:{line}</code>`、标签；下面 `Code(lines,"var")`。标签三选一：对应问题已 `state` 5（本问题还没修好）→ `Tag color="green"` `Already fixed · {issue}`；`known` 大于 0 → `Tag` `Already reported · {known} player · {issue}`；否则 `Tag color="purple"`，`style={{fontWeight:600}}`，`Not reported yet · found before any player · {issue}`。

**Fix 视图**。Codex 路线：
- `state<4`：Codex 正在修时 `Empty` `Codex working… {n}s`，否则 `NotYet()`。
- `state` 4：`Act("you")`，`<b>Your decision.</b> Codex changed {n} file{s} on its own branch. Nothing ships until you approve.`（n=被修位置数），灰 `Reject`、蓝 `Approve fix`。
- `state` 5：`Act("ok")`，`<b>Fixed by {fixedBy}.</b>`（中文界面句末是 `。`）有报告时再接 ` The last reply is ready to send.`；有报告时灰 `Open replies`（`rsel` 设成它，去 `replies`）。
- 下面：`<div>{fix.summary}</div>`，被修位置多于 1 个时句末接 ` Same change in all {n} places.`；`Space wrap`（`margin:8px 0`）里每个被修文件一个 `Tag bordered`（文件名）；`.sub` `Branch {fix.branch} · a copy of the repository · no network`；`Code(fix.diff,"diff")`。被修位置：批准后是 `fixed`，批准前是起点加勾选的同类位置。

人工路线（去向是人）：
- `state<4`：`NotYet()`。`state` 4：`Act("you")`，`<b>With an engineer.</b> When the fix is live, mark it here and the players are told.`，蓝 `Mark as fixed`。`state` 5：`Act("ok")`，`<b>Fixed by an engineer.</b> The last reply is ready to send.`，灰 `Open replies`。
- 下面：`.sec`（`margin-top:0`）`Hand-off note`；`.note` 放交接单；`Button size="small"`（`margin-top:10px`）`Copy`：复制交接单到剪贴板，弹 `Message.success` `Copied`。`.note`：`white-space:pre-wrap`，边框 `1px solid var(--color-border-2)`，`border-radius:10px`，`padding:14px 16px`，`font:13.5px/1.7 Consolas,monospace`，`overflow-x:auto`。
- 交接单：原样显示服务器给的 `handoff`（英文，不翻译）。
## 9. Replies 页
- `.h1` `Replies`；`.sub`（`margin-top:4px`）`A player hears from us three times: we got it, we found the cause, it is fixed. Each time in their own language, and they can answer back.`
- 列表的问题 = 看得见、有报告、`state>=1` 的。一个也没有（含没跑过）时：`.pane`（`margin-top:14px;padding:30px`）里 `Empty` `Nothing to answer yet. Replies start when you confirm a merge in Issues.`。否则 `.split`（`margin-top:14px`），选中：`rsel` 在列表里就是它，否则列表里排在最上面的一个。
- 阶段 `stage`：`state` 5 → 3；否则 `state>=2` 且有 `code.origin` → 2；否则 1。和后端规格第 9 节的 `stage_of` 是同一条规则。草稿数 = 当前阶段还没发的玩家数（`sent["{玩家序号}-{阶段}"]` 不真）。
- 左边列表分两段，要你动手的在上：先 `.grp` `To send · {n}`，下面是有草稿待发或有没处理的新反馈的问题；再 `.grp.fin` `All sent · {n}`，下面是其余的。两段里都保持问题原来的先后（`score` 从高到低）。哪一段一个也没有，就连它的 `.grp` 一起不画。
- 左边每项 `.it`（选中加 `.on`；点了选中，`rplayer` 设成第一个带粉点的玩家的序号，没有就 `"0"`）。`To send` 段三行：`Pri` + 标题；`.m` `{n} player{s} · step {阶段} of 3: {阶段名}`（`Received`、`Cause found`、`Fixed`）；`.m` 标签：有新反馈 `Tag color="magenta"` `1 new feedback`；有草稿 `Tag color="magenta"` `{n} draft{s} to send`（两个可同时有）。`All sent` 段的每项再加 `.fin`，只有两行：绿勾 + `Pri` + 标题；`.m` 那一句同上；不画标签。
- 右边：`.dt`（`h2` = `Pri` + 标题）；一行（flex 可换行，居中对齐，`gap:12px 16px`，`margin:14px 0 4px`）：`<div class="steps" style="flex:1 1 420px"><div style="min-width:400px;max-width:520px">` 里 `Steps`，`size="small"`，三步 `Received`、`Cause found`、`Fixed`，`current` = 有草稿待发时 `stage`，都发完时 `stage+1`；有草稿时右边蓝 `Send all {n} draft{s}`：把当前阶段所有玩家的草稿标成已发，弹 `Message.success` `Sent, each in the player's own language.`。
- 每个玩家一个 `Tabs` 标签（`activeTab`=`rplayer`）。这排 `Tabs` 写在 `.dt` 里面，紧跟在步骤那一行后面，是 `.dt` 的最后一个子元素；不要放进 `.body`（放进去它会跟着气泡一起滚走，位置也差几像素）。`Tabs.TabPane` 不放内容，只用标题。标题 `{语言} · Player {序号}`（序号从 1 数），该玩家有没处理的新反馈、或者当前阶段的草稿还没发给他时，标题后加粉点 `Badge dot count={1}`（Arco 的 `dot` 要 `count` 大于 0 才画，不写 `count` 就什么都没有），`dotStyle={{background:"rgb(var(--magenta-6))"}}`；都处理完的玩家不加。`.body`（`padding-top:4px`）里画当前玩家的气泡：

| 气泡 | 样式 / 内容 |
|---|---|
| 玩家原话 | `.msg`。`.hd`：`Player {序号} · Discord {渠道名}`（占满）+ 语言标签；原文；`.sub` `en` |
| 我们已发的 | `.msg.us`。`.hd`：`{阶段号}. {阶段名}`（占满）+ `Tag color="green"` `Sent`；文字；`.sub`（`margin-top:4px`）`In English: {英文版}` |
| 我们的草稿 | `.msg.us`。`.hd`：阶段 + `Tag color="magenta"` `Draft`；`Input.TextArea`（`autoSize`，`fontSize:15`）装模板，可改；`.sub` `In English: …`；右下（`text-align:right;margin-top:8px`）`Button size="small" type="primary"` `Send`（只发这条） |
| 还没到 | `.msg.us`，`opacity:.5`；`.hd`：阶段 + 右边 `Not yet`；无正文 |
| 被跳过 | 不画气泡。这个玩家只要有被跳过的阶段（一个或两个都一样），就在他的第一个 `.msg.us` 气泡上面画一行 `<div class="sub skip">`（`text-align:right;font-size:13px;margin:10px 2px 0`），文字 `Earlier steps were skipped: a later message replaced them.`，只画这一行 |

- 气泡样式：`.msg{max-width:min(92%,640px);margin:10px 0;padding:11px 15px;border-radius:16px;background:var(--color-fill-2)}`；`.msg.us{margin-left:auto;background:rgb(var(--arcoblue-1))}`；`.msg.new{box-shadow:0 0 0 2px rgb(var(--magenta-5))}`；`.msg .hd{display:flex;gap:8px;align-items:center;font-size:13.5px;color:var(--color-text-2);margin-bottom:4px}`。
- 阶段 1、2、3 依次排出。阶段号大于 `stage`：还没到；小于 `stage` 且没发过：被跳过；小于 `stage` 且发过：已发；等于 `stage`：发过是已发，没发是草稿。所以只起草最新一步，更早没发的永远是「被跳过」。
- 三个阶段出现的条件：阶段 1 要 `state>=1`；阶段 2 要 `state>=2` 且有 `code.origin`；阶段 3 要 `state` 5。草稿内容 = `S.replies` 里这一步、这个玩家语言的那句，`S.replies` 里没有这种语言就用 `EN` 那句；你改过的存在 `text["{玩家序号}-{阶段}"]`，页面用改过的；`In English:` 永远是模板英文版。
- 玩家新反馈 `followup`：玩家序号是 `followup.who`，且我们已给这个玩家发过阶段 1，才出现，位置在阶段 1 气泡正下方。`.msg`，没处理加 `.new`；`.hd`：`Player {序号} · answered us`（占满）+ 标签；`followup.text`；`.sub` `followup.en`。没处理：`Tag color="magenta"` `New feedback`，下面 `Space wrap`（`margin-top:8px`）里蓝小按钮 `Add to this issue`（`Button type="primary" size="small"`）、灰小按钮 `It is a new report`（`Button size="small"`）。点了：标签变 `Tag color="green"`，文字是处理结果（`Added to this issue` 或 `Made a new report`，存进 `followup.handled`），按钮消失。
- 三个阶段四种固定语言的回复原文（`S1`、`S2`、`S3`，键 `TH`、`MS`、`ZH`、`EN`）。别的语言的三句由服务器让 agent 译好，放在 `S.replies` 里同样的位置（如 `S.replies.S1.JA`），页面照用，不自己翻译：
```
S1 TH: ได้รับรายงานของคุณแล้วค่ะ ทีมงานกำลังตรวจสอบ
S1 MS: Kami telah menerima laporan anda. Pasukan kami sedang menyemak.
S1 ZH: 已收到你的反馈，我们正在排查。
S1 EN: We got your report. The team is looking into it.
S2 TH: เราพบสาเหตุของปัญหาแล้วค่ะ กำลังแก้ไขอยู่
S2 MS: Kami telah menemui punca masalah ini dan sedang membaikinya.
S2 ZH: 已经找到原因，正在修复。
S2 EN: We found the cause. A fix is on the way.
S3 TH: ขอบคุณที่แจ้งปัญหานะคะ เราแก้ไขแล้วในเวอร์ชัน 1.4.2
S3 MS: Terima kasih kerana melaporkan. Masalah ini telah dibaiki dalam versi 1.4.2.
S3 ZH: 谢谢你的反馈，这个问题已在 1.4.2 版本修复。
S3 EN: Thanks for the report. This is fixed in version 1.4.2.
```
## 10. Summary、Games、Channels、Agent、Repository
五页都是：`.h1` 标题；`.sub`（`margin-top:4px`）说明；`.pane`（`padding:4px 20px;margin-top:14px`）里若干行 `Line(名称, 小字, 行尾)`（Summary 除外）。`Line` = `.row`（居中对齐，可换行）：`.g`（`flex:1 1 260px`）里名称（`font-weight:600`）和 `.sub` 小字，然后行尾；行尾是「未做」的画 `Tag` `After the hackathon`，整行 `opacity:.55`。`OK(文字)` = `Badge status="success"`，文字默认 `Connected`。Games、Channels、Agent、Repository 四页在没跑过时，`.pane` 下面放 `<div style="margin-top:14px">` 里灰 `Button` `← Back to Start here`（去 `inbox`）。
- **Games**：说明 `Each game has its own channel, its own code and its own issues. Switch games at the top left.`。每款游戏一行：名称的写法固定为 `{name}`、一个空格、`Tag`（`Live` 用 `color="green"`，`Beta` 用 `color="gray"`；不用 `Space` 包，`Tag` 不加外边距）；小字 `{渠道} · {仓库} · {问题数}`：渠道已接 `Discord {chan}`，没接 `No channel yet`；仓库已接 `{repo}`，没接 `No code connected`；问题数跑过 `{n} issues`（n 是看得见的问题数，不处理单复数），没跑过 `not run yet`；行尾：当前游戏 `Tag color="arcoblue"` `Open now`，另一款灰 `Open`（切到这款并跳去 `inbox`）。最后一行 `Add a game`，小字 `Name it, say whether it is live or in beta, then connect its channel and its code.`，行尾灰 `Add`：这一步还没做，先放按钮，点了弹 `Message.info` `Adding a third game is not in this preview.`。
- **Channels**：说明 `Where reports come in, and where replies go back.`。行 `Discord`：小字 已接 `Bug Rojak Bot · {chan}`，没接 `Add the bot to your server and pick the bug channels.`；行尾 已接 `OK()`，没接蓝 `Connect`（请服务器接上，弹 `Message.success` `Discord connected.`）。再四行「未做」：`Telegram`（`Group chats`）、`App Store / Play Store`（`Store reviews`）、`Beta tester group`（`Chat export`）、`Email`（`Support inbox`）。
- **Agent**：说明 `Every report is read, sorted, located and fixed by an agent. Choose which one does the work.`。整个 `.pane` 里一个 `Radio.Group`（`style={{display:"block"}}`，值是 `pick`；`pick` 还没点过时就是当前模型 `S.agent`）。行 `Codex desktop`（名称位置放 `Radio`，值 `desktop`）：小字 `Uses the Codex app signed in on this computer. No key needed.`，行尾 `S.agent` 是 `desktop` 时 `OK("Signed in")`，否则空。点这个 `Radio`：`pick` 设成 `desktop`，马上请服务器选 `desktop`（`key` 是 `agent`），成功弹 `Message.success` `Agent chosen.`。行 `Codex API`（`Radio`，值 `api`）：小字 `Uses the official API with your key. Faster when there are many reports.`，行尾 `Space wrap` 里三样：`Input.Password`（`style={{width:220}}`；`placeholder` 平时是 `sk-…`，服务器已经存着 key（`S.api.key` 是真）时是 `Key saved`）、`Input`（`placeholder="model"`，`style={{width:150}}`，初始值 `S.api.model`）、小按钮 `Use this key`；`S.agent` 是 `api` 时后面再放 `OK()`。点这个 `Radio` 只把 `pick` 设成 `api`，不请服务器；`pick` 不是 `api` 时这三样都 `disabled`。点 `Use this key`：请服务器选 `api`（`key` 是 `agent`），请求体带 `agent`、`model`，key 输入框不空时再带 `key`；成功弹 `Message.success` `Agent chosen.`；失败时照常用 `Message.error` 显示服务器给的原因，`pick` 不变。两个输入框里的字页面自己记着，重画不丢。行 `Other agents`（`More choices later`）：「未做」。
- **Repository**：说明 `Optional. Connect the game's code and the agent can find the line behind a bug, look ahead, and fix it.`。第一行：名称是当前游戏的仓库路径；小字 已接 `{files} files indexed · read-only`，没接 `A folder on this computer or a GitHub repository. Read-only.`；行尾 已接 `OK()`，没接蓝 `Connect`（弹 `Message.success` `Repository connected.`）。已接时多三行：`Find in code`（`Let the agent search this repository for the line behind a confirmed issue`，行尾 `Switch` `defaultChecked`）；`Recommend a look-ahead`（`The agent suggests it; a person decides each time`，`Switch` `defaultChecked`）；`Codex fixes`（`On its own branch, in a copy of the repository, without network. Nothing is merged until a person approves.`，`Tag color="purple"` `Codex`）。两个 `Switch` 先只放着，不影响任何流程。
- **Summary**（`.sub`：`What has been dealt with so far, and how far the product can be trusted.`）：`.band` 五格：`Reports received`（所有报告条数）、`Issues`（看得见的问题数）、`Fixed`（`state` 5 的个数，`styleValue` 色 `rgb(var(--green-6))`）、`Players told it is fixed`（已处理的问题里已发阶段 3 的报告条数之和）、`Bugs found before any player`（有 `found` 的个数，色 `rgb(var(--purple-6))`）。再 `.sec`（`margin-top:8px`）`Dealt with`，下面一个 `<div class="pane grow">`（`padding:6px 0`；`grow` 让它铺到大白板的底，见第 4 节「铺满」，必须写）里放 `Table`：`size="small"`（必须写，行才是矮的）、`pagination={false}`，`rowKey="id"`，`scroll={{x:760}}`，数据是 `state` 5 的问题，空时 `noDataElement` 放 `Empty` `Nothing has been fixed yet.`。五列：`Issue`（`Space`，只写 `<Space>`，不加 `wrap`，加了每行会高出 8px：`Pri` + 标题，标题用 Arco 的 `Link` 组件（`arco.Link`，不写 `href`，蓝字、没有下划线），点了去 Issues 选中它，`tab` 清空，分栏设 `All`）；`Reports`（宽 90，报告条数，没有 `—`）；`Fixed by`（宽 210，`fixedBy`，没有 `—`）；`How it was found`（宽 190，有 `found`：`Tag color="purple"` `Look-ahead from {found}`，否则 `Player reports`）；`Players told`（宽 120，有报告：`{已发阶段 3 的条数} / {报告条数}`，否则 `—`）。
- Summary 下半：`.plain`（`padding-top:6px;margin-top:14px`，上边一条细线 `border-top:1px solid var(--color-border-1)`，没有底色和外框）（这一整块只在服务器给了 `accuracy` 时才画，`accuracy` 是 `null` 就不画；三条的数依次用 `accuracy` 的 `right`、`alone`、`confirmed`；第一条小字是 `{wrong} wrong merges`，第三条小字是 `{found} of {total} matching pairs`，说明里的 55 用 `reports`；下面写的 100、33、85 是演示时的样子）里 `.sec` `Can you trust the grouping?`；`.sub` `Tested on 55 real bug reports from an open-source game that people had already sorted by hand.`；三条固定的 `.bar3`（`display:grid;grid-template-columns:minmax(200px,300px) 1fr 56px;gap:14px;align-items:center;padding:9px 0`）。每条：左 `<div>`（上一句问题，下 `.sub` 小字）；中 `Progress`（`percent`，`color`，`showText={false}`）；右 `<b style="text-align:right">{数}%</b>`：

| 问题 | 小字 | 数 | 颜色 |
|---|---|---|---|
| `When it groups reports by itself, how often is it right?` | `0 wrong merges` | 100 | `rgb(var(--green-6))` |
| `How much does it find without help?` | `It asks a person about the rest instead of guessing` | 33 | `rgb(var(--arcoblue-6))` |
| `And after a person answers its questions?` | `33 of 39 matching pairs` | 85 | `rgb(var(--green-6))` |
## 11. 窗口变窄和缩放
- 宽度小于 1180（JS）：左栏收成 60 宽只剩图标，`.sgrip` 不画（第 3 节）。宽度不超过 980（`@media (max-width:980px)`）：「铺满」取消（写法同第 4 节窗口太矮那一条），`.split` 变单列（`grid-template-columns:minmax(0,1fr);grid-template-rows:none;gap:14px`），`.grip` 不显示（`display:none`），列表 `.pane` 改 `max-height:300px;overflow:auto`；`.page` 内边距 `16px 14px 32px`；`.top` 内边距 `8px 14px`；`.bar3` 变 `grid-template-columns:1fr 56px`，其第一个子元素 `grid-column:1/-1`；`.tree` 的 `margin-left:6px`。
- 手机（`@media (max-width:640px)`，照抄）：左栏变成屏幕底部的一条图标导航，大白板占满上面。这一段只写样式，JS 不为手机另写分支（1180 以下左栏本来就是收起的，只有图标）。
  - 导航：`.shell{flex-direction:column-reverse}`；`.sider{width:100% !important;height:56px;flex:none}`；`.brand,.sider .arco-menu-group-title{display:none}`；`.sider .arco-menu{width:100%}`；`.sider .arco-menu-inner{display:flex;padding:6px 8px;overflow:hidden}`；`.sider .arco-menu-group{display:contents}`；`.sider .arco-menu .arco-menu-item .arco-icon{margin-right:0}`；`.sider .arco-menu-light .arco-menu-item{flex:1;min-width:0;height:44px;margin:0;padding:0;display:flex;align-items:center;justify-content:center}`；`.main{margin:0;border-radius:0 0 16px 16px}`。
  - 顶栏排成两行（第一行游戏下拉框和语言切换，第二行连接状态和三个按钮），面包屑不画：`.top{padding:8px 12px;gap:6px}`；`.top>.sub,.top>.g{display:none}`；`.top>.arco-select{flex:1 1 150px;min-width:0;width:auto !important}`；`.top>.arco-radio-group{order:1}`；`.top>.arco-badge{order:2;flex:1 1 auto}`；`.top>.arco-btn{order:3;padding:0 8px}`。
  - 内容：`.page,.page.fill{padding:14px 12px 28px}`；`.band` 每行两格：`.band>div{flex:1 1 40%;padding:10px 12px}`、`.band>div:nth-child(odd){border-left:0;padding-left:2px}`、`.band>div:nth-child(n+3){border-top:1px solid var(--color-border-1)}`；`.split>.pane:first-child{padding-right:0}`；Inbox 每行不画渠道名：`.pane>.row>.sub{display:none}`；`.dt{padding:10px 0 0}`；`.body{padding:16px 0 20px}`。
- 这三段 `@media` 写在 `styles.css` 的最后，顺序固定：先「窗口太矮或宽度不超过 980 时取消铺满」，再 980 那一段，最后 640 那一段。别的样式都写在它们前面，否则会把它们盖掉。
- 自动换行：顶栏、`.band` 格子、`.act`、`.todo`、`.loc`、`.it .m`、`Space wrap`、Replies 步骤行。横向滚动：`.codeb`、`.note`、`.steps`（Issues 里最小 540，Replies 里最小 400、最大 520）、Summary 表格（`scroll.x` 760）。内容最宽 1500（`.wrap`），更宽就居中。
## 12. 页面需要服务器给的字段
一个问题对象：

| 字段 | 类型 | 含义 |
|---|---|---|
| `id` | 字符串 | 如 `I-1`、`F-1` |
| `pri` / `score` | `"P0"`…`"P3"` / 数字 0–100 | 优先级 / 分数（P3 从 0，P2 从 25，P1 从 50，P0 从 80 或涉及钱） |
| `title` | 字符串 | 标题（英文） |
| `route` / `routeWhy` | `"person"`/`"codex"` / 字符串 | 去向 / 去向理由 |
| `conf` / `confWhy` | 数字 / 字符串数组 | 归并把握 %（单条报告 100，没报告 0）/ 把握的理由（多条报告时最多三条） |
| `rec` / `pattern` | 真、假或没有 / 字符串 | Codex 是否建议举一反三 / 举一反三的理由句 |
| `state` | 0–5 | 状态（第 7 节） |
| `ahead` | `"done"`/`"skipped"`/`"none"`/没有 | 举一反三的结果 |
| `found` | 问题 id 或没有 | 是从哪个问题举一反三找到的 |
| `working` / `error` / `handoff` | 数字 / 字符串 / 字符串，都可能没有 | Codex 正在修时已等的秒数 / 上次修复失败的原因 / 交接单全文 |
| `manual` | 真或没有 | 你手动交给了工程师 |
| `fixedBy` | 字符串或没有 | 谁修的，页面原样显示：`Codex`、`Codex, together with I-2`、`A person`（中文 `人`、`Codex，和 I-2一起`） |
| `fixed` | 数组或没有 | 批准修复时记下的被修位置，类型 `list[CodeSpot]`，每项 `{file,line,lines}`：第一项是起点，后面是勾选的 variant。只修一处时也是一项的数组 |
| `reports` | 数组 | 每条：`lang`（语言代码，两个大写字母，如 `TH`、`MS`、`ZH`、`EN`、`JA`，哪种语言都可能有）、`text`（玩家原文，纯截图写 `(screenshot only)`）、`en`（英文意思）、`why`（为什么归在这里）、`conf`（这条的把握 %）、`shot`（有截图时是文件名，没有截图就没有这个键，页面只看有没有）、`id`（如 `R06`）、`chan`（如 `#sky-island-bugs`） |
| `factors` | 数组 | 每项三个字符串 `[规则, 看到了什么, 分数]`，如 `["Money","Players lost money","+60"]` |
| `code.origin` | 对象，没找代码之前没有 | `{file, line, lines}`：文件名、行号、代码行数组。`code` 本身永远有 |
| `code.variants` | 数组 | 同类位置，每个：`file`、`line`、`issue`（对应问题 id）、`known`（已有几个玩家报过，0＝还没人报）、`on`（勾选了没有）、`lines`；没有就是空数组 |
| 代码行 | 对象 | `{n, t, k}`：行号（`file` 行是空串）、文字、类（`hit`/`add`/`del`/`file`/没有） |
| `fix` | 对象 | `{summary, branch, diff?}`：修复说明、分支名（如 `codex/fix-I-2`）、diff 行数组（所有被修位置的改动拼在一起，每个文件先一个 `file` 行，再 `del` 行、`add` 行） |
| `followup` | 对象或没有 | `{who, text, en, handled?}`：`who` 是玩家序号（从 0 数），`handled` 是处理结果文字 |
| `sent` / `text` | 对象 / 对象 | 已发的回复 / 你改过的草稿；键都是 `"{玩家序号}-{阶段}"`，值分别是真 / 字符串 |

整体形状（`cur`、`agent`、`api`、`running`、`eta`、`games`、`reports`、`issues`、`replies`、`accuracy`）和游戏对象的字段见后端规格第 3 节，以那里为准。
## 13. 地址参数（必须实现）
地址格式 `#页面名?参数`，页面名是第 3 节八个之一（没写就是 `inbox`）。加载和地址变化时都要读。这些参数只改页面自己的选择，不改服务器上的东西。

| 参数 | 作用 |
|---|---|
| `lang=zh`（或 `en`） | 设界面语言 |
| `sel=I-2` | 选中哪个问题（Issues 和 Replies 都选它） |
| `player=K` | Replies 里选第 K 个玩家标签（从 0 数） |
例：`#issues?sel=I-2&lang=zh`、`#replies?sel=I-2&player=1`。
## 14. 分几轮做
- 第一轮：骨架、左栏、顶栏、游戏切换、Inbox 和 Start here 清单、Issues 页的数字带和分栏和左右分栏、Reports 和 Priority 两个视图、Games、Channels、Agent、Repository 四页、第 5 节的「等待」（忙的时候置灰和等待条）。其余三个视图（Code、Look-ahead、Fix）先显示 `Not yet. Finish the step before this one.` 这一句。
- 第二轮：Code 视图、Look-ahead 视图、Replies 页。第三轮：Fix 视图（两条路线）、Summary 页。Replies 和 Summary 两页轮到之前只画 `.h1` 标题和 `NotYet()`。
- 五步进度条和五个视图的位置从第一轮就排好，后面每轮只是把一个视图填上，不重排页面。
- `styles.css` 第一轮就写全：第 3、4 节表里的每一条样式和第 11 节的三段 `@media` 都写上，后面几轮才用到的也写（如 `.codeb .add`、`.codeb .del`、`.codeb .file`、`.msg`、`.grow`）。后面每轮开工先对一遍：这一轮的页面用到的类名，样式表里缺哪条就补哪条。
- 每一轮提交前自查一遍页面真的画出来了：带 `BR_MOCK=1`、`BR_STATE` 指到系统临时目录里的一个新文件夹，在一个空闲端口上启动服务，用无界面的浏览器（Chrome 或 Edge，`--headless --dump-dom`，不弹窗口、不截图）打开首页，确认 `#root` 里已经有左栏和页面内容。`#root` 是空的就说明 `app.js` 没有跑起来，修到有内容为止。查完把自己启动的服务关掉，临时文件夹删掉。
## 15. 不许做的事
卡片套卡片（大白板里除了列表项 `.it` 不许再画框）；渐变（只有 `body` 那张底图是）；第 3 节「玻璃」以外的半透明、模糊、阴影；emoji（`✓` 和 `→` 是文字符号，照写）；弹窗式流程、整页遮罩（提示只用 `Message`）；一个画面两个蓝色主按钮（第 1 节四处例外除外）；导航里再加项；把五步排成一长页；自己换颜色或换组件；自己加规格没写的文字。
## 16. 附表：界面文字中英对照
`{n}`、`{id}` 等是变量。英文单复数：`{s}` 也是变量，前面的数字等于 1 时它是空的，其他时候是字母 `s`。例如 `1 report`、`5 reports`、`1 place`、`3 places`。界面上绝不能出现括号写法。没写 `{s}` 的不处理单复数。位置列里的「顶栏」等见第 3 节。
| 位置 | English | 中文 |
|---|---|---|
| 左栏 | `Workspace` | 工作台 |
| 左栏 | `Setup` | 设置 |
| 左栏、面包屑、标题 | `Inbox` | 收件箱 |
| 同上 | `Issues` | 问题 |
| 同上 | `Replies` | 回复 |
| 同上 | `Summary` | 汇总 |
| 同上 | `Games` | 游戏 |
| 同上 | `Channels` | 渠道 |
| 同上 | `Agent` | 模型 |
| 同上 | `Repository` | 代码仓库 |
| 游戏阶段 | `Live` | 已上线 |
| 游戏阶段 | `Beta` | 内测 |
| 顶栏 | `Codex connected` | Codex 已连接 |
| 顶栏 | `No agent yet` | 还没选模型 |
| 顶栏 | `Import` | 导入 |
| 顶栏、清单、Issues 空状态 | `Run all` | 全部跑一遍 |
| 顶栏 | `Start over` | 从头再来 |
| 提示 | `Connect a channel first.` | 先接入一个渠道。 |
| 提示 | `{n} new report{s} came in from Discord.` | 从 Discord 新收到 {n} 条报告。 |
| 提示 | `No new reports.` | 没有新报告。 |
| 提示 | `New reports sorted. {m} issues now.` | 新报告已整理，现在共 {m} 个问题。 |
| 提示 | `Everything is already sorted.` | 都已经整理过了。 |
| 等待条 | `Importing reports` | 正在导入报告 |
| 等待条 | `Reading the reports` | 正在读报告 |
| 等待条 | `Sorting into issues` | 正在整理成问题 |
| 等待条 | `Grading` | 正在定级 |
| 等待条 | `Looking for the line in the code` | 正在代码里找那一行 |
| 等待条 | `Looking for the same mistake elsewhere` | 正在别处找同样的错 |
| 等待条 | `Codex is fixing` | Codex 正在修 |
| 等待条 | `Sending` | 正在发送 |
| 等待条 | `Checking the agent` | 正在检查模型 |
| 等待条 | `Working` | 正在处理 |
| 等待条 | `{n}s` | {n} 秒 |
| 等待条 | `usually about {n}s` | 一般要 {n} 秒左右 |
| 等待条 | `taking longer than usual` | 比平时久 |
| 提示 | `There are no reports yet. Import first.` | 还没有报告，先导入。 |
| 提示 | `Choose an agent first.` | 先选一个模型。 |
| 提示 | `{n} reports sorted into {m} issues.` | {n} 条报告整理成 {m} 个问题。 |
| 去向标签 | `→ Person` | → 交给人 |
| 空状态 | `Not yet. Finish the step before this one.` | 还没到这一步，先完成前一步。 |
| 状态徽标 | `Codex working` | Codex 正在修 |
| 状态徽标 | `With an engineer` | 工程师处理中 |
| 状态徽标 | `Confirm the merge` | 等你确认归并 |
| 状态徽标 | `Ready for code` | 可以找代码了 |
| 状态徽标 | `Look-ahead?` | 要不要举一反三 |
| 状态徽标 | `Needs an engineer` | 等交给工程师 |
| 状态徽标 | `No code connected` | 没接代码 |
| 状态徽标 | `Ready for Codex` | 可以让 Codex 修了 |
| 状态徽标 | `Approve the fix` | 等你批准修复 |
| 状态徽标 | `Fixed` | 已修好 |
| 步骤名 | `Reports` | 报告 |
| 步骤名 | `Priority` | 定级 |
| 步骤名 | `Code` | 代码 |
| 步骤名 | `Look-ahead` | 举一反三 |
| 步骤名 | `Fix` | 修复 |
| Reports | `No player has reported this.` | 还没有玩家报告这个问题。 |
| Reports | `The look-ahead from {id} found it in the code first.` | 是从 {id} 举一反三，在代码里先找到的。 |
| Reports | `One report. Nothing to merge.` | 只有一条报告，不需要归并。 |
| Reports | `Continue` | 继续 |
| Reports | `Codex is {n}% sure these {m} reports are one issue.` | Codex 有 {n}% 的把握，这 {m} 条报告是同一个问题。 |
| Reports | `Not the same` | 不是同一个 |
| Reports | `Splitting a group is not in this preview.` | 拆分这一步预览里还没做。 |
| Reports | `Confirm merge` | 确认归并 |
| Reports | `Merged by you` | 你已确认归并 |
| Reports | `Why it belongs here: ` | 为什么归在这里： |
| Priority | `Graded automatically.` | 已自动定级。 |
| Priority | `A repository is connected, so the agent can look for the line behind this bug.` | 已接入代码仓库，可以让 agent 去找这个 bug 背后的那一行。 |
| Priority、Repository | `Find in code` | 找代码 |
| Priority | `No repository is connected.` | 还没接入代码仓库。 |
| Priority | `The agent cannot look for the code. Connect one, or hand this issue to an engineer.` | agent 没法找代码。可以去接入，或者把这个问题交给工程师。 |
| Priority、Code | `Hand off to an engineer` | 交给工程师 |
| Priority | `Connect a repository` | 去接入仓库 |
| Priority | `Graded the way security teams grade a vulnerability: fixed rules, every point has a reason.` | 定级方式和安全团队给漏洞定级一样：规则固定，每一分都有理由。 |
| Priority | `or any money lost` | 或涉及钱 |
| Priority 表头 | `Rule` | 规则 |
| Priority 表头 | `What we saw` | 看到了什么 |
| Priority 表头 | `Points` | 分数 |
| Priority | `Who should fix it` | 该谁来修 |
| 提示 | `Look-ahead found a bug no player has reported: {id}.` | 举一反三找到一个还没人报的 bug：{id}。 |
| Code | `No repository connected, so no code was searched.` | 没接入代码仓库，没有找代码。 |
| Code | `Money is involved.` | 涉及钱。 |
| Code | `This goes to an engineer, not to Codex. A hand-off note is ready.` | 交给工程师，不交给 Codex。交接单已经写好。 |
| Code | `Codex recommends a look-ahead.` | Codex 建议举一反三。 |
| Code | `Skip, fix this line only` | 跳过，只修这一处 |
| Code | `Look ahead` | 举一反三 |
| Code | `Codex does not recommend a look-ahead here.` | Codex 不建议在这里举一反三。 |
| Code | `Look ahead anyway` | 还是举一反三 |
| Code | `Fix this line only` | 只修这一处 |
| Code | `Where it breaks` | 哪里出的错 |
| Code | `{n} report{s} point here` | {n} 条报告指向这里 |
| Code | `No player report yet` | 还没有玩家报告 |
| Look-ahead | `Not used: this issue went to an engineer.` | 没用到：这个问题交给工程师了。 |
| Look-ahead、Fix | `Codex working… {n}s` | Codex 正在修… {n} 秒 |
| Look-ahead | `Run Codex fix · {n} place{s}` | 让 Codex 修 · {n} 处 |
| Look-ahead | `You skipped the look-ahead. Codex will fix this one line.` | 你跳过了举一反三，Codex 只修这一处。 |
| Look-ahead | `This line was found by the look-ahead from {id}.` | 这一处是从 {id} 举一反三找到的。 |
| Look-ahead | `The look-ahead found no other place with this pattern.` | 举一反三没有找到别处有同样的写法。 |
| Look-ahead | `The same mistake in {n} more place{s}.` | 另外 {n} 处有同样的错。 |
| Look-ahead | `Tick the ones to fix together.` | 勾选要一起修的。 |
| Look-ahead | `Borrowed from security teams: once one bug is confirmed, hunt for its variants before the next player finds them.` | 从安全团队借来的做法：确认一个 bug 之后，抢在下一个玩家之前把它的同类找出来。 |
| Look-ahead | `the confirmed bug` | 已确认的 bug |
| Look-ahead 标签 | `Already fixed · {id}` | 已经修好 · {id} |
| Look-ahead 标签 | `Already reported · {n} player · {id}` | 已有 {n} 个玩家报过 · {id} |
| Look-ahead 标签 | `Not reported yet · found before any player · {id}` | 还没人报 · 抢在玩家前面找到 · {id} |
| Fix | `With an engineer.` | 工程师处理中。 |
| Fix | `When the fix is live, mark it here and the players are told.` | 修好上线后在这里标记，玩家会收到通知。 |
| Fix | `A person` | 人 |
| Fix | `Mark as fixed` | 标记已修好 |
| Fix | `Fixed by an engineer.` | 工程师已修好。 |
| Fix | `The last reply is ready to send.` | 最后一条回复可以发了。 |
| Fix | `Open replies` | 去看回复 |
| Fix | `Hand-off note` | 交接单 |
| Fix | `Copy` | 复制 |
| Fix | `Copied` | 已复制 |
| Fix | `Your decision.` | 你来决定。 |
| Fix | `Codex changed {n} file{s} on its own branch. Nothing ships until you approve.` | Codex 在自己的分支上改了 {n} 个文件。你批准之前什么都不会发布。 |
| Fix | `Reject` | 驳回 |
| Fix | `Approve fix` | 批准修复 |
| Fix | `Fixed by ` | 已修好： |
| Fix | `Fixed by {fixedBy}.` 句末的 `.` | 。 |
| Fix | `Codex, together with {id}` | Codex，和 {id}一起 |
| Fix | ` Same change in all {n} places.` | {n} 处是同样的改法。 |
| Fix | `Branch {b} · a copy of the repository · no network` | 分支 {b} · 仓库副本 · 不联网 |
| Issues 空状态 | `{n} reports are waiting. Run all to sort them into issues.` | 有 {n} 条报告在等。点“全部跑一遍”把它们整理成问题。 |
| Issues 空状态 | `No issues yet. Start in the Inbox.` | 还没有问题。先去收件箱。 |
| Issues 空状态 | `Go to Inbox` | 去收件箱 |
| Issues 数字带 | `Reports received` | 收到的报告 |
| Issues 数字带 | `Sorted into issues` | 整理成的问题 |
| Issues 数字带 | `Must be handled by a person` | 必须由人处理 |
| Issues 数字带 | `Found before any player reported it` | 抢在玩家前面找到 |
| Issues 分栏 | `All` | 全部 |
| Issues 列表 | `No issue at this level.` | 这个等级没有问题。 |
| Issues 列表 | `{n} report{s}` | {n} 条报告 |
| Issues 列表 | `No report yet · look-ahead` | 还没人报 · 举一反三 |
| Issues 详情 | `Handed to an engineer by you.` | 你把它交给了工程师。 |
| Inbox | `Every report, from every channel, exactly as the player wrote it.` | 每个渠道来的每一条报告，照玩家写的原样。 |
| Inbox 标签 | `Beta group` | 内测群 |
| Inbox 标签 | `Later` | 以后 |
| Inbox 行 | `Not sorted yet` | 还没整理 |
| Inbox 空状态 | `Connected. No reports imported yet.` | 已接入，还没导入报告。 |
| Inbox 空状态 | `No channel connected, so no reports yet.` | 还没接入渠道，所以没有报告。 |
| 清单 | `Start here` | 从这里开始 |
| 清单 1 | `Connect a channel` | 接入一个渠道 |
| 清单 1 | `Where player reports come from. Discord for now.` | 玩家的报告从哪里来。目前是 Discord。 |
| 清单 1、3 按钮 | `Connect` | 去接入 |
| 清单 2 | `Choose the agent` | 选模型 |
| 清单 2 | `Who reads, sorts and fixes. Codex desktop or Codex API.` | 由谁来读、整理、修。Codex desktop 或 Codex API。 |
| 清单 2 按钮 | `Choose` | 去选择 |
| 清单 3 | `Connect the game's code (optional)` | 接入游戏代码（可选） |
| 清单 3 | `Needed to find the line behind a bug, look ahead and fix.` | 要找 bug 背后的代码、举一反三、修复，就需要它。 |
| 清单 4 | `Import reports` | 导入报告 |
| 清单 4 | `Pull the waiting messages from the channel.` | 把渠道里等着的消息拉进来。 |
| 清单 4 按钮 | `Import` | 导入 |
| 清单 5 | `The agent reads every report, sorts them into issues and grades them.` | agent 读完每条报告，整理成问题并定级。 |
| 清单 | `Done` | 完成 |
| 清单 5 进度 | `Reading…` | 正在读… |
| 清单 5 进度 | `Sorting…` | 正在整理… |
| 清单 5 进度 | `Grading…` | 正在定级… |
| Replies | `A player hears from us three times: we got it, we found the cause, it is fixed. Each time in their own language, and they can answer back.` | 玩家会收到我们三次消息：收到了、找到原因了、修好了。每次都用他自己的语言，他也可以回话。 |
| Replies 空状态 | `Nothing to answer yet. Replies start when you confirm a merge in Issues.` | 还没有要回的。在“问题”里确认归并之后才开始回复。 |
| Replies 阶段名 | `Received` | 已收到 |
| Replies 阶段名 | `Cause found` | 找到原因 |
| Replies 列表 | `Player` / `{n} player{s}` | 玩家 / {n} 个玩家 |
| Replies 列表 | `step {s} of 3: ` | 第 {s} 步，共 3 步： |
| Replies 列表 | `1 new feedback` | 1 条新反馈 |
| Replies 列表 | `{n} draft{s} to send` | {n} 条草稿待发 |
| Replies 按钮 | `Send all {n} draft{s}` | 把 {n} 条草稿全部发出 |
| Replies 提示 | `Sent, each in the player's own language.` | 已发出，每条用玩家自己的语言。 |
| Replies 气泡 | `Not yet` | 还没到 |
| Replies 气泡上方 | `Earlier steps were skipped: a later message replaced them.` | 更早的几步跳过了：已被后面的消息取代。 |
| Replies 列表分组 | `To send · {n}` | 待发 · {n} |
| Replies 列表分组 | `All sent · {n}` | 都发了 · {n} |
| Issues 列表分组 | `Open · {n}` | 没做完 · {n} |
| Issues 列表分组 | `Fixed · {n}` | 已修好 · {n} |
| Replies 气泡 | `Sent` | 已发 |
| Replies 气泡 | `Draft` | 草稿 |
| Replies 气泡 | `In English: ` | 英文意思： |
| Replies 气泡 | `Send` | 发送 |
| Replies 反馈 | `answered us` | 回了我们 |
| Replies 反馈 | `New feedback` | 新反馈 |
| Replies 反馈 | `Add to this issue` | 加进这个问题 |
| Replies 反馈 | `It is a new report` | 这是新的报告 |
| Replies 反馈结果 | `Added to this issue` | 已加进这个问题 |
| Replies 反馈结果 | `Made a new report` | 已另建报告 |
| Summary 数字带 | `Fixed` | 已修好 |
| Summary 数字带 | `Players told it is fixed` | 已通知修好的玩家 |
| Summary 数字带 | `Bugs found before any player` | 抢在玩家前面找到的 |
| Summary | `What has been dealt with so far, and how far the product can be trusted.` | 到现在处理了什么，以及这个产品有多可信。 |
| Summary | `Dealt with` | 已处理 |
| Summary 空表 | `Nothing has been fixed yet.` | 还没有修好的问题。 |
| Summary 表头 | `Issue` | 问题 |
| Summary 表头 | `Fixed by` | 谁修的 |
| Summary 表头 | `How it was found` | 怎么发现的 |
| Summary 表头 | `Players told` | 通知玩家 |
| Summary 单元格 | `Look-ahead from {id}` | 举一反三，来自 {id} |
| Summary 单元格 | `Player reports` | 玩家报告 |
| Summary | `Can you trust the grouping?` | 归组靠得住吗？ |
| Summary | `Tested on 55 real bug reports from an open-source game that people had already sorted by hand.` | 测试用的是一款开源游戏的 55 条真实 bug 报告，事先有人工分好的答案。 |
| Summary | `When it groups reports by itself, how often is it right?` | 它自己归到一起的，有多少是对的？ |
| Summary | `0 wrong merges` | 没有归错 |
| Summary | `How much does it find without help?` | 不靠人，它能找回多少？ |
| Summary | `It asks a person about the rest instead of guessing` | 剩下的它不乱猜，交给人确认 |
| Summary | `And after a person answers its questions?` | 人确认之后呢？ |
| Summary | `33 of 39 matching pairs` | 39 对里找回 33 对 |
| 设置页 | `← Back to Start here` | ← 回到“从这里开始” |
| Games | `Each game has its own channel, its own code and its own issues. Switch games at the top left.` | 每款游戏有自己的渠道、自己的代码、自己的问题。在左上角切换。 |
| Games | `No channel yet` | 还没接渠道 |
| Games | `No code connected` | 没接代码 |
| Games | ` issues` / `not run yet` | ` 个问题` / 还没跑 |
| Games | `Open now` | 当前打开 |
| Games | `Open` | 打开 |
| Games | `Add a game` | 添加游戏 |
| Games | `Name it, say whether it is live or in beta, then connect its channel and its code.` | 起个名字，选已上线还是内测，再接它的渠道和代码。 |
| Games | `Add` | 添加 |
| Games 提示 | `Adding a third game is not in this preview.` | 预览里还不能加第三款游戏。 |
| Channels | `Where reports come in, and where replies go back.` | 报告从哪里来，回复发回哪里。 |
| Channels | `Add the bot to your server and pick the bug channels.` | 把机器人加进你的服务器，选好 bug 频道。 |
| Channels | `Connected` | 已连接 |
| Channels 提示 | `Discord connected.` | Discord 已接入。 |
| Channels 行 | `Group chats` | 群聊 |
| Channels 行 | `Store reviews` | 商店评论 |
| Channels 行 | `Beta tester group` | 内测群 |
| Channels 行 | `Chat export` | 聊天记录导出 |
| Channels 行 | `Support inbox` | 客服邮箱 |
| 未做的行 | `After the hackathon` | 比赛后再加 |
| Agent | `Every report is read, sorted, located and fixed by an agent. Choose which one does the work.` | 每条报告都由 agent 来读、整理、找代码、修复。在这里选由谁来干。 |
| Agent | `Uses the Codex app signed in on this computer. No key needed.` | 用这台电脑上已登录的 Codex，不需要 key。 |
| Agent | `Signed in` | 已登录 |
| Agent | `Key saved` | key 已保存 |
| Agent | `Use this key` | 用这个 key |
| Agent | `Uses the official API with your key. Faster when there are many reports.` | 用官方 API 和你的 key，报告多的时候更快。 |
| Agent | `Other agents` | 其他 agent |
| Agent | `More choices later` | 以后再加 |
| Agent 提示 | `Agent chosen.` | 已选好模型。 |
| Repository | `Optional. Connect the game's code and the agent can find the line behind a bug, look ahead, and fix it.` | 可选。接上游戏代码后，agent 才能找到 bug 背后的那一行、举一反三、修复。 |
| Repository | `{n} files indexed · read-only` | 已索引 {n} 个文件 · 只读 |
| Repository | `A folder on this computer or a GitHub repository. Read-only.` | 这台电脑上的文件夹或一个 GitHub 仓库。只读。 |
| Repository 提示 | `Repository connected.` | 代码仓库已接入。 |
| Repository | `Let the agent search this repository for the line behind a confirmed issue` | 让 agent 在仓库里找已确认问题背后的那一行 |
| Repository | `Recommend a look-ahead` | 建议举一反三 |
| Repository | `The agent suggests it; a person decides each time` | agent 给建议，每次由人决定 |
| Repository | `Codex fixes` | Codex 修复 |
| Repository | `On its own branch, in a copy of the repository, without network. Nothing is merged until a person approves.` | 在它自己的分支、仓库副本里干，不联网。人批准之前什么都不合并。 |
