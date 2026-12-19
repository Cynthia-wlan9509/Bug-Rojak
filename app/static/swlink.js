(() => {
  const {Tag,Button,Table,Badge,Space,Switch,Tabs,Statistic,Empty,Message,Radio,Input}=arco;
  // Module-level state (demo only: in memory, nothing is persisted or sent).
  let src=null, S=null, tab="persona", orderInput="AFD-DEMO-0042", deviceInput="DEMO-7E7E-0001";
  let orderResult=null, codeResult=null, openPlayers=[], approved={}, rejected={}, autoReply={};
  const modes=[["ignore","Ignore","不理"],["draft","Draft only","只起草"],["auto","Auto-reply","自动回复"]];
  const typeColor={reply:"arcoblue",release:"green",tag:"orangered"};
  const typeText={reply:["Reply","回复"],release:["Release note","发版通知"],tag:["Tag reply","标签回复"]};

  function init(data) {
    if (src === data) return;
    src = data;
    S = JSON.parse(JSON.stringify(data));
    tab = "persona"; orderResult = null; codeResult = null;
    openPlayers = []; approved = {}; rejected = {};
    autoReply = {};
    S.workspaces.forEach(w => { autoReply[w.game] = !!w.tags_auto_reply; });
  }

  function tx(L, v) { return v && typeof v === "object" ? L(v.en, v.zh) : v; }

  function runOrder(L) {
    const id = orderInput.trim();
    const o = S.supporters.orders.find(x => x.order === id);
    if (!o) { orderResult = {kind:"warn", text:L("No such order. Nothing was granted.","查不到这个订单，没有发身份组。")}; return; }
    if (o.claimed) {
      orderResult = {kind:"warn", text:L("This order was already claimed. The owner has been notified.","这个订单已被认领，已通知群主。")};
      S.audit.unshift({when:"now", actor:"bot", event:"claim conflict", target:id});
      return;
    }
    const plan = S.supporters.plans.find(p => p.plan === o.plan);
    const role = plan ? plan.role : "Supporter";
    o.claimed = true;
    S.supporters.claims.push({order:id, player:S.codes.demo_player, plan:o.plan, role, when:"today"});
    S.audit.unshift({when:"now", actor:"bot", event:"claim order", target:id});
    orderResult = {kind:"ok", text:L(`Order checked, role ${role} granted.`,`已核对，发身份组 ${role}。`)};
  }

  function runCode(L) {
    const dev = deviceInput.trim();
    if (!dev) { codeResult = {kind:"warn", text:L("Enter a device code first.","先填本机码。")}; return; }
    const mine = S.codes.issued.filter(x => x.player === S.codes.demo_player);
    const same = S.codes.issued.find(x => x.device === dev);
    if (same) { codeResult = {kind:"ok", text:L(`Same device, same code returned: ${same.code}`,`同一台设备，返回同一个码：${same.code}`)}; return; }
    if (mine.length >= S.codes.per_player_limit) {
      codeResult = {kind:"warn", text:L(`Refused: the limit is ${S.codes.per_player_limit} devices per player.`,`已拒绝：每人最多 ${S.codes.per_player_limit} 台设备。`)};
      return;
    }
    const code = "SWL-DEMO-NEW" + String(S.codes.issued.length + 1).padStart(2, "0") + "-" + String(mine.length + 1).padStart(4, "0");
    S.codes.issued.push({device:dev, player:S.codes.demo_player, code, game:"Sky Island", when:"today"});
    S.audit.unshift({when:"now", actor:"bot", event:"code issued", target:dev});
    codeResult = {kind:"ok", text:L(`New device, code issued: ${code}`,`新设备，已发码：${code}`)};
  }

  let html0 = null;

  window.brSwlink = function(ctx) {
    const {html,L,force,data}=ctx;
    html0 = r => html`<div className=${"sw-result "+r.kind}>${r.text}</div>`;
    if (!data) return html`<div className="sw-page"><${Empty} description=${L("No SWLink demo data loaded.","没有加载 SWLink 演示数据。")}/></div>`;
    init(data);
    const demoTag = html`<${Tag} color="gray" bordered>${L("Sample data on this page · the live bot is not touched","本页为示例数据 · 不会动到正在运行的机器人")}<//>`;
    const pending = S.queue.filter(q => !approved[q.id] && !rejected[q.id]).length;

    const head = html`<div className="sw-head">
      <div className="sw-title">${L("SWLink · Community loop","SWLink · 社区闭环")} ${demoTag}</div>
      <div className="sw-sub">${L("SWLink is our own community bot, running live for our games in our Discord server on this same machine. Bug Rojak fixes the code; SWLink runs the community around it — reports in, approved fixes out, every player hears back.","SWLink 是我们自己的社区机器人，已经在我们的 Discord 群里为自家游戏实际运行，就跑在这台服务器上。Bug Rojak 负责修代码，SWLink 负责代码之外的社区：报告进来、批准后的修复出去、每个玩家都收到回音。")}</div>
      <div className="sw-stats">
        <${Statistic} title=${L("Personas","人设")} value=${S.personas.length}/>
        <${Statistic} title=${L("Supporters","支持者")} value=${S.supporters.claims.length}/>
        <${Statistic} title=${L("Awaiting approval","待审批")} value=${pending}/>
        <${Statistic} title=${L("Games managed","管理的游戏")} value=${S.workspaces.length}/>
      </div>
    </div>`;

    const setMode = (p, c, v) => { c.mode = v; force(); };

    const personaTab = html`<div>
      <div className="sw-note">
        <${Tag} color="green">${L("Max 60 replies per hour","每小时最多 60 条")}<//>
        <${Tag} color="green">${L("Safety section is appended by the program; a persona cannot change it","安全段由程序追加，人设改不掉")}<//>
      </div>
      <div className="sw-cards">
        ${S.personas.map(p => html`<div className="sw-card" key=${p.id}>
          <div className="sw-card-h"><b>${p.name}</b><${Tag} bordered>${p.model}<//></div>
          <div className="sw-muted">${tx(L,p.description)}</div>
          <div className="sw-chans">
            ${p.channels.map(c => html`<div className="sw-chan" key=${c.id}>
              <span className="sw-chan-n">${c.name}</span>
              <${Radio.Group} type="button" size="mini" value=${c.mode} onChange=${v=>setMode(p,c,v)}>
                ${modes.map(([k,en,zh]) => html`<${Radio} key=${k} value=${k}>${L(en,zh)}<//>`)}
              <//>
            </div>`)}
          </div>
        </div>`)}
      </div>
      <div className="sw-label">${L("Example safety section (read-only)","示例安全段（只读）")}</div>
      <div className="sw-ro">${tx(L,S.safety_text)}</div>
    </div>`;

    const claimCols = [
      {title:L("Order","订单"), dataIndex:"order"},
      {title:L("Player","玩家"), dataIndex:"player"},
      {title:L("Plan","套餐"), dataIndex:"plan"},
      {title:L("Role","身份组"), dataIndex:"role"},
      {title:L("When","时间"), dataIndex:"when"},
    ];
    const codeCols = [
      {title:L("Device","本机码"), dataIndex:"device"},
      {title:L("Player","玩家"), dataIndex:"player"},
      {title:L("Code","授权码"), dataIndex:"code"},
      {title:L("Game","游戏"), dataIndex:"game"},
      {title:L("When","时间"), dataIndex:"when"},
    ];
    const supTab = html`<div>
      <div className="sw-note">${demoTag}
        <span className="sw-muted">${L("One order can be claimed once; conflicts notify the owner. The same device always gets the same code; each player has a device limit.","同一订单只能认领一次，冲突时通知群主；同一设备重复申请返回同一个码，每人限台数。")}</span></div>
      <div className="sw-two">
        <div className="sw-card">
          <div className="sw-card-h"><b>${L("Player DMs an order number","玩家私信订单号")}</b></div>
          <div className="sw-form">
            <${Input} value=${orderInput} onChange=${v=>{orderInput=v;force();}} placeholder="AFD-DEMO-0042"/>
            <${Button} type="primary" onClick=${()=>{runOrder(L);force();}}>${L("Send DM","发送私信")}<//>
          </div>
          ${orderResult && html0(orderResult)}
          <div className="sw-muted">${L("Try AFD-DEMO-0042 twice, then AFD-DEMO-0001.","试试 AFD-DEMO-0042 点两次，再试 AFD-DEMO-0001。")}</div>
          <div className="sw-label">${L("Plan → role","套餐 → 身份组")}</div>
          <${Space} wrap>${S.supporters.plans.map(p=>html`<${Tag} key=${p.plan} bordered>${p.plan} → ${p.role}<//>`)}<//>
        </div>
        <div className="sw-card">
          <div className="sw-card-h"><b>${L("Player DMs a device code","玩家私信本机码")}</b></div>
          <div className="sw-form">
            <${Input} value=${deviceInput} onChange=${v=>{deviceInput=v;force();}} placeholder="DEMO-0A1B-2C3D"/>
            <${Button} type="primary" onClick=${()=>{runCode(L);force();}}>${L("Send DM","发送私信")}<//>
          </div>
          ${codeResult && html0(codeResult)}
          <div className="sw-muted">${L(`Limit: ${S.codes.per_player_limit} devices per player. Try DEMO-0A1B-2C3D (same code), then two new ones (second is refused).`,`上限：每人 ${S.codes.per_player_limit} 台。试试 DEMO-0A1B-2C3D（返回同一个码），再连发两个新码（后一个被拒绝）。`)}</div>
        </div>
      </div>
      <div className="sw-label">${L("Claims","认领记录")}</div>
      <${Table} size="small" rowKey="order" pagination=${false} columns=${claimCols} data=${S.supporters.claims}/>
      <div className="sw-label">${L("Issued codes","发码记录")}</div>
      <${Table} size="small" rowKey="device" pagination=${false} columns=${codeCols} data=${S.codes.issued}/>
      <div className="sw-label">${L("Welcome DM","入群欢迎")}</div>
      <div className="sw-muted">${L("The welcome DM is sent once per member.","入群欢迎私信每人只发一次。")}</div>
    </div>`;

    const roleColor = {Patron:"purple", "Supporter+":"green", Supporter:"green"};
    const playerCols = [
      {title:L("Player","玩家"), dataIndex:"name"},
      {title:L("Role","身份组"), dataIndex:"role", render:v=>html`<${Tag} color=${roleColor[v]||"gray"}>${v}<//>`},
      {title:L("Claims","认领"), dataIndex:"claims"},
      {title:L("Codes","码数"), dataIndex:"codes"},
      {title:L("DMs","私信"), dataIndex:"dms"},
      {title:L("Latest bug thread","最近 bug 帖"), dataIndex:"latest_bug", ellipsis:true},
    ];
    const expand = p => html`<div className="sw-exp">
      <div><b>${L("Claims","认领")}</b>: ${p.claim_list.length ? p.claim_list.join(", ") : "—"}</div>
      <div><b>${L("Codes","码")}</b>: ${p.code_list.length ? p.code_list.join(", ") : "—"}</div>
      <div><b>${L("DMs","私信")}</b>: ${p.dm_log.map((d,i)=>html`<div key=${i} className="sw-dm">· ${tx(L,d)}</div>`)}</div>
      <div><b>${L("Bug threads","bug 帖")}</b>: ${p.bugs.join(", ")}</div>
    </div>`;
    const playersTab = html`<div>
      <div className="sw-note">
        <span className="sw-muted">${L("Player overview: what each person claimed, how many codes, DM summary. DMs can be forwarded to the owner, or handed to your own script.","玩家总览：每人认领了什么、发过几个码、私信汇总。私信可转给群主，也可让自家脚本接管。")}</span>
        <${Tag} bordered>${L("Forward DM to owner","私信转给群主")}<//>
        <${Tag} bordered>${L("Script takes over DMs","脚本接管私信")}<//>
      </div>
      <${Table} size="small" rowKey="name" pagination=${false} columns=${playerCols} data=${S.players}
        expandedRowRender=${expand} expandedRowKeys=${openPlayers}
        onExpandedRowsChange=${keys=>{openPlayers=keys;force();}}
        onRow=${r=>({onClick:()=>{openPlayers=openPlayers.includes(r.name)?openPlayers.filter(k=>k!==r.name):[...openPlayers,r.name];force();}})}/>
    </div>`;

    const flow = [
      ["Player posts","玩家发帖"], ["Tag auto-reply","打标签自动回复"], ["Bug Rojak fixes the code","进 Bug Rojak 修代码"],
      ["Release","发版"], ["One note per reporter","每位报告人一条通知"],
    ];
    const decide = (q, ok) => {
      if (ok) { approved[q.id] = true; Message.success(L("Approved. A human sends it.","已批准，由人发出。")); S.audit.unshift({when:"now", actor:"owner", event:"approve", target:q.id}); }
      else { rejected[q.id] = true; Message.info(L("Rejected.","已驳回。")); S.audit.unshift({when:"now", actor:"owner", event:"reject", target:q.id}); }
      force();
    };
    const queueItem = q => html`<div className="sw-q" key=${q.id}>
      <div className="sw-q-h">
        <${Tag} color=${typeColor[q.type]}>${L(typeText[q.type][0], typeText[q.type][1])}<//>
        <b>${q.player}</b> <${Tag} bordered>${q.lang}<//>
        <span className="sw-muted">${q.source}</span>
      </div>
      <div className="sw-draft">${q.draft}</div>
      <div className="sw-q-b">
        ${approved[q.id] ? html`<${Tag} color="green">${L("Approved · sent by a human","已批准 · 由人发出")}<//>`
          : rejected[q.id] ? html`<${Tag} color="gray">${L("Rejected","已驳回")}<//>`
          : html`<${Space}>
              <${Button} type="primary" size="small" onClick=${()=>decide(q,true)}>${L("Approve","批准")}<//>
              <${Button} size="small" onClick=${()=>decide(q,false)}>${L("Reject","驳回")}<//>
            <//>`}
      </div>
    </div>`;
    const tagCols = [
      {title:L("Tag","标签"), dataIndex:"tag", render:v=>html`<${Tag} color="orangered">${v}<//>`},
      {title:L("Reply template","回复模板"), render:(_, r)=>tx(L,r.reply)},
      {title:L("Once per post per tag","每帖每标签只回一次"), render:()=>html`<${Badge} status="success" text=${L("on","开")}/>`},
    ];
    const ledgerCols = [
      {title:L("Thread","帖子"), dataIndex:"title", ellipsis:true},
      {title:L("Reporter","报告人"), dataIndex:"reporter"},
      {title:L("Game","游戏"), dataIndex:"game"},
      {title:L("Tags","标签"), render:(_, r)=>r.tags.map(t=>html`<${Tag} key=${t} bordered>${t}<//>`)},
      {title:L("Status","状态"), dataIndex:"status"},
      {title:L("Bug Rojak issue","Bug Rojak 问题"), dataIndex:"issue", render:v=>html`<${Tag} color="arcoblue">${v}<//>`},
    ];
    const loopTab = html`<div>
      <div className="sw-flow">
        ${flow.map(([en,zh],i)=>html`<div className="sw-step" key=${i}>
          <span className=${"sw-step-n"+(i===2?" br":"")}>${i+1}</span><span>${L(en,zh)}</span>
          ${i<flow.length-1 && html`<span className="sw-arrow">→</span>`}
        </div>`)}
      </div>
      <div className="sw-label">${L("Approval queue","待审批队列")} ${demoTag}</div>
      <div className="sw-muted">${L("The agent can only propose. Approving and sending are done by a human.","agent 只能提议，批准和发送只能由人做。")}</div>
      <div className="sw-queue">${S.queue.map(queueItem)}</div>
      <div className="sw-label">${L("Tag auto-replies","标签自动回复")}</div>
      <${Table} size="small" rowKey="tag" pagination=${false} columns=${tagCols} data=${S.tag_replies}/>
      <div className="sw-label">${L("Triage ledger","分诊台账")}</div>
      <${Table} size="small" rowKey="title" pagination=${false} columns=${ledgerCols} data=${S.ledger}/>
    </div>`;

    const safeTab = html`<div>
      <div className="sw-label">${L("One bot, several games (workspaces)","一个机器人，多款游戏（工作区）")}</div>
      <div className="sw-cards">
        ${S.workspaces.map(w=>html`<div className="sw-card" key=${w.game}>
          <div className="sw-card-h"><b>${w.game}</b><${Tag} bordered>${w.folder}<//></div>
          <div className="sw-muted">${L("Forums","论坛")}: ${w.forums.join(", ")}</div>
          <div className="sw-muted">${L("Supporter role","支持者身份组")}: ${w.supporter_role} · ${L("code limit","发码上限")}: ${w.code_limit}</div>
          <div className="sw-form">
            <${Switch} size="small" checked=${!!autoReply[w.game]} onChange=${v=>{autoReply[w.game]=v;force();}}/>
            <span>${L("Tag auto-reply","标签自动回复")}</span>
          </div>
        </div>`)}
      </div>
      <div className="sw-label">${L("MCP tools: propose only, no send tool","MCP 工具：只能提议，没有发送工具")}</div>
      <${Space} wrap>${S.mcp_tools.map(t=>html`<${Tag} key=${t} color=${t.startsWith("propose")?"green":"gray"} bordered>${t}<//>`)}<//>
      <div className="sw-muted">${L("The tool list is pinned by a test; none of them sends a message or approves a proposal.","工具清单由测试锁定；没有一个能发消息或批准提议。")}</div>
      <div className="sw-label">${L("Audit log (events.jsonl)","审计日志（events.jsonl）")}</div>
      <${Table} size="small" rowKey=${(r)=>r.when+r.event+r.target} pagination=${false} data=${S.audit.slice(0,8)} columns=${[
        {title:L("When","时间"), dataIndex:"when"}, {title:L("Actor","谁"), dataIndex:"actor"},
        {title:L("Event","事件"), dataIndex:"event"}, {title:L("Target","对象"), dataIndex:"target", ellipsis:true}]}/>
    </div>`;

    const panes = [
      ["persona", L("Personas","人设"), personaTab],
      ["supporters", L("Supporters & codes","支持者与发码"), supTab],
      ["players", L("Players","玩家管理"), playersTab],
      ["loop", L("Feedback loop","反馈闭环"), loopTab],
      ["safety", L("Safety & games","安全与多游戏"), safeTab],
    ];
    return html`<div className="sw-page">
      ${head}
      <${Tabs} activeTab=${tab} onChange=${k=>{tab=k;force();}}>
        ${panes.map(([k,title,body])=>html`<${Tabs.TabPane} key=${k} title=${title}>${tab===k ? body : null}<//>`)}
      <//>
    </div>`;
  };
})();
