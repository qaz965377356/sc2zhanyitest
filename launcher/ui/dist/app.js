const state = {
  data: null,
  activeTab: "spire",
  campaignFilter: "all",
  selectedNodeId: "",
};

const $ = (id) => document.getElementById(id);

let toastTimer = null;
function showToast(msg, isErr = false) {
  const el = $("toast");
  el.textContent = msg;
  el.className = "toast" + (isErr ? " err" : "");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 3400);
}

async function apiGet(path) {
  const r = await fetch(path, { cache: "no-store" });
  const j = await r.json();
  if (!r.ok || j.ok === false) throw new Error(j.error || `HTTP ${r.status}`);
  return j;
}

async function apiPost(path, body = {}) {
  const r = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const j = await r.json();
  if (!r.ok || j.ok === false) throw new Error(j.error || `HTTP ${r.status}`);
  return j;
}

function findMission(id) {
  return (state.data?.catalog?.missions || []).find((m) => m.id === id) || null;
}

function findRelic(id) {
  return (state.data?.catalog?.relics || []).find((r) => r.id === id) || null;
}

function findMutator(id) {
  return (state.data?.catalog?.mutators || []).find((m) => m.id === id) || null;
}

function findMechanic(id) {
  return (state.data?.catalog?.mechanics || []).find((m) => m.id === id) || null;
}

function findSpecialMechanic(id) {
  return (state.data?.catalog?.specialMechanics || []).find((m) => m.id === id) || null;
}

function findThreatTier(level) {
  return (state.data?.catalog?.threatTiers || []).find((t) => t.level === level) || null;
}

function effectiveCost(base, isHalf = false) {
  if (!base || base <= 0) return 0;
  const mult = (isHalf ? 0.5 : 1) * (state.data?.profile?.discountActive ? 0.8 : 1);
  return Math.max(10, Math.round(base * mult));
}

function renderTopbar() {
  const { version, profile, sc2, content, launch } = state.data;
  const run = profile.run || {};
  const draft = run.draft || {};
  const freeCnt = draft.freeRerolls || 0;

  $("verTag").textContent = `v${version}`;
  $("creditsVal").textContent = profile.credits;
  $("supplyVal").textContent = profile.effectiveSupplyCap;
  $("relicCountVal").textContent = (run.relics || []).length;
  $("freeRerollVal").textContent = freeCnt;
  $("discountPill").classList.toggle("hidden", !profile.discountActive);

  const sc2Dot = $("sc2Dot");
  const sc2Label = $("sc2Label");
  if (!sc2.found) {
    sc2Dot.className = "dot err";
    sc2Label.textContent = "未找到 SC2";
  } else if (!content.installed) {
    sc2Dot.className = "dot warn";
    sc2Label.textContent = `SC2 ${sc2.version} · 需同步`;
  } else {
    sc2Dot.className = "dot ok";
    sc2Label.textContent = `SC2 ${sc2.version} · 已就绪 (${content.mapsReady}/${content.mapsTotal})`;
  }

  const lDot = $("launchDot");
  const lLabel = $("launchLabel");
  const mapStatus = {
    idle: ["", "待命"],
    launching: ["warn", `启动中 · ${launch.missionName}`],
    running: ["ok", `战斗中 · ${launch.missionName}`],
    ended: ["ok", `上局结算(${launch.lastOutcome || "结束"})`],
    failed: ["err", "启动失败"],
  }[launch.status] || ["", launch.status];
  lDot.className = "dot " + mapStatus[0];
  lLabel.textContent = mapStatus[1];
}

function renderRelicModal() {
  const run = state.data?.profile?.run || {};
  const pending = run.pendingRelicDraft || [];
  const modal = $("relicModal");
  if (!pending.length) {
    modal.classList.add("hidden");
    return;
  }
  modal.classList.remove("hidden");
  const grid = $("relicDraftGrid");
  grid.innerHTML = "";
  for (const rid of pending) {
    const r = findRelic(rid);
    if (!r) continue;
    const rarityLabel = { common: "普通遗物", rare: "稀有遗物", epic: "史诗遗物" }[r.rarity] || r.rarity;
    const card = document.createElement("button");
    card.className = `relic-pick-card ${r.rarity}`;
    card.innerHTML = `
      <div class="relic-pick-icon">${r.icon}</div>
      <div class="relic-rarity ${r.rarity}">${rarityLabel}</div>
      <div class="relic-pick-name">${r.name}</div>
      <p class="relic-pick-desc">${r.desc}</p>
      <span class="btn btn-gold" style="margin-top:auto">收入行囊</span>
    `;
    card.onclick = async () => {
      try {
        const res = await apiPost("/api/relic/pick", { relicId: r.id });
        showToast(res.message);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
    grid.appendChild(card);
  }
}

function renderRelicBars() {
  const ownedIds = state.data?.profile?.run?.relics || [];
  for (const barId of ["spireRelicBar", "armoryRelicBar"]) {
    const bar = $(barId);
    if (!ownedIds.length) {
      bar.classList.add("hidden");
      bar.innerHTML = "";
      continue;
    }
    bar.classList.remove("hidden");
    bar.innerHTML = `<span class="relic-bar-title">本轮已持遗物 (${ownedIds.length})：</span>` + ownedIds.map((rid) => {
      const r = findRelic(rid);
      if (!r) return "";
      return `<span class="relic-chip ${r.rarity}" title="${r.desc}">${r.icon} ${r.name}</span>`;
    }).join("");
  }
}

// 节点百分比坐标（8 层 × 3 泳道，Floor 1 在底，Floor 8 在顶）
function nodePercentPos(node) {
  const y = 93 - (node.floor - 1) * (86 / 7);
  const laneX = { 0: 19, 1: 50, 2: 81 };
  const x = node.floor === 8 ? 50 : (laneX[node.lane] ?? 50);
  return { x, y };
}

function renderSpire() {
  const { profile, catalog, launch, content } = state.data;
  const run = profile.run;
  $("runSeedTag").textContent = `Seed #${run.seed}${run.cleared ? " · ★ 远征凯旋!" : ` · 第 ${run.currentFloor}/8 层`}`;

  const buffBadge = $("runBuffBadge");
  const buffs = [];
  if (run.nextStartVetXP >= 1800) buffs.push("下关出厂 ★★精英");
  else if (run.nextStartVetXP >= 700) buffs.push("下关出厂 ★老兵");
  if ((run.nextAllyBoost || 0) >= 2) buffs.push("下关友军超载(+50%)");
  else if ((run.nextAllyBoost || 0) === 1) buffs.push("下关友军强化(+35%)");
  if (run.nextForcedContract) buffs.push(`下关附加契约(${run.nextForcedContract})`);
  if (buffs.length) {
    buffBadge.textContent = buffs.join(" | ");
    buffBadge.classList.remove("hidden");
  } else {
    buffBadge.classList.add("hidden");
  }

  const nodes = run.nodes || [];
  if (!state.selectedNodeId || !nodes.some((n) => n.id === state.selectedNodeId)) {
    const firstAvail = nodes.find((n) => n.status === "available") || nodes[0];
    state.selectedNodeId = firstAvail ? firstAvail.id : "";
  }

  const svg = $("spireSvg");
  const nodeMap = Object.fromEntries(nodes.map((n) => [n.id, n]));
  let linesHtml = "";
  for (const n of nodes) {
    const p1 = nodePercentPos(n);
    for (const nextId of n.next || []) {
      const target = nodeMap[nextId];
      if (!target) continue;
      const p2 = nodePercentPos(target);
      let stroke = "rgba(94, 155, 255, 0.24)";
      let width = "2";
      if (n.status === "completed" && (target.status === "completed" || target.status === "available")) {
        stroke = "#34d399";
        width = "3.5";
      } else if (n.status === "available") {
        stroke = "rgba(56, 189, 248, 0.65)";
        width = "2.5";
      }
      linesHtml += `<line x1="${p1.x}%" y1="${p1.y}%" x2="${p2.x}%" y2="${p2.y}%" stroke="${stroke}" stroke-width="${width}" stroke-dasharray="${n.status === "locked" ? "5 5" : ""}" />`;
    }
  }
  svg.innerHTML = linesHtml;

  const stage = $("spireNodes");
  stage.innerHTML = "";
  for (const n of nodes) {
    const pos = nodePercentPos(n);
    const m = n.missionId ? findMission(n.missionId) : null;
    const typeLabel = {
      combat: m ? `${m.campaignCode} 战区` : "战区",
      elite: "高危精英",
      chest: "遗物宝箱",
      event: "战术事件",
      shop: "黑市商店",
      camp: "整备营地",
      boss: "终极决战",
    }[n.type] || n.type;

    const statusText = { available: "可选", completed: "完成", locked: "未至", skipped: "跳过" }[n.status] || n.status;
    const btn = document.createElement("button");
    btn.className = `s-node type-${n.type} ${n.status} ${n.eliteRisk ? "risk" : ""} ${state.selectedNodeId === n.id ? "selected" : ""}`;
    btn.style.left = `${pos.x}%`;
    btn.style.top = `${pos.y}%`;

    const mutBadges = (n.mutators || []).map((mid) => {
      const mt = findMutator(mid);
      return mt ? `<span class="mut-mini ${mt.polarity}">${mt.name}</span>` : "";
    }).join("");
    const mechBadges = [
      n.specialMechanic ? (() => {
        const sm = findSpecialMechanic(n.specialMechanic);
        return sm ? `<span class="mut-mini special">★${sm.name}</span>` : "";
      })() : "",
      ...(n.mechanics || []).map((mcid) => {
        const mc = findMechanic(mcid);
        if (!mc) return "";
        const isHaz = mc.polarity === "hazard";
        return `<span class="mut-mini ${isHaz ? "hazard" : "mech"}">${isHaz ? "⚠" : ""}${mc.name}</span>`;
      }),
    ].join("");

    let subHtml = "";
    if (n.type === "chest") subHtml = `+${n.rewardCredits}军费 · 遗物3选1`;
    else if (n.type === "event") subHtml = "随机战术抉择";
    else if (n.type === "shop") subHtml = "打折遗物 / 精锐 / 科技";
    else if (n.type === "camp") subHtml = "特训升星 / 补给刷新";
    else {
      const parts = [];
      if (m?.terranSwapped) parts.push("泰伦换装");
      if (m?.hasAlly) parts.push("🤝有友军");
      if (n.bonusPct) parts.push(`+${n.bonusPct}%军费`);
      if (n.grantsRelic) parts.push("掉遗物");
      subHtml = parts.join(" · ") || "常规战区";
    }

    btn.innerHTML = `
      <div class="s-node-top">
        <span class="s-type ${n.type}">${typeLabel}</span>
        <span>F${n.floor} · ${statusText}</span>
      </div>
      <div class="s-title">${n.title}</div>
      <div class="s-sub">${subHtml}</div>
      ${(mutBadges || mechBadges) ? `<div class="mut-mini-row">${mutBadges}${mechBadges}</div>` : ""}
    `;
    btn.onclick = () => {
      state.selectedNodeId = n.id;
      renderSpire();
    };
    stage.appendChild(btn);
  }

  const sel = nodeMap[state.selectedNodeId];
  const detail = $("nodeDetailCard");
  const busy = launch.status === "launching" || launch.status === "running";

  if (!sel) {
    detail.innerHTML = `<h3>节点战术简报</h3><p class="muted">请选择星图上的节点。</p>`;
  } else if (sel.type === "chest") {
    detail.innerHTML = `
      <h3>📦 ${sel.title}</h3>
      <p class="muted">第 ${sel.floor} 层遗物密匣。开启后立刻获得 <strong style="color:var(--gold)">+${sel.rewardCredits} 军费</strong>，并触发「遗物 3 选 1」！</p>
      <div style="margin-top:14px">
        <button class="btn btn-gold" style="width:100%" id="btnOpenChest" ${sel.status !== "available" ? "disabled" : ""}>
          ${sel.status === "completed" ? "已领取遗物密匣" : sel.status === "available" ? `开启密匣 (+${sel.rewardCredits}军费 + 遗物)` : "尚未抵达该节点"}
        </button>
      </div>
    `;
    if (sel.status === "available") {
      $("btnOpenChest").onclick = async () => {
        try {
          const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id });
          showToast(res.message);
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
    }
  } else if (sel.type === "shop") {
    const stock = sel.shopStock || [];
    detail.innerHTML = `
      <h3>🛒 ${sel.title}</h3>
      <p class="muted">第 ${sel.floor} 层黑市军火商。抵达后可任意购买打折货物，采购完毕点击「离开商店」推进路线。</p>
      <div id="shopStockWrap" class="shop-stock-wrap"></div>
      <div style="margin-top:12px">
        <button class="btn btn-primary" style="width:100%" id="btnLeaveShop" ${sel.status !== "available" ? "disabled" : ""}>
          ${sel.status === "completed" ? "已离开该商店" : sel.status === "available" ? "完成采购 · 继续推进路线" : "抵达该节点后解锁货物"}
        </button>
      </div>
    `;
    const wrap = $("shopStockWrap");
    if (sel.status !== "available" && !stock.length) {
      wrap.innerHTML = `<div class="muted" style="margin-top:8px">黑市货物将在你推进至此层节点时随机进货。</div>`;
    } else {
      for (const item of stock) {
        const row = document.createElement("div");
        row.className = "shop-row" + (item.sold ? " sold" : "");
        row.innerHTML = `
          <div>
            <div class="perk-name">${item.title}</div>
            <div class="perk-desc">${item.desc}</div>
          </div>
          <button class="btn btn-gold btn-sm" ${item.sold || sel.status !== "available" || profile.credits < item.price ? "disabled" : ""}>
            ${item.sold ? "已售" : `${item.price} 军费`}
          </button>
        `;
        row.querySelector("button").onclick = async () => {
          try {
            const res = await apiPost("/api/shop/buy", { nodeId: sel.id, itemId: item.itemId });
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        wrap.appendChild(row);
      }
    }
    if (sel.status === "available") {
      $("btnLeaveShop").onclick = async () => {
        try {
          const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id });
          showToast(res.message);
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
    }
  } else if (sel.type === "camp") {
    detail.innerHTML = `
      <h3>⛺ ${sel.title}</h3>
      <p class="muted">第 ${sel.floor} 层战地整备营。选择一项战前整备方案后推进至下一层。</p>
      <div id="campChoicesWrap" style="margin-top:10px"></div>
    `;
    const wrap = $("campChoicesWrap");
    if (sel.status === "completed") {
      wrap.innerHTML = `<div class="muted" style="color:var(--green)">✓ 已完成营地整备。</div>`;
    } else if (sel.status !== "available") {
      wrap.innerHTML = `<div class="muted">请先完成前置节点以抵达此营地。</div>`;
    } else {
      for (const act of catalog.campActions || []) {
        const realCost = effectiveCost(act.cost);
        const b = document.createElement("button");
        b.className = "choice-btn";
        b.innerHTML = `<strong>${act.title}${realCost > 0 ? ` (${realCost} 军费)` : " (免费)"}</strong><div class="perk-desc">${act.desc}</div>`;
        b.disabled = realCost > 0 && profile.credits < realCost;
        b.onclick = async () => {
          try {
            const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: act.id });
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        wrap.appendChild(b);
      }
    }
  } else if (sel.type === "event") {
    const ev = catalog.events[sel.eventId];
    detail.innerHTML = `
      <h3>⚡ ${ev ? ev.title : sel.title}</h3>
      <p class="muted">${ev ? ev.desc : ""}</p>
      <div id="eventChoicesWrap" style="margin-top:10px"></div>
    `;
    const wrap = $("eventChoicesWrap");
    if (sel.status === "completed") {
      wrap.innerHTML = `<div class="muted" style="color:var(--green)">✓ 该战术事件已抉择完毕。</div>`;
    } else if (sel.status !== "available") {
      wrap.innerHTML = `<div class="muted">请先完成前置节点以抵达此事件。</div>`;
    } else if (ev) {
      for (const ch of ev.choices) {
        const realCost = effectiveCost(ch.cost);
        const b = document.createElement("button");
        b.className = "choice-btn";
        b.textContent = realCost > 0 && realCost !== ch.cost ? `${ch.label} [折后 ${realCost}]` : ch.label;
        b.disabled = realCost > 0 && profile.credits < realCost;
        b.onclick = async () => {
          try {
            const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: ch.id });
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        wrap.appendChild(b);
      }
    }
  } else {
    const m = findMission(sel.missionId);
    const mutBonus = (sel.mutators || []).reduce((acc, id) => acc + (findMutator(id)?.bonusPct || 0), 0);
    const totalBonus = (profile.contractBonusPct || 0) + (sel.bonusPct || 0) + mutBonus;
    const estReward = m ? Math.round(m.baseReward * (1 + totalBonus / 100)) : 320;
    const mutHtml = (sel.mutators || []).map((id) => {
      const mt = findMutator(id);
      return mt ? `<div class="mut-detail ${mt.polarity}"><strong>🎲 BUFF · ${mt.name}</strong>：${mt.desc}</div>` : "";
    }).join("");
    const smObj = sel.specialMechanic ? findSpecialMechanic(sel.specialMechanic) : null;
    const threatLvl = sel.threatLevel || sel.floor || 1;
    const threatObj = findThreatTier(threatLvl);
    const mechHtml = [
      smObj ? `<div class="mut-detail special"><strong>★ 专属机制 · ${smObj.name}</strong>：${smObj.desc}</div>` : "",
      ...(sel.mechanics || []).map((id) => {
        const mc = findMechanic(id);
        if (!mc) return "";
        const isHaz = mc.polarity === "hazard";
        return `<div class="mut-detail ${isHaz ? "hazard" : "mech"}"><strong>${isHaz ? "⚠ 高危机制" : "⚙ 战区机制"} · ${mc.name}</strong>：${mc.desc}</div>`;
      }),
    ].join("");

    detail.innerHTML = `
      <div class="card-row">
        <h3>⚔ ${sel.title}</h3>
        <span class="m-tag ${m?.race || "terran"}">${m ? m.campaign : ""}${m?.terranSwapped ? " · 泰伦换装" : ""}</span>
      </div>
      <p class="muted" style="margin-top:6px">${m ? m.summary : ""}</p>
      <div class="kv"><span>战区敌军压迫</span><strong style="color:#f87171">🔥 Lv.${threatLvl}${threatObj ? ` · ${threatObj.label}` : ""}</strong></div>
      ${threatObj && threatLvl > 1 ? `<div class="muted" style="font-size:12px;margin-top:2px;color:#fca5a5">${threatObj.desc}</div>` : ""}
      ${m?.hasAlly ? `<div class="kv"><span>战区友军</span><strong style="color:var(--green)">🤝 ${m.allyDesc}（享联军强化/遗物加成）</strong></div>` : ""}
      ${(mutHtml || mechHtml) ? `<div class="mut-box">${mutHtml}${mechHtml}</div>` : ""}
      <div class="kv"><span>预估胜利军费</span><strong style="color:var(--gold)">${estReward} (+${totalBonus}%)</strong></div>
      <div class="kv"><span>战后特殊掉落</span><strong>${sel.grantsRelic ? "🎁 遗物 3 选 1" : "常规结算"}</strong></div>
      <div class="kv"><span>附加风险</span><strong>${sel.forcedContract ? `强制契约 (${sel.forcedContract})` : sel.eliteRisk ? "高危精英战区" : "标准战区"}</strong></div>
      <div style="margin-top:14px">
        <button class="btn btn-primary" style="width:100%" id="btnLaunchNode" ${busy || sel.status !== "available" ? "disabled" : ""}>
          ${sel.status === "completed" ? "✓ 已征服该节点" : sel.status !== "available" ? "需先完成前置节点" : busy ? "对局进行中..." : "启动出击（进入 SC2）"}
        </button>
      </div>
    `;
    if (sel.status === "available" && !busy) {
      $("btnLaunchNode").onclick = async () => {
        if (!content.installed) {
          showToast("游戏目录缺少 MOD 文件，请先到「系统与日志」同步！", true);
          return;
        }
        try {
          await apiPost("/api/mission/launch", { nodeId: sel.id });
          showToast(`正在拉起星际争霸 II：${sel.title}`);
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
    }
  }

  $("bonusBadge").textContent = `+${profile.contractBonusPct || 0}% 军费`;
  const supplyWrap = $("supplyChoices");
  supplyWrap.innerHTML = "";
  for (const cap of [80, 100, 120, 150, 200]) {
    const b = document.createElement("button");
    b.className = "seg-btn" + (profile.supplyCap === cap ? " active" : "");
    b.textContent = `${cap}`;
    b.onclick = () => updateSetting({ supplyCap: cap });
    supplyWrap.appendChild(b);
  }
  const diffWrap = $("diffChoices");
  diffWrap.innerHTML = "";
  for (const d of catalog.difficulties) {
    const b = document.createElement("button");
    b.className = "seg-btn" + (profile.difficulty === d.id ? " active" : "");
    b.textContent = d.label;
    b.onclick = () => updateSetting({ difficulty: d.id });
    diffWrap.appendChild(b);
  }
  const spdWrap = $("speedChoices");
  spdWrap.innerHTML = "";
  for (const s of catalog.gameSpeeds) {
    const b = document.createElement("button");
    b.className = "seg-btn" + (profile.gameSpeed === s.id ? " active" : "");
    b.textContent = s.label;
    b.onclick = () => updateSetting({ gameSpeed: s.id });
    spdWrap.appendChild(b);
  }

  const cWrap = $("contractList");
  cWrap.innerHTML = "";
  const activeContracts = new Set(profile.activeContracts || []);
  for (const c of catalog.contracts) {
    const checked = activeContracts.has(c.id);
    const label = document.createElement("label");
    label.className = "contract-item" + (checked ? " active" : "");
    label.innerHTML = `
      <input type="checkbox" ${checked ? "checked" : ""} />
      <div>
        <div class="contract-name">${c.name}<span class="contract-bonus">+${c.bonusPct}%</span></div>
        <div class="contract-desc">${c.desc}</div>
      </div>
    `;
    label.querySelector("input").addEventListener("change", (ev) => {
      const next = new Set(profile.activeContracts || []);
      if (ev.target.checked) next.add(c.id);
      else next.delete(c.id);
      updateSetting({ activeContracts: Array.from(next) });
    });
    cWrap.appendChild(label);
  }
}

async function updateSetting(patch) {
  try {
    await apiPost("/api/settings", patch);
    await refresh();
  } catch (e) { showToast(e.message, true); }
}

function renderArmory() {
  const { catalog, profile } = state.data;
  const run = profile.run || {};
  const draft = run.draft || {};
  const freeCnt = draft.freeRerolls || 0;
  const rerollCost = profile.effectiveRerollCost || 70;

  const unlockedUnits = new Set(profile.unlockedUnits || []);
  const ownedPerks = new Set(profile.ownedPerks || []);
  const equippedPerks = new Set(profile.equippedPerks || []);
  const regOwned = new Set(profile.ownedRegular || []);
  const regEq = new Set(profile.equippedRegular || []);

  const unitMap = Object.fromEntries(catalog.units.map((u) => [u.id, u]));
  const perkMap = {};
  for (const u of catalog.units) {
    for (const p of u.perks) perkMap[p.id] = { ...p, unitId: u.id, unitName: u.name };
  }
  for (const dp of catalog.doctrinePerks || []) {
    perkMap[dp.id] = { ...dp };
  }
  const regMap = Object.fromEntries((catalog.regularUpgrades || []).map((r) => [r.id, r]));

  // 统一全池刷新按钮
  $("allFreeTag").textContent = `免费刷新 ${freeCnt}`;
  const rerollAllBtn = $("btnRerollAll");
  if (freeCnt > 0) {
    rerollAllBtn.textContent = `🔄 免费刷新全部补给池 (${freeCnt})`;
    rerollAllBtn.className = "btn btn-toggle-on";
    rerollAllBtn.disabled = false;
    rerollAllBtn.onclick = async () => {
      try {
        await apiPost("/api/draft/reroll", { pool: "all", usePaid: false });
        showToast("已消耗 1 次免费刷新，三大补给池已全部更新！");
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
  } else {
    rerollAllBtn.textContent = `🔄 军费刷新全部补给池 · ${rerollCost}`;
    rerollAllBtn.className = "btn btn-gold";
    rerollAllBtn.disabled = profile.credits < rerollCost;
    rerollAllBtn.onclick = async () => {
      try {
        const res = await apiPost("/api/draft/reroll", { pool: "all", usePaid: true });
        showToast(`已花费 ${res.cost} 军费，三大补给池已全部更新！`);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
  }

  // 1. 皇家精锐招募池
  const uDraftEl = $("unitDraftList");
  uDraftEl.innerHTML = "";
  const uOffers = draft.unitOffers || [];
  const halfSet = new Set(draft.halfPriceIds || []);
  if (!uOffers.length) {
    uDraftEl.innerHTML = `<div class="muted">全部 9 种皇家精锐已解锁！</div>`;
  } else {
    for (const uid of uOffers) {
      const u = unitMap[uid];
      if (!u) continue;
      const done = unlockedUnits.has(uid);
      const isHalf = halfSet.has(uid);
      const baseCost = effectiveCost(u.unlockCost, false);
      const cost = effectiveCost(u.unlockCost, isHalf);
      const row = document.createElement("div");
      row.className = "draft-item" + (done ? " bought" : "");
      const skillPreview = (u.rankSkills || []).map((sk) => `${sk.star}${sk.name}`).join(" / ");
      row.innerHTML = `
        <div>
          <div class="perk-name">${u.name} <span class="unit-cost-tag">${u.inGameCost}</span>${isHalf && !done ? '<span class="half-badge">🔥 半价</span>' : ""}</div>
          <div class="perk-desc">${u.baseStats ? `【${u.baseStats}】` : ""}${u.role}${skillPreview ? ` · 升星：${skillPreview}` : ""}</div>
        </div>
        <button class="btn ${done ? "btn-toggle-on" : "btn-gold"} btn-sm" ${done || profile.credits < cost ? "disabled" : ""}>
          ${done ? "已招募" : isHalf ? `招募 · <s class="old-price">${baseCost}</s> ${cost}` : `招募 · ${cost}`}
        </button>
      `;
      if (!done) {
        row.querySelector("button").onclick = async () => {
          try {
            await apiPost("/api/unit/unlock", { unitId: uid });
            showToast(`已招募皇家精锐：${u.name}！（其天赋已加入天赋池）`);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
      }
      uDraftEl.appendChild(row);
    }
  }

  // 2. 精锐天赋改造池
  const pDraftEl = $("perkDraftList");
  pDraftEl.innerHTML = "";
  const pOffers = draft.perkOffers || [];
  if (!pOffers.length) {
    pDraftEl.innerHTML = `<div class="muted">当前兵种与通用战法天赋已全部收集！</div>`;
  } else {
    for (const pid of pOffers) {
      const p = perkMap[pid];
      if (!p) continue;
      const done = ownedPerks.has(pid);
      const isHalf = halfSet.has(pid);
      const baseCost = effectiveCost(p.cost, false);
      const cost = effectiveCost(p.cost, isHalf);
      const row = document.createElement("div");
      row.className = "draft-item" + (done ? " bought" : "");
      row.innerHTML = `
        <div>
          <div class="perk-name"><span class="cat-badge ${p.unitId === "__all__" ? "doctrine" : "elite"}">${p.unitName}</span> ${p.name}${isHalf && !done ? '<span class="half-badge">🔥 半价</span>' : ""}</div>
          <div class="perk-desc">${p.desc}</div>
        </div>
        <button class="btn ${done ? "btn-toggle-on" : "btn-gold"} btn-sm" ${done || profile.credits < cost ? "disabled" : ""}>
          ${done ? "已获取" : isHalf ? `装配 · <s class="old-price">${baseCost}</s> ${cost}` : `装配 · ${cost}`}
        </button>
      `;
      if (!done) {
        row.querySelector("button").onclick = async () => {
          try {
            await apiPost("/api/perk/buy", { perkId: pid });
            showToast(`已获得并装配天赋：${p.name}`);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
      }
      pDraftEl.appendChild(row);
    }
  }

  // 3. 常规军团科技池
  const rDraftEl = $("regDraftList");
  rDraftEl.innerHTML = "";
  const rOffers = draft.regularOffers || [];
  if (!rOffers.length) {
    rDraftEl.innerHTML = `<div class="muted">全部 ${(catalog.regularUpgrades || []).length} 项军械库/实验室/联军/特别科技已研发！</div>`;
  } else {
    for (const rid of rOffers) {
      const rg = regMap[rid];
      if (!rg) continue;
      const done = regOwned.has(rid);
      const isHalf = halfSet.has(rid);
      const baseCost = effectiveCost(rg.cost, false);
      const cost = effectiveCost(rg.cost, isHalf);
      const row = document.createElement("div");
      row.className = "draft-item" + (done ? " bought" : "");
      row.innerHTML = `
        <div>
          <div class="perk-name"><span class="cat-badge ${rg.category}">${rg.categoryLabel}</span> ${rg.name}${isHalf && !done ? '<span class="half-badge">🔥 半价</span>' : ""}</div>
          <div class="perk-desc">${rg.desc}</div>
        </div>
        <button class="btn ${done ? "btn-toggle-on" : "btn-gold"} btn-sm" ${done || profile.credits < cost ? "disabled" : ""}>
          ${done ? "已研发" : isHalf ? `研发 · <s class="old-price">${baseCost}</s> ${cost}` : `研发 · ${cost}`}
        </button>
      `;
      if (!done) {
        row.querySelector("button").onclick = async () => {
          try {
            await apiPost("/api/regular/buy", { regId: rid });
            showToast(`已激活常规科技：${rg.name}`);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
      }
      rDraftEl.appendChild(row);
    }
  }

  // 下方：已解锁精锐兵种 & 天赋总览
  $("unlockedCountTag").textContent = `${unlockedUnits.size}/${catalog.units.length}`;
  const ownedGrid = $("ownedUnitGrid");
  ownedGrid.innerHTML = "";
  for (const u of catalog.units) {
    if (!unlockedUnits.has(u.id)) continue;
    const card = document.createElement("div");
    card.className = "card unit-card";
    const rankHtml = (u.rankSkills || []).map(
      (sk) => `<div class="rank-skill-row"><span class="rank-star">${sk.star}</span><strong>${sk.name}</strong>：${sk.desc}</div>`
    ).join("");
    card.innerHTML = `
      <div class="unit-head">
        <div>
          <span class="unit-name">${u.name}</span>
          <span class="unit-sub">${u.subtitle}</span>
        </div>
        <span class="unit-cost-tag">${u.inGameCost}</span>
      </div>
      ${(u.baseStats || rankHtml) ? `<div class="rank-skills-box"><div class="rank-skills-head">${u.baseStats || ""} · 3★累计成长：+80%生命 / +63%伤害 / +44%攻速</div>${rankHtml}</div>` : ""}
      <div class="perk-list"></div>
    `;
    const list = card.querySelector(".perk-list");
    for (const p of u.perks) {
      const isOwned = ownedPerks.has(p.id);
      const isEq = equippedPerks.has(p.id);
      const row = document.createElement("div");
      row.className = "perk-row" + (isEq ? " equipped" : "");
      row.innerHTML = `
        <div>
          <div class="perk-name">${isOwned ? p.name : `🔒 ${p.name}（在天赋池刷新获取）`}</div>
          <div class="perk-desc">${p.desc}</div>
        </div>
        <div></div>
      `;
      const btn = document.createElement("button");
      if (!isOwned) {
        btn.className = "btn btn-ghost btn-sm";
        btn.textContent = "待抽取";
        btn.disabled = true;
      } else {
        btn.className = "btn btn-sm " + (isEq ? "btn-toggle-on" : "btn-toggle-off");
        btn.textContent = isEq ? "已装配" : "已关闭";
        btn.onclick = async () => {
          try {
            await apiPost("/api/perk/toggle", { perkId: p.id, enabled: !isEq });
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
      }
      row.lastElementChild.appendChild(btn);
      list.appendChild(row);
    }
    ownedGrid.appendChild(card);
  }

  // 已拥有通用战法 + 常规军团科技
  const tGrid = $("ownedTechGrid");
  tGrid.innerHTML = "";
  const ownedDocs = (catalog.doctrinePerks || []).filter((d) => ownedPerks.has(d.id));
  const ownedRegs = (catalog.regularUpgrades || []).filter((r) => regOwned.has(r.id));

  if (!ownedDocs.length && !ownedRegs.length) {
    tGrid.innerHTML = `<div class="card muted">暂未购买通用战法或常规军团科技，请从上方随机补给池挑选或刷新！</div>`;
  } else {
    for (const dp of ownedDocs) {
      const isEq = equippedPerks.has(dp.id);
      const card = document.createElement("div");
      card.className = "card";
      card.innerHTML = `
        <div class="card-row">
          <div>
            <div class="perk-name"><span class="cat-badge doctrine">精锐战法</span> ${dp.name}</div>
            <div class="perk-desc">${dp.desc}</div>
          </div>
          <button class="btn btn-sm ${isEq ? "btn-toggle-on" : "btn-toggle-off"}">${isEq ? "生效中" : "已关闭"}</button>
        </div>
      `;
      card.querySelector("button").onclick = async () => {
        try {
          await apiPost("/api/perk/toggle", { perkId: dp.id, enabled: !isEq });
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
      tGrid.appendChild(card);
    }
    for (const rg of ownedRegs) {
      const isEq = regEq.has(rg.id);
      const card = document.createElement("div");
      card.className = "card";
      card.innerHTML = `
        <div class="card-row">
          <div>
            <div class="perk-name"><span class="cat-badge ${rg.category}">${rg.categoryLabel}</span> ${rg.name}</div>
            <div class="perk-desc">${rg.desc}</div>
          </div>
          <button class="btn btn-sm ${isEq ? "btn-toggle-on" : "btn-toggle-off"}">${isEq ? "生效中" : "已关闭"}</button>
        </div>
      `;
      card.querySelector("button").onclick = async () => {
        try {
          await apiPost("/api/regular/toggle", { regId: rg.id, enabled: !isEq });
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
      tGrid.appendChild(card);
    }
  }
}

function renderFreeMissions() {
  const { catalog, launch, content } = state.data;
  const busy = launch.status === "launching" || launch.status === "running";
  const grid = $("missionGrid");
  grid.innerHTML = "";
  const list = catalog.missions.filter(
    (m) => state.campaignFilter === "all" || m.campaignCode === state.campaignFilter
  );
  for (const m of list) {
    const tierTxt = { 1: "前期战区", 2: "中段主力", 3: "终局攻坚" }[m.tier] || "";
    const threatLv = { 1: 1, 2: 4, 3: 6 }[m.tier] || 1;
    const card = document.createElement("div");
    card.className = "card mission-card";
    card.innerHTML = `
      <div>
        <div class="m-top">
          <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
            <span class="m-tag ${m.race}">${m.campaign}${m.terranSwapped ? " · 泰伦换装" : ""}</span>
            ${m.hasAlly ? `<span class="m-tag ally">🤝 ${m.allyDesc}</span>` : ""}
          </div>
          <span style="color:var(--gold);font-size:12px">${tierTxt} (威胁Lv.${threatLv}) ${"★".repeat(m.difficultyStars)}</span>
        </div>
        <div class="m-title">${m.name}</div>
        <p class="m-desc">${m.summary}</p>
      </div>
      <div class="m-foot">
        <span style="color:var(--gold);font-size:13px;font-weight:600">基础军费 ${m.baseReward}</span>
        <button class="btn btn-primary" ${busy ? "disabled" : ""}>自由出击</button>
      </div>
    `;
    card.querySelector("button").onclick = async () => {
      if (!content.installed) {
        showToast("游戏目录尚未同步 MOD，请先到「系统与日志」同步！", true);
        return;
      }
      try {
        await apiPost("/api/mission/launch", { missionId: m.id });
        showToast(`正在拉起自由演习：${m.name}`);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
    grid.appendChild(card);
  }
}

function renderHistory() {
  const { profile, catalog } = state.data;
  const relCnt = (profile.run?.relics || []).length;
  $("statCards").innerHTML = `
    <div class="card stat-card"><div class="stat-num">${profile.credits}</div><div class="stat-label">当前军费</div></div>
    <div class="card stat-card"><div class="stat-num">${(profile.unlockedUnits || []).length}/${catalog.units.length}</div><div class="stat-label">已招募泰伦精锐</div></div>
    <div class="card stat-card"><div class="stat-num">${relCnt}/${catalog.relics.length}</div><div class="stat-label">本轮收集遗物</div></div>
    <div class="card stat-card"><div class="stat-num">${profile.totalKills || 0}</div><div class="stat-label">累计歼敌</div></div>
    <div class="card stat-card"><div class="stat-num">${profile.totalVeterans || 0} / ${profile.totalAces || 0}</div><div class="stat-label">老兵 / ★★★王牌</div></div>
  `;
  const list = $("historyList");
  const items = profile.history || [];
  if (!items.length) {
    list.innerHTML = `<div class="muted">暂无出击记录。完成一局后 SC2 会自动退出并在此写入战报与军费结算。</div>`;
    return;
  }
  list.innerHTML = items
    .map(
      (h) => `
    <div class="hist-row">
      <div><strong>${h.missionName}</strong> · <span style="color:${h.outcome === "victory" ? "var(--green)" : "var(--gold)"}">${h.outcome}</span></div>
      <div>击杀 ${h.kills} · 老兵 ${h.veterans} · 王牌 ${h.aces} · 战损 ${h.losses} · 人口上限 ${h.supplyCap}</div>
      <div style="color:var(--gold);font-weight:700">+${h.reward} 军费</div>
    </div>
  `
    )
    .join("");
}

function renderSystem() {
  const { sc2, content, dataRoot, logs } = state.data;
  $("sysSc2Status").textContent = sc2.found ? `已找到 (${sc2.version} · ${sc2.source})` : "未找到";
  $("sysContentStatus").textContent = content.installed
    ? `完整就绪 (MOD + ${content.mapsReady}/${content.mapsTotal} 张纯净地图)`
    : `缺失 ${content.missing.length} 项`;
  $("sysDataRoot").textContent = dataRoot;
  if (!$("sc2PathInput").value && sc2.path) $("sc2PathInput").value = sc2.path;
  const missingBox = $("missingBox");
  if (content.missing && content.missing.length) {
    missingBox.classList.remove("hidden");
    missingBox.innerHTML = "<strong>当前缺失文件：</strong><br/>" + content.missing.join("<br/>");
  } else {
    missingBox.classList.add("hidden");
  }
  $("logBox").innerHTML = (logs || [])
    .slice()
    .reverse()
    .map((l) => `<div class="log-line ${l.level}">[${l.time}] [${l.level.toUpperCase()}] ${l.message}</div>`)
    .join("");
}

function renderAll() {
  if (!state.data) return;
  renderTopbar();
  renderRelicModal();
  renderRelicBars();
  renderSpire();
  renderArmory();
  renderFreeMissions();
  renderHistory();
  renderSystem();
}

async function refresh() {
  try {
    const res = await apiGet("/api/state");
    state.data = res.data;
    renderAll();
  } catch (e) {
    showToast("连接本地桥失败: " + e.message, true);
  }
}

document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    state.activeTab = btn.dataset.tab;
    $(`tab-${state.activeTab}`).classList.add("active");
  });
});

document.querySelectorAll("#campaignFilters .race-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#campaignFilters .race-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.campaignFilter = btn.dataset.camp;
    renderFreeMissions();
  });
});

$("btnSkipRelic").onclick = async () => {
  try {
    const res = await apiPost("/api/relic/pick", { relicId: "__skip__" });
    showToast(res.message);
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnNewRunKeep").onclick = async () => {
  try {
    await apiPost("/api/run/new", { keepUnlocks: true });
    state.selectedNodeId = "";
    showToast("已生成全新 8 层爬塔星图（保留已解锁兵种与科技）！");
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnNewRunFresh").onclick = async () => {
  if (!confirm("确定开启纯净新一轮远征吗？已解锁精锐、科技与遗物将重置为开局状态。")) return;
  try {
    await apiPost("/api/run/new", { keepUnlocks: false });
    state.selectedNodeId = "";
    showToast("已开启纯净新一轮远征！");
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnGrantTest").onclick = async () => {
  try {
    await apiPost("/api/profile/grant", { amount: 500 });
    showToast("已发放 +500 测试军费！");
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnSavePath").onclick = async () => {
  try {
    await apiPost("/api/settings", { sc2Path: $("sc2PathInput").value.trim() });
    showToast("已保存星际争霸 II 目录");
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnSyncContent").onclick = async () => {
  try {
    const res = await apiPost("/api/content/sync");
    showToast(`同步成功：MOD 与 ${res.copiedMaps} 张地图已部署到游戏目录`);
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnResetProfile").onclick = async () => {
  if (!confirm("确定要重置全部档案与进度吗？")) return;
  try {
    await apiPost("/api/profile/reset");
    state.selectedNodeId = "";
    showToast("档案已重置");
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnRefresh").onclick = refresh;

refresh();
setInterval(refresh, 2500);
