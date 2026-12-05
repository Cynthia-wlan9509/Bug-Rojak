(() => {
  const {Layout,Menu,Badge,Tag,Button,Tabs,Steps,Statistic,Progress,Checkbox,Input,Radio,Switch,Space,Table,Empty,Message,Select}=arco;
  const html=htm.bind(React.createElement);
  let lang="en";
  const L=(en,zh)=>lang==="en"?en:zh;
  const Ic=name=>arcoicon[name] ? html`<${arcoicon[name]} style=${{fontSize:17}}/>` : null;
  const nav = [
    ["inbox", "Inbox", "收件箱", "IconEmail"], ["issues", "Issues", "问题", "IconBug"],
    ["replies", "Replies", "回复", "IconMessage"], ["summary", "Summary", "汇总", "IconDashboard"],
    ["games", "Games", "游戏", "IconApps"], ["channels", "Channels", "渠道", "IconLink"],
    ["agent", "Agent", "模型", "IconRobot"], ["repo", "Repository", "代码仓库", "IconCode"],
  ];
  const pages = Object.fromEntries(nav.map(([key, en, zh]) => [key, [en, zh]]));
  const priColors = {P0:"red", P1:"orangered", P2:"gold", P3:"gray"};
  const person = issue => issue.route === "person" || issue.manual;
  const empty = description => html`<${Empty} description=${description}/>`;
  const NotYet = () => empty(L("Not yet. Finish the step before this one.", "还没到这一步，先完成前一步。"));
  const Pri = p => html`<${Tag} color=${priColors[p]} style=${{fontWeight:650,flex:"none"}}>${p}<//>`;
  const Lg = l => l && html`<${Tag} bordered style=${{flex:"none"}}>${l}<//>`;
  const Rt = i => html`<${Tag} color=${person(i) ? "arcoblue" : "purple"}>${person(i) ? L("→ Person","→ 交给人") : "→ Codex"}<//>`;
  const Act = (cls, text, buttons) => html`<div className=${"act "+cls}><div className="g">${text}</div>${buttons}</div>`;
  const Code = (lines, cls="") => html`<div className=${"codeb "+cls}>${lines.map(({n,t,k},index)=>
    html`<div key=${index} className=${k || ""}><span>${n}</span><span>${t}</span></div>`)}</div>`;
  const done = () => html`<span className="done">${Ic("IconCheck")}</span>`;
  const OK = (text=L("Connected","已连接")) => html`<${Badge} status="success" text=${text}/>`;
  const stage = name => name === "Live" ? L("Live","已上线") : L("Beta","内测");
  const plural = n => n === 1 ? "" : "s";
  const chgShut = {};
  function chgFiles(diff) {
    const files = [];
    let currentFile;
    for (const line of diff || []) {
      if (line.k === "file") {
        currentFile = {file:line.t, add:0, del:0, lines:[]};
        files.push(currentFile);
      } else if (currentFile) {
        currentFile.lines.push(line);
        if (line.k === "add") currentFile.add++;
        if (line.k === "del") currentFile.del++;
      }
    }
    return files;
  }

  function Chg(issue, force) {
    const fs = chgFiles(issue.fix.diff);
    const n = fs.length;
    if (!n) return null;
    const A = fs.reduce((total, file) => total + file.add, 0);
    const D = fs.reduce((total, file) => total + file.del, 0);
    return html`<div className="chg">
      <div className="chg-h">
        <span className="g"><b>${L(`Edited ${n} file${plural(n)}`,`改了 ${n} 个文件`)}</b></span>
        <span className="pm"><i className="a">+${A}</i><i className="d">−${D}</i></span>
        <span className="car"></span>
      </div>
      ${fs.map(({file,add,del,lines},index) => {
        const key = `${issue.id}:${file}`;
        const shut = chgShut[key];
        return html`<${React.Fragment} key=${index}>
          <div className="chg-f" onClick=${() => {
            if (chgShut[key]) delete chgShut[key];
            else chgShut[key] = true;
            force();
          }}>
            <span className="g"><code className="chip">${file}</code></span>
            <span className="pm"><i className="a">+${add}</i><i className="d">−${del}</i></span>
            <span className="car">${shut ? "▸" : "▾"}</span>
          </div>
          ${!shut && Code(lines,"diff")}
        <//>`;
      })}
    </div>`;
  }
  const reportCount = n => L(`${n} report${plural(n)}`,`${n} 条报告`);
  const heading = title => html`<h1 className="h1">${title}</h1>`;
  const intro = () => null;
  const thumb = small => html`<div className="thumb" style=${small ? {width:40,height:40} : undefined}>IMG</div>`;
  const repoName = repo => repo.split(/[\\/]/).filter(Boolean).slice(-2).join("/");
  const mapCount = node => node.files.length+Object.values(node.dirs).reduce((sum,dir)=>sum+mapCount(dir),0);
  const mapHit = (node, hits) => node.files.some(entry=>hits[entry.file]) || Object.values(node.dirs).some(dir=>mapHit(dir,hits));
  function MapGraph({sig, entries, hits, open}) {
    const canvas=React.useRef(null), info=React.useRef(null);
    React.useEffect(()=>window.brGraph(canvas.current,info.current,entries,hits,open,{
      hint:L("Each dot is a file, each line a reference between two files. Hover to see a file's neighbours, drag to move, scroll to zoom. A coloured ring marks a file where an issue was found: click it to open the issue.",
        "每个点是一个文件，每条线是两个文件之间的引用。悬停看它的邻居，拖动可移动，滚轮缩放。带色圈的是出了问题的文件，点它打开那个问题。"),
      capped:(shown,total)=>L(`Showing the ${shown} most connected of ${total} files.`,`只画了 ${total} 个文件里联系最多的 ${shown} 个。`),
      lines:count=>L(`${count} lines`,`${count} 行`),
      uses:(out,into)=>L(`refers to ${out} · referenced by ${into}`,`引用 ${out} 个文件 · 被 ${into} 个文件引用`),
    }),[sig]);
    return html`<div><canvas ref=${canvas} className="fg"/><div ref=${info} className="sub fgi"/></div>`;
  }
  const mapTree = entries => {
    const root={dirs:{},files:[]};
    entries.forEach(entry=>{
      const parts=entry.file.split("/"), name=parts.pop();
      let node=root;
      parts.forEach(part=>{node=node.dirs[part] || (node.dirs[part]={dirs:{},files:[]});});
      node.files.push({...entry,name});
    });
    return root;
  };
  const mapKinds={js:"gold",jsx:"gold",ts:"arcoblue",tsx:"arcoblue",py:"green",css:"cyan",html:"orangered"};
  const mapNode = (node, hits, open, wide) => html`<ul className="ft">
    ${Object.entries(node.dirs).map(([name,dir])=>html`<li key=${"dir:"+name}>
      <details open=${wide || mapHit(dir,hits)}>
        <summary className="fn"><code className="fd">${name}/</code>
          <span className="sub">${L(`${mapCount(dir)} files`,`${mapCount(dir)} 个文件`)}</span></summary>
        ${mapNode(dir,hits,open,wide)}
      </details>
    </li>`)}
    ${node.files.map(({file,name,about,symbols,lines})=>html`<li key=${name}>
      <div className="fn">
        <i className="fk" style=${{background:`rgb(var(--${mapKinds[name.split(".").pop()] || "gray"}-5))`}}/>
        <code>${name}</code>
        ${(hits[file] || []).map(issue=>html`<${Tag} key=${issue.id} size="small" color=${priColors[issue.pri]}
          title=${issue.title} style=${{cursor:"pointer",fontWeight:650}} onClick=${()=>open(issue)}>${issue.pri} · ${issue.id}<//>`)}
        <span className="sub g">${about}</span>
        <span className="sub">${L(`${lines} lines`,`${lines} 行`)}</span>
      </div>
      ${symbols.length>0 && html`<ul className="ft"><li>
        <div className="fn">${symbols.map(symbol=>html`<code className="fx" key=${symbol}>${symbol}</code>`)}</div>
      </li></ul>`}
    </li>`)}
  </ul>`;
  const Line = (name, text, end, later=false) => html`
    <div className="row" style=${{alignItems:"center",flexWrap:"wrap",opacity:later ? .55 : undefined}}>
      <div className="g" style=${{flex:"1 1 260px"}}>
        <div style=${{fontWeight:600}}>${name}</div><div className="sub">${text}</div>
      </div>
      ${later ? html`<${Tag}>${L("Coming soon","即将支持")}<//>` : end}
    </div>`;

  let S, G, page="inbox", chan="all", busy=null, runT0=0, runKey="run", tab=null;
  let pick, apiKey="", apiModel, rplayer="0", repoSource="", mapWanted=true, mapView="graph";
  let listW=Number(localStorage.getItem("br-list-w")), sideW=Number(localStorage.getItem("br-side-w"));
  const selection = {};
  const current = () => selection[S.cur] ||= {sel:null,rsel:null,filter:"all"};
  const issues = () => G.ran ? S.issues : [];
  const working = () => S.issues.find(i => i.working != null);
  const isBusy = () => Boolean(busy || S.running || working());
  const go = key => { location.hash = key; };
  const gamePath = (action, id=G.id) => `/games/${id}/${action}`;
  const issuePath = (issue, action) => `/issues/${issue.id}/${action}`;
  const replyStage = i => i.state===5 ? 3 : i.state>=2 && i.code.origin ? 2 : 1;
  const replyIssues = () => issues().filter(i=>i.state>=1 && i.reports.length);
  const replyDrafts = i => i.reports.filter((_,player)=>!i.sent[`${player}-${replyStage(i)}`]).length;
  const newFeedback = i => i.followup && !i.followup.handled;
  const fixedBy = name => {
    if (name==="A person") return L("A person","人");
    const linked="Codex, together with ";
    return name?.startsWith(linked) ? L(name,`Codex，和 ${name.slice(linked.length)}一起`) : name;
  };
  const workingLabel = n => L(`Codex working… ${n}s`,`Codex 正在修… ${n} 秒`);
  const variantIssue = v => S.issues.find(i=>i.id===v.issue);
  const selectedVariants = i => i.ahead==="done" ? i.code.variants.filter(v=>{
    if (!v.on) return false;
    const linked=variantIssue(v);
    return linked && linked.id!==i.id && ((linked.state<5 && !person(linked)) ||
      i.fix?.diff?.some(line=>line.k==="file" && line.t===v.file));
  }) : [];

  function readHash() {
    const [name, query] = location.hash.slice(1).split("?");
    page = Object.hasOwn(pages,name) ? name : "inbox";
    const params = new URLSearchParams(query);
    if (["en","zh"].includes(params.get("lang"))) lang=params.get("lang");
    if (S && params.has("sel")) {
      current().sel = current().rsel = params.get("sel");
      current().filter = "all";
      tab = null;
    }
    if (params.has("player")) rplayer=params.get("player");
  }

  function activeIssue() {
    const all = issues();
    const {sel,filter} = current();
    const matched = all.filter(i => filter === "all" || i.pri === filter);
    return matched.find(i => i.id === sel) || matched.find(i => i.state < 5) || matched[0] || all[0];
  }

  function accept(next) {
    const before = S;
    const previousIssue = before && activeIssue();
    S = next;
    G = S.games.find(game => game.id === S.cur);
    if (!before) readHash();
    const nextIssue = activeIssue();
    if (before?.cur !== S.cur || previousIssue?.id !== nextIssue?.id || previousIssue?.state !== nextIssue?.state) tab=null;
    if (S.running && !before?.running) {
      runT0=Date.now();
      runKey=G.ran ? "sort" : "run";
    }
    if (S.error && S.error !== before?.error) Message.error(S.error);
    for (const issue of S.issues) {
      if (issue.error && issue.error !== before?.issues.find(i => i.id === issue.id)?.error) Message.error(issue.error);
    }
    if (before?.running && !S.running && !S.error) {
      if (runKey === "sort") {
        Message.success(L(`New reports sorted. ${issues().length} issues now.`,`新报告已整理，现在共 ${issues().length} 个问题。`));
      } else {
        const n=S.reports.length, m=issues().length;
        Message.success(L(`${n} reports sorted into ${m} issues.`,`${n} 条报告整理成 ${m} 个问题。`));
        current().sel=current().rsel=null;
        go("issues");
      }
    }
  }

  async function request(path, options) {
    const response = await fetch("/api"+path, options);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || response.statusText);
    return data;
  }

  async function poll(force) {
    if (busy) return;
    const before = S;
    try {
      const next = await request("/state");
      if (!busy && before === S) accept(next);
    } catch (error) {
      Message.error(error.message);
    }
    force();
  }

  async function call(path, body, key, force) {
    if (isBusy()) return false;
    busy = {key:key || "other", path, body:body || {}, t0:Date.now()};
    force();
    try {
      accept(await request(path, {
        method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(busy.body),
      }));
      return true;
    } catch (error) {
      Message.error(error.message);
      return false;
    } finally {
      busy=null;
      force();
    }
  }

  function actionState(path, body={}) {
    const loading = busy?.path === path && JSON.stringify(busy.body) === JSON.stringify(body);
    return {loading,disabled:isBusy() && !loading};
  }

  const heldNotice = n => L(`${n} message${plural(n)} held back before the agent.`,`${n} 条消息在进模型之前被拦下。`);

  async function importReports(force) {
    if (!G.discord) {
      Message.warning(L("Connect a channel first.","先接入一个渠道。"));
      go("channels");
      return;
    }
    const before = S.reports.length;
    const heldBefore = S.held?.length ?? 0;
    if (!await call(gamePath("import"), null, "import", force)) return;
    const n = S.reports.length-before;
    const h = (S.held?.length ?? 0)-heldBefore;
    if (n) Message.success(L(`${n} new report${plural(n)} came in from Discord.`,`从 Discord 新收到 ${n} 条报告。`));
    else if (h<=0) Message.info(L("No new reports.","没有新报告。"));
    if (h>0) Message.warning(heldNotice(h));
    if (!G.ran) go("inbox");
  }

  function runAll(force) {
    if (!G.imported) return Message.warning(L("There are no reports yet. Import first.","还没有报告，先导入。"));
    if (!S.agent) {
      Message.warning(L("Choose an agent first.","先选一个模型。"));
      go("agent");
      return;
    }
    if (G.ran && S.reports.every(report => report.issue)) {
      return Message.info(L("Everything is already sorted.","都已经整理过了。"));
    }
    return call(gamePath("run"),null,null,force);
  }

  async function openGame(id, force, inbox=false) {
    if (id !== G.id && await call(gamePath("open",id),null,null,force) && inbox) go("inbox");
  }

  async function reset(force) {
    if (!await call("/reset",null,null,force)) return;
    Object.keys(selection).forEach(key => delete selection[key]);
    chan="all";
    tab=null;
    pick=apiModel=undefined;
    apiKey="";
    rplayer="0";
    go("inbox");
    force();
  }

  function grip(side, force) {
    const key = side ? "br-side-w" : "br-list-w";
    function update(target, width) {
      if (side) {
        sideW = width;
        target.parentElement.previousElementSibling.style.width = `${width || 224}px`;
      } else {
        listW = width;
        if (width) target.parentElement.style.setProperty("--lw",`${width}px`);
        else target.parentElement.style.removeProperty("--lw");
      }
    }
    return html`<div className=${side ? "sgrip" : "grip"} aria-hidden="true"
      onPointerDown=${event => {
        if (event.button !== 0) return;
        event.currentTarget.setPointerCapture(event.pointerId);
        event.currentTarget.classList.add("on");
      }}
      onPointerMove=${event => {
        const target = event.currentTarget;
        if (!target.hasPointerCapture(event.pointerId)) return;
        const rect = target.parentElement.getBoundingClientRect();
        const width = side ? Math.max(180,Math.min(360,event.clientX))
          : Math.max(260,Math.min(640,rect.width-434,event.clientX-rect.left-7));
        update(target,width);
      }}
      onPointerUp=${event => {
        event.currentTarget.classList.remove("on");
        const width = side ? sideW : listW;
        if (width) localStorage.setItem(key,width);
        force();
      }}
      onLostPointerCapture=${event => event.currentTarget.classList.remove("on")}
      onDoubleClick=${event => { update(event.currentTarget,0); localStorage.removeItem(key); force(); }}
    />`;
  }

  function waitBar() {
    if (!isBusy()) return null;
    const fix=working();
    const key=fix ? "fix" : S.running ? runKey : busy.key;
    const elapsed=fix ? fix.working : Math.floor((Date.now()-(S.running ? runT0 : busy.t0))/1000);
    if (elapsed < 1) return null;
    const labels={
      fix:L("Codex is fixing","Codex 正在修"), import:L("Importing reports","正在导入报告"),
      "find-code":L("Looking for the line in the code","正在代码里找那一行"),
      "look-ahead":L("Looking for the same mistake elsewhere","正在别处找同样的错"),
      send:L("Sending","正在发送"), agent:L("Checking the agent","正在检查模型"), other:L("Working","正在处理"),
    };
    const reading=[null,L("Reading the reports","正在读报告"),L("Sorting into issues","正在整理成问题"),L("Grading","正在定级")];
    const label = !fix && S.running ? reading[S.running] : labels[key];
    const eta = key === "other" ? 2 : S.eta[key];
    return html`<div className="wait">
      <${Progress} percent=${Math.min(95,Math.round(elapsed/eta*100))} showText=${false} size="small" style=${{width:180,flex:"none"}}/>
      <b>${label}… ${L(`${elapsed}s`,`${elapsed} 秒`)}</b>
      <span className="sub">${elapsed>eta ? L("taking longer than usual","比平时久") : L(`usually about ${eta}s`,`一般要 ${eta} 秒左右`)}</span>
    </div>`;
  }

  function runButton(force, type, label=L("Run all","全部跑一遍")) {
    return html`<${Button} type=${type} ...${actionState(gamePath("run"))}
      loading=${Boolean(S.running || busy?.path === gamePath("run"))} onClick=${()=>runAll(force)}>${label}<//>`;
  }

  function topBar(force) {
    return html`<div className="top">
      <${Select} style=${{width:200}} value=${S.cur} disabled=${isBusy()} onChange=${id=>openGame(id,force)}
        options=${S.games.map(game=>({value:game.id,label:`${game.name} · ${stage(game.stage)}`}))}/>
      <span className="sub">/ ${L(...pages[page])}</span><span className="g"/>
      <${Badge} status=${S.agent ? "success" : "default"} text=${S.agent ? L("Codex connected","Codex 已连接") : L("No agent yet","还没选模型")}/>
      <${Button} ...${actionState(gamePath("import"))} onClick=${()=>importReports(force)}>${L("Import","导入")}<//>
      ${runButton(force,G.imported && !G.ran ? "primary" : "secondary")}
      <${Button} type="text" ...${actionState("/reset")} onClick=${()=>reset(force)}>${L("Start over","从头再来")}<//>
      <${Radio.Group} type="button" size="small" value=${lang} onChange=${value=>{ lang=value; force(); }}>
        <${Radio} value="en">EN<//><${Radio} value="zh">中文<//>
      <//>
    </div>`;
  }

  function menu(collapsed) {
    const inboxCount=S.reports.filter(report=>!report.issue).length;
    const openCount=issues().filter(issue=>issue.state<5).length;
    const replying=replyIssues();
    const replyCount=replying.filter(issue=>newFeedback(issue) || replyDrafts(issue)).length;
    const counts={inbox:[inboxCount,S.reports.length],issues:[openCount,issues().length],replies:[replyCount,replying.length]};
    return html`<${Menu} collapse=${collapsed} selectedKeys=${[page]} onClickMenuItem=${go}>
      ${[L("Workspace","工作台"),L("Setup","设置")].map((group,index)=>html`
        <${Menu.ItemGroup} key=${index} title=${collapsed ? "" : group}>
          ${nav.slice(index*4,index*4+4).map(([key,en,zh,icon])=>{
            const [count,hasContent]=counts[key] || [];
            const badge=count ? html`<${Badge} count=${count} dotStyle=${{background:"rgb(var(--magenta-6))"}}/>`
              : hasContent ? done() : null;
            return html`<${Menu.Item} key=${key}><div className="mi">${Ic(icon)}
              ${!collapsed && html`<span className="g">${L(en,zh)}</span>${badge}`}
            </div><//>`;
          })}
        <//>`)}
    <//>`;
  }

  function checklist(force) {
    const steps = [
      [G.discord,L("Connect a channel","接入一个渠道"),L("Where player reports come from. Discord for now.","玩家的报告从哪里来。目前是 Discord。"),L("Connect","去接入"),()=>go("channels")],
      [S.agent,L("Choose the agent","选模型"),L("Who reads, sorts and fixes. Codex desktop or Codex API.","由谁来读、整理、修。Codex desktop 或 Codex API。"),L("Choose","去选择"),()=>go("agent")],
      [G.code,L("Connect the game's code (optional)","接入游戏代码（可选）"),L("Needed to find the line behind a bug, look ahead and fix.","要找 bug 背后的代码、举一反三、修复，就需要它。"),L("Connect","去接入"),()=>go("repo")],
      [G.imported,L("Import reports","导入报告"),L("Pull the waiting messages from the channel.","把渠道里等着的消息拉进来。"),L("Import","导入"),()=>importReports(force)],
      [G.ran,L("Run all","全部跑一遍"),L("The agent reads every report, sorts them into issues and grades them.","agent 读完每条报告，整理成问题并定级。")],
    ];
    const next=steps.findIndex(([complete],index)=>index!==2 && !complete);
    const running=[null,L("Reading…","正在读…"),L("Sorting…","正在整理…"),L("Grading…","正在定级…")];
    return html`<div className="pane" style=${{padding:"6px 2px",margin:"14px 0"}}>
      <div className="sec" style=${{marginTop:12}}>${L("Start here","从这里开始")}</div>
      ${steps.map(([complete,title,text,label,click],index)=>{
        const type=index===next ? "primary" : "secondary";
        return html`<div className="todo" key=${index}>
          <span className=${complete ? "num ok" : index===next ? "num now" : "num"}>${complete ? "✓" : index+1}</span>
          <div className="g"><div style=${{fontWeight:600}}>${title}</div><div className="sub">${text}</div></div>
          ${complete ? html`<${Tag} color="green">${L("Done","完成")}<//>`
            : index===4 ? runButton(force,type,running[S.running] || title)
            : html`<${Button} type=${type} ...${index===3 ? actionState(gamePath("import")) : {}} onClick=${click}>${label}<//>`}
        </div>`;
      })}
    </div>`;
  }

  function heldRows(held, force) {
    const reasons = new Map([
      ["instruction",[L("Instruction to the AI","像在指挥 AI"),"red"]],
      ["flood",[L("Flooding","刷屏"),"orangered"]],
      ["repeat",[L("Repeat","重复发送"),"gray"]],
      ["noise",[L("Not a report","不像报告"),"gray"]],
      ["surge",[L("Too many at once","一下子太多"),"orangered"]],
      ["budget",[L("Low budget","额度不足"),"gold"]],
    ]);
    return held.map((report,index)=>{
      const [label,color] = reasons.get(report.reason) || [report.reason,"gray"];
      const path = `/held/${encodeURIComponent(report.id)}/release`;
      const release = async ()=>{
        if (await call(path,null,undefined,force)) Message.success(L("Released to the inbox.","已放行到收件箱。"));
      };
      return html`<div className="row" key=${`held-${index}-${report.id}`} style=${{alignItems:"center"}}>
        <${Tag} color=${color} style=${{flex:"none"}}>${label}<//>
        <span className="g" style=${{overflowWrap:"anywhere"}}>${report.text}</span>
        <span className="sub" style=${{flex:"none"}}>${report.chan}</span>
        <${Button} size="small" type="secondary" ...${actionState(path)} onClick=${release}>${L("Release","放行")}<//>
      </div>`;
    });
  }

  function inbox(force) {
    const reports=G.ran ? [...issues().flatMap(i=>i.reports),...S.reports.filter(report=>!report.issue)] : S.reports;
    const held = S.held || [];
    const n = held.length;
    const c = held.reduce((sum,report)=>sum+report.chars,0);
    const m = S.reports.length;
    const inboxTabs=[["all",L("All","全部")],["discord","Discord"],["telegram","Telegram"],
      ["app","App Store"],["play","Play Store"],["beta",L("Beta group","内测群")]];
    return html`
      ${heading(L("Inbox","收件箱"))}
      ${intro(L("Every report, from every channel, exactly as the player wrote it.","每个渠道来的每一条报告，照玩家写的原样。"))}
      ${!G.ran && checklist(force)}
      <${Tabs} style=${{marginTop:12}} activeTab=${chan} onChange=${key=>{chan=key;force();}}>
        ${inboxTabs.map(([key,label],index)=>html`<${Tabs.TabPane} key=${key} disabled=${index>=2}
          title=${index<2 ? `${label} ${reports.length}` : [label+" ",html`<${Tag} key="later" size="small">${L("Later","以后")}<//>`]}/>`)}
      <//>
      ${n>0 && html`<div style=${{marginTop:12}}>${Act("", html`<b>${heldNotice(n)}</b> ${L(`${c} characters it never had to read. A person can release any of them.`,`省下 ${c} 个字没让它读。每一条都可以由人放行。`)}`)}</div>`}
      <div className="pane grow" style=${{padding:"0 2px"}}>
        ${n>0 && html`
          <div className="grp">${L(`Held back · ${n}`,`已拦下 · ${n}`)}</div>
          ${heldRows(held,force)}
          ${m>0 && html`<div className="grp fin">${L(`Reports · ${m}`,`报告 · ${m}`)}</div>`}
        `}
        ${reports.length ? reports.map(report=>html`
          <div className="row" key=${report.id} style=${{alignItems:"center"}}>
            ${Lg(report.lang)}<span className="g">${report.text}</span><span className="sub" style=${{flex:"none"}}>${report.chan}</span>
            ${report.issue ? html`<${Button} size="small" type="text" onClick=${()=>{
              current().sel=report.issue;current().filter="all";tab=0;go("issues");force();
            }}>${report.issue}<//>` : html`<${Tag} color="magenta">${L("Not sorted yet","还没整理")}<//>`}
            ${report.shot && thumb(true)}
          </div>`) : !n && html`<div style=${{padding:26}}>${empty(G.discord
            ? L("Connected. No reports imported yet.","已接入，还没导入报告。")
            : L("No channel connected, so no reports yet.","还没接入渠道，所以没有报告。"))}</div>`}
      </div>`;
  }

  function issueBadge(i, selected) {
    const states=[
      ["warning",L("Confirm the merge","等你确认归并")],["default",L("Ready for code","可以找代码了")],
      ["processing",L("Look-ahead?","要不要举一反三")],["processing",L("Ready for Codex","可以让 Codex 修了")],
      ["warning",L("Approve the fix","等你批准修复")],["success",L("Fixed","已修好")],
    ];
    let [status,text]=states[i.state];
    if (i.state===3 && i.working && selected) [status,text]=["processing",L("Codex working","Codex 正在修")];
    if (i.state===4 && person(i)) [status,text]=["processing",L("With an engineer","工程师处理中")];
    if (i.state===2 && person(i)) [status,text]=["warning",L("Needs an engineer","等交给工程师")];
    if (i.state===1 && !G.code) [status,text]=["warning",L("No code connected","没接代码")];
    return html`<${Badge} status=${status} text=${text}/>`;
  }

  function issueItem(i, selected, force) {
    const fixed = i.state===5;
    const known=["TH","MS","ZH","EN"];
    const languages=[...new Set(i.reports.map(report=>report.lang).filter(Boolean))];
    const ordered=[...known.filter(language=>languages.includes(language)),...languages.filter(language=>!known.includes(language)).sort()];
    const select=()=>{current().sel=i.id;tab=null;force();};
    return html`<div key=${i.id} role="button" tabIndex=${0} className=${"it"+(fixed ? " fin" : "")+(selected ? " on" : "")}
      onClick=${select} onKeyDown=${event=>{ if (["Enter"," "].includes(event.key)) {event.preventDefault();select();} }}>
      <div className="t">${fixed && done()}${Pri(i.pri)}<span>${i.title}</span></div>
      <div className="m"><span className="g" style=${{display:"flex",flexWrap:"wrap",gap:4,alignItems:"center"}}>
        ${i.reports.length ? [reportCount(i.reports.length),...ordered.map(Lg)]
          : html`<${Tag} color="purple">${L("No report yet · look-ahead","还没人报 · 举一反三")}<//>`}
      </span>${Rt(i)}</div>
      ${!fixed && html`<div className="m">${issueBadge(i,selected)}</div>`}
    </div>`;
  }

  function reportsView(i, force) {
    const n=i.reports.length, pending=i.state===0;
    const mergePath=issuePath(i,"merge");
    const mergeButton=label=>html`<${Button} type="primary" ...${actionState(mergePath)}
      onClick=${()=>call(mergePath,null,null,force)}>${label}<//>`;
    let action;
    if (!n) {
      action=Act("ai",html`<b>${L("No player has reported this.","还没有玩家报告这个问题。")}</b> ${L(`The look-ahead from ${i.found} found it in the code first.`,`是从 ${i.found} 举一反三，在代码里先找到的。`)}`);
    } else if (n===1) {
      action=Act(pending ? "you" : "ok",L("One report. Nothing to merge.","只有一条报告，不需要归并。"),
        pending && mergeButton(L("Continue","继续")));
    } else {
      action=Act(pending ? "you" : "ok",html`<div style=${{display:"flex",gap:16,alignItems:"center"}}>
        <${Progress} type="circle" size="small" percent=${i.conf} color=${i.conf>=85 ? "rgb(var(--green-6))" : "rgb(var(--orange-6))"}/>
        <div><b>${L(`Codex is ${i.conf}% sure these ${n} reports are one issue.`,`Codex 有 ${i.conf}% 的把握，这 ${n} 条报告是同一个问题。`)}</b>
          <ul style=${{margin:"4px 0 0",paddingLeft:18}}>${i.confWhy.slice(0,3).map((why,index)=>html`<li key=${index}>${why}</li>`)}</ul>
        </div>
      </div>`,pending ? html`<${Space} wrap>
        <${Button} onClick=${()=>Message.info(L("Splitting a group is not available yet.","暂不支持拆分。"))}>${L("Not the same","不是同一个")}<//>
        ${mergeButton(L("Confirm merge","确认归并"))}
      <//>` : html`<${Tag} color="green">${L("Merged by you","你已确认归并")}<//>`);
    }
    return html`${action}${i.reports.map(report=>html`<div className="row" key=${report.id}>
      ${Lg(report.lang)}
      <div className="g"><div>${report.text}</div><div className="sub" style=${{fontSize:14.5}}>${report.en}</div>
        <div className="sub">${L("Why it belongs here: ","为什么归在这里：")}${report.why}</div>
      </div>
      ${n>1 && html`<${Tag} style=${{flex:"none"}} color=${report.conf>=85 ? "green" : "orange"}>${report.conf}%<//>`}
      ${report.shot && thumb(false)}
    </div>`)}`;
  }

  function priorityView(i, force) {
    const find=issuePath(i,"find-code"), handoff=issuePath(i,"handoff");
    const color=`rgb(var(--${priColors[i.pri]}-6))`;
    let action;
    if (i.state===1) {
      action=G.code
        ? Act("",html`<b>${L("Graded automatically.","已自动定级。")}</b> ${L("A repository is connected, so the agent can look for the line behind this bug.","已接入代码仓库，可以让 agent 去找这个 bug 背后的那一行。")}`,
          html`<${Button} type="primary" ...${actionState(find)} onClick=${()=>call(find,null,"find-code",force)}>${L("Find in code","找代码")}<//>`)
        : Act("you",html`<b>${L("No repository is connected.","还没接入代码仓库。")}</b> ${L("The agent cannot look for the code. Connect one, or hand this issue to an engineer.","agent 没法找代码。可以去接入，或者把这个问题交给工程师。")}`,
          html`<${Space} wrap>
            <${Button} ...${actionState(handoff)} onClick=${()=>call(handoff,null,null,force)}>${L("Hand off to an engineer","交给工程师")}<//>
            <${Button} type="primary" onClick=${()=>go("repo")}>${L("Connect a repository","去接入仓库")}<//>
          <//>`);
    }
    const columns=[{title:L("Rule","规则"),dataIndex:"0",width:130},{title:L("What we saw","看到了什么"),dataIndex:"1"},
      {title:L("Points","分数"),dataIndex:"2",width:80,align:"right"}];
    return html`${action}
      <div style=${{display:"flex",flexWrap:"wrap",alignItems:"center",gap:18}}>
        <span style=${{fontSize:42,fontWeight:650,lineHeight:1,color}}>${i.pri}</span>
        <div style=${{flex:"1 1 240px",maxWidth:440}}>
          <${Progress} percent=${i.score} color=${color} formatText=${()=>`${i.score} / 100`}/>
          <div className="sub">P3 0 · P2 25 · P1 50 · P0 80 ${L("or any money lost","或涉及钱")}</div>
        </div>
      </div>
      <${Table} style=${{marginTop:14}} size="small" pagination=${false} border=${false} rowKey="0" data=${i.factors} columns=${columns}/>
      <div className="sec">${L("Who should fix it","该谁来修")}</div>
      <div style=${{display:"flex",flexWrap:"wrap",gap:10,alignItems:"center"}}>${Rt(i)}<span>${i.routeWhy}</span></div>`;
  }

  function originBlock(origin, note, title) {
    const {file,line,lines}=origin;
    return html`<div className="origin">
      ${title && html`<div className="sec">${title}</div>`}
      <div className="loc"><code>${file}:${line}</code>${note && html`<span className="sub">${note}</span>`}</div>
      ${Code(lines)}
    </div>`;
  }

  function codeView(i, force) {
    if (!i.code.origin) return i.state>=4
      ? empty(L("No repository connected, so no code was searched.","没接入代码仓库，没有找代码。"))
      : NotYet();
    let action;
    if (i.state===2) {
      if (person(i)) {
        const path=issuePath(i,"handoff");
        action=Act("you",html`<b>${L("Money is involved.","涉及钱。")}</b> ${L("This goes to an engineer, not to Codex. A hand-off note is ready.","交给工程师，不交给 Codex。交接单已经写好。")}`,
          html`<${Button} type="primary" ...${actionState(path)} onClick=${()=>call(path,null,null,force)}>${L("Hand off to an engineer","交给工程师")}<//>`);
      } else {
        const path=issuePath(i,"look-ahead");
        const choose=async yes=>{
          const previous=new Set(S.issues.map(issue=>issue.id));
          if (!await call(path,{yes},yes ? "look-ahead" : null,force) || !yes) return;
          for (const {id} of S.issues) {
            if (!previous.has(id)) Message.info(L(`Look-ahead found a bug no player has reported: ${id}.`,`举一反三找到一个还没人报的 bug：${id}。`));
          }
        };
        const button=(yes,type,label)=>html`<${Button} type=${type} ...${actionState(path,{yes})} onClick=${()=>choose(yes)}>${label}<//>`;
        const text=i.rec ? L("Codex recommends a look-ahead.","Codex 建议举一反三。")
          : L("Codex does not recommend a look-ahead here.","Codex 不建议在这里举一反三。");
        const skip=i.rec ? L("Skip, fix this line only","跳过，只修这一处") : L("Fix this line only","只修这一处");
        const look=i.rec ? L("Look ahead","举一反三") : L("Look ahead anyway","还是举一反三");
        action=Act("ai",html`<b>${Ic("IconRobot")} ${text}</b> ${i.pattern}`,html`<${Space} wrap>
          ${i.rec ? [button(false,undefined,skip),button(true,"primary",look)] : [button(true,undefined,look),button(false,"primary",skip)]}
        <//>`);
      }
    }
    const n=i.reports.length;
    const note=n ? L(`${reportCount(n)} point here`,`${n} 条报告指向这里`) : L("No player report yet","还没有玩家报告");
    return html`${action}${originBlock(i.code.origin,note,L("Where it breaks","哪里出的错"))}`;
  }

  function lookAheadView(i, force) {
    if (person(i)) return empty(L("Not used: this issue went to an engineer.","没用到：这个问题交给工程师了。"));
    if (i.state<3 || !i.code.origin) return NotYet();
    const found=i.ahead==="done" ? i.code.variants : [];
    const fixed=v=>variantIssue(v)?.state===5;
    const places=1+selectedVariants(i).length;
    const path=issuePath(i,"fix");
    const run=i.state===3 && html`<${Button} type="primary" ...${actionState(path)}
      loading=${Boolean(i.working || busy?.path===path)} onClick=${()=>call(path,null,null,force)}>
      ${i.working ? workingLabel(i.working)
        : L(`Run Codex fix · ${places} place${plural(places)}`,`让 Codex 修 · ${places} 处`)}
    <//>`;
    if (!found.length) {
      const text=i.ahead==="skipped" ? L("You skipped the look-ahead. Codex will fix this one line.","你跳过了举一反三，Codex 只修这一处。")
        : i.found ? L(`This line was found by the look-ahead from ${i.found}.`,`这一处是从 ${i.found} 举一反三找到的。`)
        : L("The look-ahead found no other place with this pattern.","举一反三没有找到别处有同样的写法。");
      return html`${Act("",text,run)}${originBlock(i.code.origin)}`;
    }
    const n=found.length, variantPath=issuePath(i,"variant");
    const text=html`<b>${L(`The same mistake in ${n} more place${plural(n)}.`,`另外 ${n} 处有同样的错。`)}</b> ${L("Tick the ones to fix together.","勾选要一起修的。")}`;
    return html`
      ${Act(i.state===3 ? "ai" : "",text,run)}
      ${originBlock(i.code.origin,L("the confirmed bug","已确认的 bug"))}
      <div className="tree">${found.map(v=>{
        const finished=fixed(v);
        const label=finished ? L(`Already fixed · ${v.issue}`,`已经修好 · ${v.issue}`)
          : v.known ? L(`Already reported · ${v.known} player · ${v.issue}`,`已有 ${v.known} 个玩家报过 · ${v.issue}`)
          : L(`Not reported yet · found before any player · ${v.issue}`,`还没人报 · 抢在玩家前面找到 · ${v.issue}`);
        return html`<div className="vr" key=${v.file}>
          <div className="loc">
            <${Checkbox} checked=${v.on && !finished} disabled=${i.state!==3 || finished || isBusy()}
              aria-label=${v.file} onChange=${on=>call(variantPath,{file:v.file,on},null,force)}/>
            <code>${v.file}:${v.line}</code>
            <${Tag} color=${finished ? "green" : v.known ? undefined : "purple"} style=${!finished && !v.known ? {fontWeight:600} : undefined}>${label}<//>
          </div>${Code(v.lines,"var")}
        </div>`;
      })}</div>`;
  }

  function fixView(i, force) {
    const action=(name,type,label)=>{
      const path=issuePath(i,name);
      return html`<${Button} type=${type} ...${actionState(path)} onClick=${()=>call(path,null,null,force)}>${label}<//>`;
    };
    const openReplies=html`<${Button} onClick=${()=>{
      current().rsel=i.id;
      rplayer="0";
      go("replies");
    }}>${L("Open replies","去看回复")}<//>`;
    const ready=L("The last reply is ready to send.","最后一条回复可以发了。");
    if (person(i)) {
      if (i.state<4) return NotYet();
      const result=i.state===4
        ? Act("you",html`<b>${L("With an engineer.","工程师处理中。")}</b> ${L("When the fix is live, mark it here and the players are told.","修好上线后在这里标记，玩家会收到通知。")}`,
          action("mark-fixed","primary",L("Mark as fixed","标记已修好")))
        : Act("ok",html`<b>${L("Fixed by an engineer.","工程师已修好。")}</b> ${ready}`,openReplies);
      return html`${result}
        <div className="sec" style=${{marginTop:0}}>${L("Hand-off note","交接单")}</div>
        <div className="note">${i.handoff}</div>
        <${Button} size="small" style=${{marginTop:10}} onClick=${async()=>{
          try {
            await navigator.clipboard.writeText(i.handoff);
            Message.success(L("Copied","已复制"));
          } catch (error) {
            Message.error(error.message);
          }
        }}>${L("Copy","复制")}<//>`;
    }
    if (i.state<4) return i.working ? empty(workingLabel(i.working)) : NotYet();
    if (!i.fix) return NotYet();
    const spots=i.state===5 ? i.fixed || [] : [i.code.origin,...selectedVariants(i)].filter(Boolean);
    const n=spots.length, reports=i.reports.length>0;
    const result=i.state===4
      ? Act("you",html`<b>${L("Your decision.","你来决定。")}</b> ${L(
        `Codex changed ${n} file${plural(n)} on its own branch. Nothing ships until you approve.`,
        `Codex 在自己的分支上改了 ${n} 个文件。你批准之前什么都不会发布。`)}`,
        html`<${Space} wrap>${action("reject",undefined,L("Reject","驳回"))}${action("approve","primary",L("Approve fix","批准修复"))}<//>`)
      : Act("ok",html`<b>${L(`Fixed by ${i.fixedBy}.`,`已修好：${fixedBy(i.fixedBy)}。`)}</b>${reports ? " "+ready : ""}`,reports && openReplies);
    return html`${result}
      <div>${i.fix.summary}${n>1 ? L(` Same change in all ${n} places.`,`${n} 处是同样的改法。`) : ""}</div>
      <div className="sub" style=${{marginTop:6}}>${L("Branch ","分支 ")}<code className="chip">${i.fix.branch}</code>${L(" · a copy of the repository · no network"," · 仓库副本 · 不联网")}</div>
      ${Chg(i, force)}`;
  }

  function issuesPage(force) {
    const all=issues(), title=heading(L("Issues","问题"));
    if (!all.length) {
      const n=S.reports.length;
      return html`${title}<div className="pane" style=${{marginTop:14,padding:30}}>
        ${empty(G.imported ? L(`${n} reports are waiting. Run all to sort them into issues.`,`有 ${n} 条报告在等。点“全部跑一遍”把它们整理成问题。`) : L("No issues yet. Start in the Inbox.","还没有问题。先去收件箱。"))}
        <div style=${{textAlign:"center"}}>${G.imported ? runButton(force,"primary")
          : html`<${Button} type="primary" onClick=${()=>go("inbox")}>${L("Go to Inbox","去收件箱")}<//>`}</div>
      </div>`;
    }
    const {filter}=current();
    const shown=all.filter(issue=>filter==="all" || issue.pri===filter);
    const open=shown.filter(issue=>issue.state<5), fixed=shown.filter(issue=>issue.state===5);
    const i=activeIssue(), step=tab ?? Math.min(i.state,4);
    const names=[L("Reports","报告"),L("Priority","定级"),L("Code","代码"),L("Look-ahead","举一反三"),L("Fix","修复")];
    const stats=[
      [L("Reports received","收到的报告"),S.reports.length],
      [L("Sorted into issues","整理成的问题"),all.length],
      [L("Must be handled by a person","必须由人处理"),all.filter(issue=>person(issue) && issue.state<5).length,"rgb(var(--orangered-6))"],
      [L("Found before any player reported it","抢在玩家前面找到"),all.filter(issue=>issue.found).length,"rgb(var(--purple-6))"],
    ];
    const group=(list,name,finished)=>list.length ? html`<div className=${finished ? "grp fin" : "grp"}>${name} · ${list.length}</div>
      ${list.map(issue=>issueItem(issue,issue.id===i.id,force))}` : null;
    return html`${title}
      <div className="band">${stats.map(([name,value,color])=>html`<div key=${name}><${Statistic} title=${name} value=${value} styleValue=${color ? {color} : undefined}/></div>`)}</div>
      <${Tabs} type="rounded" activeTab=${filter} onChange=${key=>{current().filter=key;tab=null;force();}}>
        ${["all","P0","P1","P2","P3"].map(key=>{
          const label=key==="all" ? L("All","全部") : key;
          const count=key==="all" ? all.length : all.filter(issue=>issue.pri===key).length;
          return html`<${Tabs.TabPane} key=${key} title=${`${label} ${count}`}/>`;
        })}
      <//>
      <div className="split" style=${listW ? {"--lw":`${listW}px`} : undefined}>
        <div className="pane">
          ${group(open,L("Open","没做完"),false)}${group(fixed,L("Fixed","已修好"),true)}
          ${!shown.length && html`<div style=${{padding:24}}>${empty(L("No issue at this level.","这个等级没有问题。"))}</div>`}
        </div>
        ${grip(false,force)}
        <div className="pane"><div className="dt" key=${"dt:"+i.id}>
          <h2>${Pri(i.pri)}${i.title}</h2>
          <div className="sub" style=${{margin:"8px 0 16px",display:"flex",flexWrap:"wrap",gap:8,alignItems:"center"}}>
            ${Rt(i)}<span>${i.manual ? L("Handed to an engineer by you.","你把它交给了工程师。") : i.routeWhy}</span>
          </div>
          <div className="steps"><div><${Steps} size="small" current=${step+1} onChange=${value=>{document.body.style.setProperty("--dir",value-1<step?-1:1);tab=value-1;force();}}>
            ${names.map((name,index)=>html`<${Steps.Step} key=${index} title=${name}
              status=${index<i.state ? "finish" : index===i.state ? "process" : "wait"}
              style=${index===step ? {fontWeight:650} : undefined}/>`)}
          <//></div></div>
        </div><div className="body" key=${i.id+":"+step}>${[reportsView,priorityView,codeView,lookAheadView,fixView][step](i,force)}</div></div>
      </div>`;
  }

  const stageNames = () => [L("Received","已收到"),L("Cause found","找到原因"),L("Fixed","已修好")];
  const playerLabel = n => L(`Player ${n}`,`玩家 ${n}`);
  const playerNeedsReply = (i,player) => !i.sent[`${player}-${replyStage(i)}`]
    || (newFeedback(i) && i.followup.who===player);

  function feedbackBubble(i, player, force) {
    const feedback=i.followup;
    const path=issuePath(i,"followup");
    const button=(action,type,text)=>html`<${Button} size="small" type=${type}
      ...${actionState(path,{action})} onClick=${()=>call(path,{action},null,force)}>${text}<//>`;
    const label=feedback.handled==="Added to this issue" ? L("Added to this issue","已加进这个问题")
      : feedback.handled==="Made a new report" ? L("Made a new report","已另建报告") : L("New feedback","新反馈");
    return html`<div className=${feedback.handled ? "msg" : "msg new"}>
      <div className="hd"><span className="g">${playerLabel(player+1)} · ${L("answered us","回了我们")}</span>
        <${Tag} color=${feedback.handled ? "green" : "magenta"}>${label}<//>
      </div>
      <div>${feedback.text}</div><div className="sub">${feedback.en}</div>
      ${!feedback.handled && html`<${Space} wrap style=${{marginTop:8}}>
        ${button("add","primary",L("Add to this issue","加进这个问题"))}
        ${button("new",undefined,L("It is a new report","这是新的报告"))}
      <//>`}
    </div>`;
  }

  function repliesPage(force) {
    const all=replyIssues();
    const title=heading(L("Replies","回复"));
    const description=intro(L("A player hears from us three times: we got it, we found the cause, it is fixed. Each time in their own language, and they can answer back.",
      "玩家会收到我们三次消息：收到了、找到原因了、修好了。每次都用他自己的语言，他也可以回话。"));
    if (!all.length) return html`${title}${description}<div className="pane" style=${{marginTop:14,padding:30}}>
      ${empty(L("Nothing to answer yet. Replies start when you confirm a merge in Issues.","还没有要回的。在“问题”里确认归并之后才开始回复。"))}
    </div>`;
    const i=all.find(issue=>issue.id===current().rsel) || all[0];
    const player=i.reports[rplayer] ? Number(rplayer) : 0;
    const report=i.reports[player], stage=replyStage(i), names=stageNames();
    const draftCount=replyDrafts(i), hasDraft=!i.sent[`${player}-${stage}`];
    const toSend=all.filter(issue=>newFeedback(issue) || replyDrafts(issue));
    const allSent=all.filter(issue=>!newFeedback(issue) && !replyDrafts(issue));
    const replyPath=issuePath(i,"reply"), allPath=issuePath(i,"reply-all");
    const inputId=`draft-${S.cur}-${i.id}-${player}-${stage}`;
    const template=step=>S.replies[`S${step}`][report.lang] || S.replies[`S${step}`].EN;
    const textAt=step=>i.text[`${player}-${step}`] ?? template(step);
    const sendBody={player,stage,send:true};
    const sentMessage=()=>Message.success(L("Sent, each in the player's own language.","已发出，每条用玩家自己的语言。"));
    const saveDraft=text=>call(replyPath,{player,stage,text},null,force);
    const send=async allPlayers=>{
      const text=document.getElementById(inputId)?.value;
      const changed=text!==undefined && text!==textAt(stage);
      if (allPlayers) {
        if (changed && !await saveDraft(text)) return;
        if (await call(allPath,null,"send",force)) sentMessage();
      } else if (await call(replyPath,changed ? {...sendBody,text} : sendBody,"send",force)) {
        sentMessage();
      }
    };
    const group=(list, finished)=>list.length>0 && html`
      <div className=${finished ? "grp fin" : "grp"}>
        ${finished ? L("All sent","都发了") : L("To send","待发")} · ${list.length}
      </div>
      ${list.map(issue=>{
        const n=issue.reports.length, step=replyStage(issue), count=replyDrafts(issue);
        const select=()=>{
          current().rsel=issue.id;
          rplayer=String(Math.max(0,issue.reports.findIndex((_, index)=>playerNeedsReply(issue,index))));
          force();
        };
        return html`<div className=${"it"+(finished ? " fin" : "")+(issue.id===i.id ? " on" : "")} key=${issue.id}
          role="button" tabIndex=${0} onClick=${select}
          onKeyDown=${event=>{if (["Enter"," "].includes(event.key)) {event.preventDefault();select();}}}>
          <div className="t">${finished && done()}${Pri(issue.pri)}${issue.title}</div>
          <div className="m">${L(`${n} player${plural(n)} · step ${step} of 3: `,`${n} 个玩家 · 第 ${step} 步，共 3 步：`)+names[step-1]}</div>
          ${!finished && html`<div className="m">
            ${newFeedback(issue) && html`<${Tag} color="magenta">${L("1 new feedback","1 条新反馈")}<//>`}
            ${count>0 && html`<${Tag} color="magenta">${L(`${count} draft${plural(count)} to send`,`${count} 条草稿待发`)}<//>`}
          </div>`}
        </div>`;
      })}`;

    const phases=[1,2,3];
    const wasSent=step=>i.sent[`${player}-${step}`];
    const skipped=step=>step<stage && !wasSent(step);
    const bubble=step=>{
      if (skipped(step)) return null;
      const future=step>stage;
      const sent=wasSent(step);
      const sending=busy?.path===replyPath && busy.body.player===player && busy.body.stage===step && busy.body.send;
      return html`<div key=${step} className="msg us" style=${{opacity:future ? .5 : undefined}}>
        <div className="hd"><span className="g">${step}. ${names[step-1]}</span>
          ${future ? L("Not yet","还没到") : html`<${Tag} color=${sent ? "green" : "magenta"}>${sent ? L("Sent","已发") : L("Draft","草稿")}<//>`}
        </div>
        ${!future && html`<${React.Fragment}>
          ${sent ? html`<div>${textAt(step)}</div>` : html`<${Input.TextArea}
            key=${inputId} id=${inputId} autoSize style=${{fontSize:15}} defaultValue=${textAt(step)} disabled=${isBusy()}
            aria-label=${L("Draft","草稿")} onBlur=${event=>{
              const text=event.target.value;
              if (!isBusy() && text!==textAt(step)) saveDraft(text);
            }}/>`}
          <div className="sub" style=${{marginTop:sent ? 4 : undefined}}>${L("In English: ","英文意思：")}${S.replies[`S${step}`].EN}</div>
          ${!sent && html`<div style=${{textAlign:"right",marginTop:8}}>
            <${Button} size="small" type="primary" loading=${Boolean(sending)} disabled=${isBusy() && !sending}
              onMouseDown=${event=>event.preventDefault()} onClick=${()=>send(false)}>${L("Send","发送")}<//>
          </div>`}
        <//>`}
      </div>`;
    };
    return html`${title}${description}
      <div className="split" style=${{marginTop:14,...(listW ? {"--lw":`${listW}px`} : {})}}>
        <div className="pane">${group(toSend,false)}${group(allSent,true)}</div>
        ${grip(false,force)}
        <div className="pane">
          <div className="dt" key=${"dt:"+i.id}>
            <h2>${Pri(i.pri)}${i.title}</h2>
            <div style=${{display:"flex",flexWrap:"wrap",alignItems:"center",gap:"12px 16px",margin:"14px 0 4px"}}>
              <div className="steps" style=${{flex:"1 1 420px"}}><div style=${{minWidth:400,maxWidth:520}}>
                <${Steps} size="small" current=${draftCount ? stage : stage+1}>
                  ${names.map((name,index)=>html`<${Steps.Step} key=${index} title=${name}/>`)}
                <//>
              </div></div>
              ${draftCount>0 && html`<${Button} type="primary" ...${actionState(allPath)}
                onMouseDown=${event=>event.preventDefault()} onClick=${()=>send(true)}>
                ${L(`Send all ${draftCount} draft${plural(draftCount)}`,`把 ${draftCount} 条草稿全部发出`)}
              <//>`}
            </div>
            <${Tabs} activeTab=${String(player)} onChange=${value=>{document.body.style.setProperty("--dir",Number(value)<Number(player)?-1:1);rplayer=value;force();}}>
              ${i.reports.map((r,index)=>{
                const label=`${r.lang} · ${playerLabel(index+1)}`;
                const dot=playerNeedsReply(i,index) && html`<${Badge} key="dot" dot count=${1} dotStyle=${{background:"rgb(var(--magenta-6))"}}/>`;
                return html`<${Tabs.TabPane} key=${String(index)} title=${[label,dot]}/>`;
              })}
            <//>
          </div>
          <div className="body" key=${i.id+":"+player} style=${{paddingTop:4}}>
            <div className="msg">
              <div className="hd"><span className="g">${playerLabel(player+1)} · Discord ${report.chan}</span>${Lg(report.lang)}</div>
              <div>${report.text}</div><div className="sub">${report.en}</div>
            </div>
            ${phases.some(skipped) && html`<div className="sub skip">${L("Earlier steps were skipped: a later message replaced them.","更早的几步跳过了：已被后面的消息取代。")}</div>`}
            ${bubble(1)}
            ${i.followup?.who===player && wasSent(1) && feedbackBubble(i,player,force)}
            ${bubble(2)}${bubble(3)}
          </div>
        </div>
      </div>`;
  }

  function setup(force) {
    let description, lines;
    function connect(action, message) {
      const path=gamePath(action);
      return html`<${Button} type="primary" ...${actionState(path)} onClick=${async()=>{
        if (await call(path,null,null,force)) Message.success(message);
      }}>${L("Connect","去接入")}<//>`;
    }
    if (page==="games") {
      description=L("Each game has its own channel, its own code and its own issues. Switch games at the top left.",
        "每款游戏有自己的渠道、自己的代码、自己的问题。在左上角切换。");
      lines=S.games.map(game=>{
        const name=[game.name+" ",html`<${Tag} key="stage" color=${game.stage==="Live" ? "green" : "gray"}>${stage(game.stage)}<//>`];
        const channel=game.discord ? `Discord ${game.chan}` : L("No channel yet","还没接渠道");
        const repo=game.code ? repoName(game.repo) : L("No code connected","没接代码");
        const count=game.ran ? L(`${game.issues} issues`,`${game.issues} 个问题`) : L("not run yet","还没跑");
        const end=game.id===S.cur ? html`<${Tag} color="arcoblue">${L("Open now","当前打开")}<//>`
          : html`<${Button} disabled=${isBusy()} onClick=${()=>openGame(game.id,force,true)}>${L("Open","打开")}<//>`;
        return Line(name,`${channel} · ${repo} · ${count}`,end);
      });
      lines.push(Line(L("Add a game","添加游戏"),L("Name it, say whether it is live or in beta, then connect its channel and its code.","起个名字，选已上线还是内测，再接它的渠道和代码。"),
        html`<${Button} onClick=${()=>Message.info(L("Adding a game is not available yet.","暂不支持添加游戏。"))}>${L("Add","添加")}<//>`));
    } else if (page==="channels") {
      description=L("Where reports come in, and where replies go back.","报告从哪里来，回复发回哪里。");
      const guard = S.guard;
      const min = Math.floor(guard?.window / 60);
      lines=[
        Line("Discord",G.discord ? `Bug Rojak Bot · ${G.chan}` : L("Add the bot to your server and pick the bug channels.","把机器人加进你的服务器，选好 bug 频道。"),
          G.discord ? OK() : connect("channel",L("Discord connected.","Discord 已接入。"))),
        ...(guard ? [
          Line(L("Screen messages before the agent","消息先筛再进模型"),
            L("Noise, repeats, floods and instructions aimed at the AI are held back by rules. No tokens spent.","不像报告的、重复的、刷屏的、想指挥 AI 的，先用规则扣下，不花额度。"),
            guard.on ? OK(L("On","已开")) : html`<${Tag}>${L("Off","已关")}<//>`),
          Line(L("Limit per person","每人限量"),
            L(`${guard.per_author} messages every ${min} minutes. The rest waits for a person.`,`每 ${min} 分钟 ${guard.per_author} 条，多的等人来看。`)),
          Line(L("Longest message the agent reads","模型最多读多长"),
            L(`${guard.max_chars} characters. Anything longer is cut.`,`${guard.max_chars} 个字符，超过的截掉。`)),
        ] : []),
        Line("Telegram",L("Group chats","群聊"),null,true),
        Line("App Store / Play Store",L("Store reviews","商店评论"),null,true),
        Line(L("Beta tester group","内测群"),L("Chat export","聊天记录导出"),null,true),
        Line("Email",L("Support inbox","客服邮箱"),null,true),
      ];
    } else if (page==="agent") {
      description=L("Every report is read, sorted, located and fixed by an agent. Choose which one does the work.",
        "每条报告都由 agent 来读、整理、找代码、修复。在这里选由谁来干。");
      const chosen=pick ?? S.agent;
      const model=apiModel ?? S.api.model;
      const api={agent:"api",model,...(apiKey ? {key:apiKey} : {})};
      const choose=async body=>{
        if (await call("/agent",body,"agent",force)) Message.success(L("Agent chosen.","已选好模型。"));
      };
      lines=html`<${Radio.Group} style=${{display:"block"}} value=${chosen} onChange=${value=>{
        pick=value;force();
        if (value==="desktop") choose({agent:"desktop"});
      }}>
        ${Line(html`<${Radio} value="desktop" disabled=${isBusy() && busy?.body.agent!=="desktop"}>Codex desktop<//>`,
          L("Uses the Codex app signed in on this computer. No key needed.","用这台电脑上已登录的 Codex，不需要 key。"),
          S.agent==="desktop" ? OK(L("Signed in","已登录")) : null)}
        ${Line(html`<${Radio} value="api" disabled=${isBusy()}>Codex API<//>`,
          L("Uses the official API with your key. Faster when there are many reports.","用官方 API 和你的 key，报告多的时候更快。"),
          html`<${Space} wrap>
            <${Input.Password} style=${{width:220}} placeholder=${S.api.key ? L("Key saved","key 已保存") : "sk-…"}
              disabled=${chosen!=="api" || isBusy()} value=${apiKey} onChange=${value=>{apiKey=value;force();}}/>
            <${Select} style=${{width:190}} placeholder="model" allowCreate=${true} showSearch=${true}
              disabled=${chosen!=="api" || isBusy()} value=${model} onChange=${value=>{apiModel=value ?? "";force();}}
              options=${["gpt-6.2-sol","gpt-6.2-astra","gpt-6.1-sol","gpt-6.1-terra","gpt-6-luna","gpt-5.3-codex"]
                .map(name=>({value:name,label:name}))}/>
            <${Button} size="small" ...${actionState("/agent",api)} disabled=${chosen!=="api" || actionState("/agent",api).disabled}
              onClick=${()=>choose(api)}>${L("Use this key","用这个 key")}<//>
            ${S.agent==="api" && OK()}
          <//>`)}
        ${Line(L("Other agents","其他 agent"),L("More choices later","以后再加"),null,true)}
      <//>`;
    } else {
      description=L("Optional. Connect the game's code and the agent can find the line behind a bug, look ahead, and fix it.",
        "可选。接上游戏代码后，agent 才能找到 bug 背后的那一行、举一反三、修复。");
      lines=[
        Line(repoName(G.repo),G.code ? L(`${G.files} files indexed · read-only`,`已索引 ${G.files} 个文件 · 只读`)
          : L("A folder on this computer or a GitHub repository. Read-only.","这台电脑上的文件夹或一个 GitHub 仓库。只读。"),
          G.code ? OK() : html`<${Space}>
            <${Checkbox} checked=${mapWanted} disabled=${isBusy()} onChange=${value=>{mapWanted=value;force();}}>
              ${L("Build a feature map","建立功能地图")}<//>
            <${Button} type="primary" ...${actionState(gamePath("repo"),{map:mapWanted})} onClick=${async()=>{
              if (await call(gamePath("repo"),{map:mapWanted},null,force)) Message.success(L("Repository connected.","代码仓库已接入。"));
            }}>${L("Connect","去接入")}<//>
          <//>`),
        Line(L("Use another repository","换一个仓库"),
          L("Paste a folder path on this computer or a public GitHub address. Read-only.","粘贴这台电脑上的文件夹路径，或一个公开的 GitHub 地址。只读。"),
          html`<${Space}>
            <${Input} style=${{width:330}} placeholder="https://github.com/owner/repo" disabled=${isBusy()}
              value=${repoSource} onChange=${value=>{repoSource=value;force();}}/>
            <${Button} ...${actionState(gamePath("repo"),{source:repoSource.trim(),map:mapWanted})}
              disabled=${!repoSource.trim() || actionState(gamePath("repo"),{source:repoSource.trim(),map:mapWanted}).disabled}
              onClick=${async()=>{
                if (await call(gamePath("repo"),{source:repoSource.trim(),map:mapWanted},null,force)) {
                  repoSource="";
                  force();
                  Message.success(L("Repository connected.","代码仓库已接入。"));
                }
              }}>${L("Connect","接入")}<//>
          <//>`),
        G.code && Line(L("Feature map","功能地图"),
          L("Read the code once, with rules only, and draw how the files refer to each other. No tokens spent.",
            "用规则把代码读一遍，画出文件之间怎么互相引用。不花额度。"),
          html`<${Switch} checked=${G.fmap} disabled=${isBusy()} onChange=${value=>call(gamePath("repo"),{map:value},null,force)}/>`),
        G.code && Line(L("Find in code","找代码"),L("Let the agent search this repository for the line behind a confirmed issue","让 agent 在仓库里找已确认问题背后的那一行"),html`<${Tag} color="green">${L("On","已开启")}<//>`),
        G.code && Line(L("Recommend a look-ahead","建议举一反三"),L("The agent suggests it; a person decides each time","agent 给建议，每次由人决定"),html`<${Tag} color="green">${L("On","已开启")}<//>`),
        G.code && Line(L("Codex fixes","Codex 修复"),L("On its own branch, in a copy of the repository, without network. Nothing is merged until a person approves.","在它自己的分支、仓库副本里干，不联网。人批准之前什么都不合并。"),html`<${Tag} color="purple">Codex<//>`),
      ];
    }
    return html`${heading(L(...pages[page]))}${intro(description)}
      <div className="pane" style=${{padding:"4px 20px",marginTop:14}}>${lines}</div>
      ${page==="repo" && G.code && !G.fmap && html`<div className="sub" style=${{marginTop:18}}>
        ${L("The feature map is off for this repository. Turn it on above to read the code and draw the graph.",
          "这个仓库没有开功能地图。在上面打开后会把代码读一遍并画出图谱。")}</div>`}
      ${page==="repo" && G.code && S.map?.length>0 && (()=>{
        const hits=S.issues.reduce((found,issue)=>{
          const file=issue.code?.origin?.file;
          if (file) (found[file] || (found[file]=[])).push(issue);
          return found;
        },{});
        const openIssue=issue=>{current().sel=issue.id;current().filter="all";tab=null;go("issues");force();};
        const total=S.map.reduce((sum,entry)=>sum+entry.lines,0);
        const refs=S.map.reduce((sum,entry)=>sum+entry.links.length,0);
        return html`
        <div className="sec">${L("Feature map","功能地图")}</div>
        <div className="sub">${L("How a player's words find their way to a file. Built from the code itself: no tokens spent.",
          "玩家说的话怎么找到对应的文件。直接从代码里读出来，不花额度。")}</div>
        <div className="pane" style=${{padding:"16px 20px",marginTop:14}}>
          <div className="fn"><code className="fr">${repoName(G.repo)}</code>
            <span className="sub g">${L(`${S.map.length} files · ${total} lines · ${refs} references`,
              `${S.map.length} 个文件 · ${total} 行 · ${refs} 处引用`)}</span>
            <${Radio.Group} type="button" size="small" value=${mapView} onChange=${value=>{mapView=value;force();}}>
              <${Radio} value="graph">${L("Graph","图谱")}<//>
              <${Radio} value="tree">${L("Tree","目录树")}<//>
            <//></div>
          ${mapView==="graph"
            ? html`<${MapGraph} key=${lang+":"+G.id+":"+G.repo} entries=${S.map} hits=${hits} open=${openIssue}
                sig=${[lang,G.repo,S.map.length,refs,Object.keys(hits).join()].join("|")}/>`
            : mapNode(mapTree(S.map),hits,openIssue,S.map.length<=60)}
        </div>`;
      })()}
      ${!G.ran && html`<div style=${{marginTop:14}}>
        <${Button} onClick=${()=>go("inbox")}>${L("← Back to Start here","← 回到“从这里开始”")}<//>
      </div>`}`;
  }

  function summaryPage(force) {
    const all=issues(), fixed=all.filter(i=>i.state===5);
    const told=i=>i.reports.filter((_,player)=>i.sent[`${player}-3`]).length;
    const stats=[
      [L("Reports received","收到的报告"),S.reports.length],
      [L("Issues","问题"),all.length],
      [L("Fixed","已修好"),fixed.length,"rgb(var(--green-6))"],
      [L("Players told it is fixed","已通知修好的玩家"),fixed.reduce((count,i)=>count+told(i),0)],
      [L("Bugs found before any player","抢在玩家前面找到的"),all.filter(i=>i.found).length,"rgb(var(--purple-6))"],
    ];
    const columns=[
      {title:L("Issue","问题"),render:(_,i)=>html`<${Space}>${Pri(i.pri)}
        <${arco.Link} onClick=${()=>{current().sel=i.id;current().filter="all";tab=null;go("issues");force();}}>${i.title}<//>
      <//>`},
      {title:L("Reports","报告"),width:90,render:(_,i)=>i.reports.length || "—"},
      {title:L("Fixed by","谁修的"),width:210,render:(_,i)=>fixedBy(i.fixedBy) || "—"},
      {title:L("How it was found","怎么发现的"),width:190,render:(_,i)=>i.found
        ? html`<${Tag} color="purple">${L(`Look-ahead from ${i.found}`,`举一反三，来自 ${i.found}`)}<//>`
        : L("Player reports","玩家报告")},
      {title:L("Players told","通知玩家"),width:120,render:(_,i)=>i.reports.length ? `${told(i)} / ${i.reports.length}` : "—"},
    ];
    const accuracy=S.accuracy;
    const bars=accuracy && [
      [L("Merges it got right","自动归并的正确率"),
        L(`${accuracy.wrong} wrong merges`,accuracy.wrong ? `归错 ${accuracy.wrong} 对` : "没有归错"),accuracy.right,"rgb(var(--green-6))"],
      [L("Found without help","不靠人找回的"),
        L("The rest goes to a person","其余交给人确认"),accuracy.alone,"rgb(var(--arcoblue-6))"],
      [L("Found after a person confirms","人确认之后找回的"),
        L(`${accuracy.found} of ${accuracy.total} matching pairs`,`${accuracy.total} 对里找回 ${accuracy.found} 对`),accuracy.confirmed,"rgb(var(--green-6))"],
    ];
    return html`
      ${heading(L("Summary","汇总"))}
      ${intro(L("What has been dealt with so far, and how far the product can be trusted.","到现在处理了什么，以及这个产品有多可信。"))}
      <div className="band">${stats.map(([label,value,color])=>html`<div key=${label}>
        <${Statistic} title=${label} value=${value} styleValue=${color ? {color} : undefined}/>
      </div>`)}</div>
      <div className="sec" style=${{marginTop:8}}>${L("Dealt with","已处理")}</div>
      <div className="pane grow" style=${{padding:"6px 0"}}>
        <${Table} size="small" pagination=${false} rowKey="id" scroll=${{x:760}} data=${fixed} columns=${columns}
          noDataElement=${empty(L("Nothing has been fixed yet.","还没有修好的问题。"))}/>
      </div>
      ${accuracy && html`<div className="plain">
        <div className="sec">${L("Grouping accuracy","归组准确率")}</div>
        <div className="sub">${L(
          `Tested on ${accuracy.reports} real bug reports from an open-source game that people had already sorted by hand.`,
          `测试用的是一款开源游戏的 ${accuracy.reports} 条真实 bug 报告，事先有人工分好的答案。`)}</div>
        ${bars.map(([question,note,percent,color])=>html`<div className="bar3" key=${question}>
          <div>${question}<div className="sub">${note}</div></div>
          <${Progress} percent=${percent} color=${color} showText=${false}/><b style=${{textAlign:"right"}}>${percent}%</b>
        </div>`)}
      </div>`}
    `;
  }

  function App() {
    const [,force]=React.useReducer(x=>x+1,0);
    const ticking = S && isBusy();
    const pollEvery = S && (S.running || working() ? 2000 : page==="replies" ? 5000 : 0);
    React.useEffect(()=>{
      const hashChanged=()=>{readHash();force();};
      window.addEventListener("hashchange",hashChanged);
      window.addEventListener("resize",force);
      poll(force);
      return ()=>{
        window.removeEventListener("hashchange",hashChanged);
        window.removeEventListener("resize",force);
      };
    },[]);
    React.useEffect(()=>{
      if (!pollEvery) return;
      const timer=setInterval(()=>poll(force),pollEvery);
      return ()=>clearInterval(timer);
    },[pollEvery]);
    React.useEffect(()=>{
      if (!ticking) return;
      const timer=setInterval(force,1000);
      return ()=>clearInterval(timer);
    },[ticking]);
    if (!S) return null;
    const collapsed=window.innerWidth<1180;
    const fill=["issues","replies","summary"].includes(page) || (page==="inbox" && G.ran);
    const content=page==="inbox" ? inbox(force) : page==="issues" ? issuesPage(force)
      : page==="replies" ? repliesPage(force) : page==="summary" ? summaryPage(force) : setup(force);
    return html`<${Layout} className="shell" hasSider>
      <${Layout.Sider} className="sider" width=${sideW || 224} collapsed=${collapsed} collapsedWidth=${60}>
        <div className=${collapsed ? "brand collapsed" : "brand"}><span className="mark"><i/><i/><i/><i/></span>${!collapsed && "Bug Rojak"}</div>
        ${menu(collapsed)}
      <//>
      <div className="main">
        ${!collapsed && grip(true,force)}${topBar(force)}${waitBar()}
        <div className=${fill ? "page fill" : "page"}><div className="wrap" key=${S.cur+":"+page}>${content}</div></div>
      </div>
    <//>`;
  }

  ReactDOM.createRoot(document.getElementById("root")).render(html`<${App}/>`);
})();
