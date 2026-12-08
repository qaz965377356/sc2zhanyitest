const state = {
  data: null,
  activeTab: "spire",
  campaignFilter: "all",
  selectedNodeId: "",
  shopForgeId: "",
  shopReforgeId: "",
  campTargetMode: "",
  eventTargetChoiceId: "",
  selectedRelicPos: "",
  selectedRelicNeg: "",
  selectedCardPos: "",
  selectedCardNeg: "",
};

function switchTab(tabName) {
  document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("active", t.dataset.tab === tabName));
  document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${tabName}`));
  state.activeTab = tabName;
}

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

function findDoctrine(id) {
  return (state.data?.catalog?.doctrines || []).find((d) => d.id === id) || null;
}

function findCurse(id) {
  return (state.data?.catalog?.curses || []).find((c) => c.id === id) || null;
}

function getAiAllyMode(profile) {
  const mode = profile?.aiAllyMode || "light";
  return mode === "off" || mode === "light" || mode === "heavy" ? mode : "light";
}

function formatMissionAllyText(mission, profile, variant = "compact") {
  const mode = getAiAllyMode(profile);
  if (mission?.hasAlly) {
    if (variant === "detailed") return `🤝 ${mission.allyDesc}（享联军强化/遗物加成）`;
    if (variant === "badge") return `🤝 ${mission.allyDesc}`;
    return "🤝有友军";
  }
  if (mode === "heavy") {
    if (variant === "detailed") return "🏰 联军重装基地（行星要塞 + 兵营 + 重工厂 + 双防空 + 双工兵，享全部联军加成）";
    if (variant === "badge") return "🏰 驻防前哨(重装)";
    return "🏰重装前哨";
  }
  if (mode === "light") {
    if (variant === "detailed") return "🛡 联军轻量前哨（兵营 + 双防空 + 维修工兵 + 驻防分队，享全部联军加成）";
    if (variant === "badge") return "🛡 驻防前哨(轻量)";
    return "🛡轻量前哨";
  }
  if (variant === "detailed") return "🗡 孤军独立作战（触发全【孤军】机制；可在右下方开启 AI 驻防队友）";
  if (variant === "badge") return "🗡 孤军作战";
  return "🗡孤军";
}

function findDrawback(id) {
  return (state.data?.catalog?.drawbacks || []).find((d) => d.id === id) || null;
}

function findSynergy(id) {
  return (state.data?.catalog?.synergies || []).find((s) => s.id === id) || null;
}

function findCardMeta(kind, id) {
  const cat = state.data?.catalog || {};
  if (kind === "unit") {
    return (cat.units || []).find((u) => u.id === id) || null;
  }
  if (kind === "perk") {
    for (const u of cat.units || []) {
      const p = (u.perks || []).find((x) => x.id === id);
      if (p) return { ...p, unitId: u.id, unitName: u.name };
    }
    return (cat.doctrinePerks || []).find((x) => x.id === id) || null;
  }
  if (kind === "regular") {
    return (cat.regularUpgrades || []).find((r) => r.id === id) || null;
  }
  return null;
}

function renderTagChips(tags) {
  if (!tags || !tags.length) return "";
  return `<span class="tag-row">` + tags.map((tid) => {
    const s = findSynergy(tid);
    return s ? `<span class="syn-tag">${s.icon} ${s.name}</span>` : "";
  }).join("") + `</span>`;
}

function getForgeEligibleCards() {
  const prof = state.data?.profile || {};
  const forged = new Set(prof.forgedCards || []);
  const res = [];
  for (const pid of prof.ownedPerks || []) {
    if (forged.has(pid)) continue;
    const p = findCardMeta("perk", pid);
    if (p) res.push({ id: pid, label: `[天赋·${p.unitName}] ${p.name}`, forgeDesc: p.forgeDesc || "" });
  }
  for (const rid of prof.ownedRegular || []) {
    if (forged.has(rid)) continue;
    const r = findCardMeta("regular", rid);
    if (r) res.push({ id: rid, label: `[科技·${r.categoryLabel}] ${r.name}`, forgeDesc: r.forgeDesc || "" });
  }
  return res;
}

function getReforgeEligibleCards() {
  const prof = state.data?.profile || {};
  const forged = new Set(prof.forgedCards || []);
  const res = [];
  for (const pid of prof.ownedPerks || []) {
    const p = findCardMeta("perk", pid);
    if (p) res.push({ id: pid, label: `[天赋·${p.unitName}] ${p.name}${forged.has(pid) ? "+" : ""}` });
  }
  for (const rid of prof.ownedRegular || []) {
    const r = findCardMeta("regular", rid);
    if (r) res.push({ id: rid, label: `[科技·${r.categoryLabel}] ${r.name}${forged.has(rid) ? "+" : ""}` });
  }
  return res;
}

function effectiveCost(base, isHalf = false) {
  if (!base || base <= 0) return 0;
  const fallbackMult = (state.data?.profile?.discountActive ? 0.8 : 1) * (state.data?.profile?.inflationActive ? 1.2 : 1);
  const priceMult = state.data?.profile?.priceMult ?? fallbackMult;
  const mult = (isHalf ? 0.5 : 1) * priceMult;
  return Math.max(10, Math.round(base * mult));
}

function renderTopbar() {
  const { version, profile, sc2, content, launch } = state.data;
  const run = profile.run || {};
  const draft = run.draft || {};
  const freeCnt = draft.freeRerolls || 0;
  const doc = run.doctrineId ? findDoctrine(run.doctrineId) : null;
  const curses = run.curses || [];

  $("verTag").textContent = `v${version}`;
  if ($("livesVal")) $("livesVal").textContent = `${run.lives ?? 3}/${run.maxLives ?? 3}`;
  if ($("ascVal")) $("ascVal").textContent = `A${run.ascensionLevel ?? 0}`;
  $("creditsVal").textContent = profile.credits;
  $("supplyVal").textContent = profile.effectiveSupplyCap;
  $("relicCountVal").textContent = (run.relics || []).length;
  $("freeRerollVal").textContent = freeCnt;
  $("discountPill").classList.toggle("hidden", !profile.discountActive);

  const docPill = $("doctrinePill");
  if (doc) {
    docPill.classList.remove("hidden");
    $("doctrineVal").textContent = `${doc.icon} ${doc.name}`;
  } else {
    docPill.classList.add("hidden");
  }
  $("slotVal").textContent = `${profile.usedTechSlots ?? 0}/${profile.maxTechSlots ?? 8}`;
  const cursePill = $("cursePill");
  if (curses.length) {
    cursePill.classList.remove("hidden");
    $("curseVal").textContent = curses.length;
  } else {
    cursePill.classList.add("hidden");
  }
  const dbStacks = profile.drawbackTotalStacks ?? 0;
  const dbPill = $("drawbackPill");
  if (dbPill) {
    if (dbStacks > 0) {
      dbPill.classList.remove("hidden");
      $("drawbackVal").textContent = `${dbStacks}层`;
    } else {
      dbPill.classList.add("hidden");
    }
  }
  $("metaMedalVal").textContent = profile.meta?.medals ?? 0;
  const heroLv = run.hero?.level || 1;
  if ($("heroLvVal")) $("heroLvVal").textContent = `Lv.${heroLv}`;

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

function renderDrawbackPickGrid(gridEl, dbIds, curSelected, onSelect) {
  const curStacksMap = state.data?.profile?.run?.drawbacks || {};
  gridEl.innerHTML = "";
  for (const dbid of dbIds) {
    const db = findDrawback(dbid);
    if (!db) continue;
    const curLv = Number(curStacksMap[dbid] || 0);
    const btn = document.createElement("button");
    btn.className = "drawback-pick-card" + (curSelected === dbid ? " pick-selected-neg" : "");
    btn.innerHTML = `
      <div style="display:flex;justify-content:space-between;width:100%;align-items:center">
        <span style="font-size:24px">${db.icon}</span>
        <span class="mini-pill red">当前 Lv.${curLv}/${db.maxStacks} → +1</span>
      </div>
      <div class="relic-pick-name" style="color:#fecaca">${db.name}</div>
      <div style="font-size:11px;color:#fed7aa;font-weight:700">${db.perStack}</div>
      <p class="relic-pick-desc" style="text-align:left;margin:2px 0 0">${db.desc}</p>
      <span class="btn btn-danger" style="margin-top:auto;font-size:11px;padding:4px 10px">${curSelected === dbid ? "✓ 已选此代价" : "承担此负面"}</span>
    `;
    btn.onclick = () => onSelect(dbid);
    gridEl.appendChild(btn);
  }
}

function renderRelicModal() {
  const run = state.data?.profile?.run || {};
  const docModal = $("doctrineModal");
  const relicModal = $("relicModal");
  const cardModal = $("cardRewardModal");

  if (run.pendingDoctrinePick) {
    docModal.classList.remove("hidden");
    relicModal.classList.add("hidden");
    cardModal.classList.add("hidden");
    const grid = $("doctrineDraftGrid");
    grid.innerHTML = "";
    for (const d of state.data?.catalog?.doctrines || []) {
      const card = document.createElement("button");
      card.className = "doctrine-card";
      card.innerHTML = `
        <div class="doctrine-icon">${d.icon}</div>
        <div class="relic-pick-name">${d.name}</div>
        <div class="doctrine-sub">${d.subtitle}</div>
        <div class="doctrine-loadout">${d.loadoutSummary}</div>
        ${d.drawbackSummary ? `<div class="doctrine-con">${d.drawbackSummary}</div>` : ""}
        <p class="relic-pick-desc" style="text-align:left">${d.passiveDesc}</p>
        <span class="btn btn-secondary" style="margin-top:auto;width:100%;text-align:center">选择该学派</span>
      `;
      card.onclick = async () => {
        try {
          const res = await apiPost("/api/run/doctrine", { doctrineId: d.id });
          showToast(res.message);
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
      grid.appendChild(card);
    }
    return;
  }
  docModal.classList.add("hidden");

  const pendingRelics = run.pendingRelicDraft || [];
  const pendingRelicDbs = run.pendingRelicDrawbacks || [];
  if (pendingRelics.length) {
    if (state.selectedRelicPos && !pendingRelics.includes(state.selectedRelicPos)) state.selectedRelicPos = "";
    if (state.selectedRelicNeg && !pendingRelicDbs.includes(state.selectedRelicNeg)) state.selectedRelicNeg = "";

    relicModal.classList.remove("hidden");
    cardModal.classList.add("hidden");
    const grid = $("relicDraftGrid");
    grid.innerHTML = "";
    for (const rid of pendingRelics) {
      const r = findRelic(rid);
      if (!r) continue;
      const rarityLabel = { common: "普通遗物", rare: "稀有遗物", epic: "史诗遗物" }[r.rarity] || r.rarity;
      const isSel = state.selectedRelicPos === r.id;
      const card = document.createElement("button");
      card.className = `relic-pick-card ${r.rarity}` + (isSel ? " pick-selected-pos" : "");
      card.innerHTML = `
        <div class="relic-pick-icon">${r.icon}</div>
        <div class="relic-rarity ${r.rarity}">${rarityLabel}</div>
        <div class="relic-pick-name">${r.name} ${renderTagChips(r.tags)}</div>
        <p class="relic-pick-desc">${r.desc}</p>
        <span class="btn btn-gold" style="margin-top:auto">${isSel ? "✓ 已选此遗物" : "选择此遗物"}</span>
      `;
      card.onclick = () => {
        state.selectedRelicPos = r.id;
        renderRelicModal();
      };
      grid.appendChild(card);
    }

    const dbWrap = $("relicDrawbackWrap");
    dbWrap.classList.toggle("hidden", !pendingRelicDbs.length);
    if (pendingRelicDbs.length) {
      renderDrawbackPickGrid($("relicDrawbackGrid"), pendingRelicDbs, state.selectedRelicNeg, (dbid) => {
        state.selectedRelicNeg = dbid;
        renderRelicModal();
      });
    }

    const needNeg = pendingRelicDbs.length > 0;
    const ready = Boolean(state.selectedRelicPos) && (!needNeg || Boolean(state.selectedRelicNeg));
    const btnConfirm = $("btnConfirmRelicPick");
    btnConfirm.disabled = !ready;
    const posObj = state.selectedRelicPos ? findRelic(state.selectedRelicPos) : null;
    const negObj = state.selectedRelicNeg ? findDrawback(state.selectedRelicNeg) : null;
    $("relicPairStatus").innerHTML = ready
      ? `已成对选定：<strong style="color:var(--gold)">${posObj?.name}</strong> + <strong style="color:#fca5a5">${negObj?.name || ""}</strong>`
      : `请挑选：${posObj ? `<span style="color:var(--gold)">✓ ${posObj.name}</span>` : "① 正面遗物"} ｜ ${negObj ? `<span style="color:#fca5a5">✓ ${negObj.name}</span>` : "② 负面代价"}`;
    btnConfirm.onclick = async () => {
      if (!ready) return;
      try {
        const res = await apiPost("/api/relic/pick", {
          relicId: state.selectedRelicPos,
          drawbackId: state.selectedRelicNeg,
        });
        state.selectedRelicPos = "";
        state.selectedRelicNeg = "";
        showToast(res.message);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
    return;
  }
  state.selectedRelicPos = "";
  state.selectedRelicNeg = "";
  relicModal.classList.add("hidden");

  const pendingCards = run.pendingCardDraft || [];
  const pendingCardDbs = run.pendingCardDrawbacks || [];
  if (pendingCards.length) {
    if (state.selectedCardPos && !pendingCards.some((x) => x.targetId === state.selectedCardPos)) state.selectedCardPos = "";
    if (state.selectedCardNeg && !pendingCardDbs.includes(state.selectedCardNeg)) state.selectedCardNeg = "";

    cardModal.classList.remove("hidden");
    const grid = $("cardRewardGrid");
    grid.innerHTML = "";
    for (const item of pendingCards) {
      const meta = findCardMeta(item.kind, item.targetId);
      if (!meta) continue;
      const kindLabel = item.kind === "unit" ? "精锐解锁" : (item.kind === "perk" ? `天赋 · ${meta.unitName}` : `科技 · ${meta.categoryLabel}`);
      const icon = item.kind === "unit" ? "🛡" : (item.kind === "perk" ? "⚡" : "🔧");
      const isSel = state.selectedCardPos === item.targetId;
      const card = document.createElement("button");
      card.className = `relic-pick-card ${item.rarity || "common"}` + (isSel ? " pick-selected-pos" : "");
      card.innerHTML = `
        <div class="relic-pick-icon">${icon}</div>
        <div class="relic-rarity ${item.rarity || "common"}">${kindLabel}${item.forged ? " · 精炼+" : ""}</div>
        <div class="relic-pick-name">${meta.name}${item.forged ? '<span class="forge-badge">+ 精炼</span>' : ""}</div>
        <div>${renderTagChips(meta.tags)}</div>
        <p class="relic-pick-desc">${meta.desc || meta.subtitle || ""}</p>
        <span class="btn btn-toggle-on" style="margin-top:auto">${isSel ? "✓ 已选此卡牌" : "选择此卡牌"}</span>
      `;
      card.onclick = () => {
        state.selectedCardPos = item.targetId;
        renderRelicModal();
      };
      grid.appendChild(card);
    }

    const dbWrap = $("cardDrawbackWrap");
    const needNeg = pendingCardDbs.length > 0;
    dbWrap.classList.toggle("hidden", !needNeg);
    if (needNeg) {
      renderDrawbackPickGrid($("cardDrawbackGrid"), pendingCardDbs, state.selectedCardNeg, (dbid) => {
        state.selectedCardNeg = dbid;
        renderRelicModal();
      });
    }

    const ready = Boolean(state.selectedCardPos) && (!needNeg || Boolean(state.selectedCardNeg));
    const btnConfirm = $("btnConfirmCardPick");
    btnConfirm.disabled = !ready;
    const posItem = pendingCards.find((x) => x.targetId === state.selectedCardPos);
    const posMeta = posItem ? findCardMeta(posItem.kind, posItem.targetId) : null;
    const negObj = state.selectedCardNeg ? findDrawback(state.selectedCardNeg) : null;
    $("cardPairStatus").innerHTML = needNeg
      ? (ready
        ? `已成对选定：<strong style="color:var(--green)">${posMeta?.name}</strong> + <strong style="color:#fca5a5">${negObj?.name}</strong>`
        : `请挑选：${posMeta ? `<span style="color:var(--green)">✓ ${posMeta.name}</span>` : "① 正面卡牌"} ｜ ${negObj ? `<span style="color:#fca5a5">✓ ${negObj.name}</span>` : "② 负面代价"}`)
      : (posMeta ? `战术重构定向选择：<strong style="color:var(--green)">${posMeta.name}</strong>` : "请选择 1 张置换卡牌（本次重构免选负面代价）");
    btnConfirm.onclick = async () => {
      if (!ready) return;
      try {
        const res = await apiPost("/api/reward/pick", {
          targetId: state.selectedCardPos,
          drawbackId: state.selectedCardNeg,
        });
        state.selectedCardPos = "";
        state.selectedCardNeg = "";
        showToast(res.message);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
    return;
  }
  state.selectedCardPos = "";
  state.selectedCardNeg = "";
  cardModal.classList.add("hidden");
}

function renderRelicBars() {
  const run = state.data?.profile?.run || {};
  const ownedIds = run.relics || [];
  const curseIds = run.curses || [];
  const drawbacksMap = run.drawbacks || {};
  const dbEntries = Object.entries(drawbacksMap).filter(([, lv]) => Number(lv) > 0);
  for (const barId of ["spireRelicBar", "armoryRelicBar"]) {
    const bar = $(barId);
    if (!ownedIds.length && !curseIds.length && !dbEntries.length) {
      bar.classList.add("hidden");
      bar.innerHTML = "";
      continue;
    }
    bar.classList.remove("hidden");
    const relHtml = ownedIds.length
      ? `<span class="relic-bar-title">已持遗物 (${ownedIds.length})：</span>` + ownedIds.map((rid) => {
          const r = findRelic(rid);
          return r ? `<span class="relic-chip ${r.rarity}" title="${r.desc}">${r.icon} ${r.name}</span>` : "";
        }).join("")
      : "";
    const curseHtml = curseIds.length
      ? `<span class="relic-bar-title" style="color:#fca5a5;margin-left:${ownedIds.length ? "8px" : "0"}">携带诅咒 (${curseIds.length})：</span>` + curseIds.map((cid) => {
          const c = findCurse(cid);
          return c ? `<span class="curse-chip" title="${c.desc}">${c.icon} ${c.name}</span>` : "";
        }).join("")
      : "";
    const dbHtml = dbEntries.length
      ? `<span class="relic-bar-title" style="color:#fed7aa;margin-left:${(ownedIds.length || curseIds.length) ? "8px" : "0"}">负面负担：</span>` + dbEntries.map(([dbid, lv]) => {
          const d = findDrawback(dbid);
          return d ? `<span class="drawback-chip" title="${d.desc}">${d.icon} ${d.name} ×${lv}</span>` : "";
        }).join("")
      : "";
    bar.innerHTML = relHtml + curseHtml + dbHtml;
  }

  const syns = state.data?.profile?.synergies || [];
  const hybrids = state.data?.profile?.hybridSynergies || [];
  const combos = state.data?.profile?.squadCombos || [];
  const fTracks = (state.data?.profile?.forgeTracks || []).filter((t) => Number(t.count || 0) > 0);
  for (const sbarId of ["spireSynergyBar", "armorySynergyBar"]) {
    const sbar = $(sbarId);
    if (!sbar) continue;
    const synHtml = `<span class="synergy-bar-title">流派羁绊共鸣：</span>` + syns.map((s) => {
      const tCls = s.activeTier === 3 ? "tier3" : (s.activeTier === 2 ? "tier2" : (s.activeTier === 1 ? "tier1" : ""));
      const nextTarget = s.activeTier === 0 ? 2 : (s.activeTier === 1 ? 4 : 6);
      const tip = (s.tiers || []).map((t) => `${t.title}：${t.desc}`).join("\n");
      return `<span class="syn-chip ${tCls}" title="${tip}">${s.icon} ${s.name} <span class="syn-cnt">${s.count}/${nextTarget}</span></span>`;
    }).join("");
    const hybHtml = hybrids.length
      ? `<div class="hybrid-row"><span class="synergy-bar-title" style="color:#a7f3d0">跨流派融合技：</span>` + hybrids.map((h) => {
          return `<span class="hybrid-chip ${h.active ? "active" : ""}" title="需求：${h.reqLabel}\n${h.desc}">${h.icon} ${h.name}${h.active ? " ✓" : ` (${h.reqLabel})`}</span>`;
        }).join("") + `</div>`
      : "";
    const comboHtml = combos.length
      ? `<div class="combo-row"><span class="synergy-bar-title" style="color:#7dd3fc">多兵种连携：</span>` + combos.map((c) => {
          return `<span class="combo-chip ${c.active ? "active" : ""}" title="${c.desc}">${c.icon} ${c.name} ${c.active ? "✓" : `(${c.ownedCount}/${c.totalCount})`}</span>`;
        }).join("") + `</div>`
      : "";
    const forgeHtml = fTracks.length
      ? `<div class="forge-track-row"><span class="synergy-bar-title" style="color:#fcd34d">专精锻造+：</span>` + fTracks.map((t) => {
          return `<span class="forge-track-chip" title="${t.desc}">${t.icon} ${t.name} Lv.${t.count} (${t.perStack})</span>`;
        }).join("") + `</div>`
      : "";
    sbar.innerHTML = synHtml + hybHtml + comboHtml + forgeHtml;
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
  const ascLv = Number(run.ascensionLevel || 0);
  const maxAsc = Number(profile.maxUnlockedAscension || 0);
  $("runSeedTag").textContent = `Seed #${run.seed} · 进阶 A${ascLv} · ❤ ${run.lives ?? 3}/${run.maxLives ?? 3}${run.cleared ? " · ★ 远征凯旋!" : run.failed ? " · 💀 续航耗尽" : ` · 第 ${run.currentFloor}/8 层`}`;

  const ascSel = $("ascSelect");
  if (ascSel) {
    const defaultPick = Math.min(maxAsc, run.cleared ? Math.min(10, ascLv + 1) : ascLv);
    const chosenVal = state.selectedAscension !== undefined ? Math.min(maxAsc, Number(state.selectedAscension)) : defaultPick;
    ascSel.innerHTML = "";
    for (let lv = 0; lv <= maxAsc; lv++) {
      const tierInfo = (catalog.ascensionTiers || []).find((a) => Number(a.level) === lv);
      const opt = document.createElement("option");
      opt.value = String(lv);
      opt.textContent = tierInfo ? `${tierInfo.name} (${tierInfo.maxLives}❤)` : `A${lv}`;
      opt.selected = lv === chosenVal;
      ascSel.appendChild(opt);
    }
    ascSel.onchange = () => { state.selectedAscension = Number(ascSel.value); };
  }

  const clearBanner = $("clearBanner");
  if (run.cleared) {
    const cs = run.lastClearSummary || {};
    const docObj = cs.doctrineId ? findDoctrine(cs.doctrineId) : null;
    clearBanner.className = "clear-banner card";
    clearBanner.innerHTML = `
      <div class="card-row" style="flex-wrap:wrap;gap:12px">
        <div>
          <strong style="font-size:16px;color:var(--gold)">🏆 本轮远征已完全通关第 8 层终极决战（已解锁进阶 A${profile.maxUnlockedAscension ?? 0}）！</strong>
          <div class="muted" style="margin-top:4px;color:#fef08a">
            获颁 <strong>+${cs.medals ?? 2} 枚远征勋章</strong>（基础 ${cs.base ?? 2} + 难度 ${cs.diffBonus ?? 0}${cs.ascensionBonus ? ` + 进阶 ${cs.ascensionBonus}` : ""} + 契约 ${cs.contractBonus ?? 0}${cs.firstDocBonus ? ` + ${docObj ? docObj.name : "学派"}首通 ${cs.firstDocBonus}` : ""}）
          </div>
        </div>
        <button class="btn btn-gold" id="btnGoMetaFromClear">前往「远征殿堂」永久升级</button>
      </div>
    `;
    $("btnGoMetaFromClear").onclick = () => switchTab("meta");
  } else if (run.failed) {
    clearBanner.className = "clear-banner card fail-banner";
    clearBanner.innerHTML = `
      <div class="card-row" style="flex-wrap:wrap;gap:12px">
        <div>
          <strong style="font-size:16px;color:#fca5a5">💀 本轮攀登远征续航生命已耗尽（❤ 0/${run.maxLives ?? 3}）</strong>
          <div class="muted" style="margin-top:4px;color:#fecaca">
            请开启新一轮远征继续挑战${run.failRewarded ? "（已抵达第5+层，获颁 +1 远征抚恤勋章！）" : "（进入第5+层后战败可获 +1 保底勋章）"}。
          </div>
        </div>
        <div class="btn-row">
          <button class="btn btn-secondary" id="btnRestartFromFailKeep">开启新远征（保留解锁）</button>
          <button class="btn btn-ghost" id="btnRestartFromFailFresh">纯净开局</button>
        </div>
      </div>
    `;
    $("btnRestartFromFailKeep").onclick = () => $("btnNewRunKeep").click();
    $("btnRestartFromFailFresh").onclick = () => $("btnNewRunFresh").click();
  } else {
    clearBanner.classList.add("hidden");
  }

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
      if (m?.mapEdition === "umojan") parts.push("⚡尤摩扬重制");
      if (m?.mapStyleLabel) parts.push(m.mapStyleLabel);
      if (m?.terranSwapped) parts.push("泰伦换装");
      parts.push(formatMissionAllyText(m, profile, "compact"));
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
    const forgeCands = getForgeEligibleCards();
    const curses = profile.run?.curses || [];
    const forgeCost = profile.shopForgeCost ?? effectiveCost(130);
    const purgeCost = profile.shopPurgeCost ?? effectiveCost(100);
    detail.innerHTML = `
      <h3>🛒 ${sel.title}</h3>
      <p class="muted">第 ${sel.floor} 层黑市军火商。抵达后可购买货物、精工锻造或净化诅咒，完毕点击「离开商店」。</p>
      <div id="shopStockWrap" class="shop-stock-wrap"></div>
      <div id="shopServiceWrap"></div>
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
    const svcWrap = $("shopServiceWrap");
    if (sel.status === "available") {
      const forgeCands = getForgeEligibleCards();
      const selCard = forgeCands.find((x) => x.id === state.shopForgeId) || forgeCands[0] || null;
      const fBox = document.createElement("div");
      fBox.className = "shop-service-box";
      if (!forgeCands.some((x) => x.id === state.shopForgeId)) {
        state.shopForgeId = forgeCands[0]?.id || "";
      }
      fBox.innerHTML = `
        <div class="card-row">
          <div>
            <div class="perk-name">⚒ 精工锻造台（升级为 + 版）</div>
            <div class="perk-desc">局内专精强化 + 主羁绊计数翻倍（每店限 1 次）</div>
          </div>
          <button class="btn btn-gold btn-sm" id="btnShopForge" ${sel.shopForgedUsed || !forgeCands.length || profile.credits < forgeCost ? "disabled" : ""}>
            ${sel.shopForgedUsed ? "已锻造" : !forgeCands.length ? "无可锻造" : `锻造 · ${forgeCost}`}
          </button>
        </div>
        ${forgeCands.length && !sel.shopForgedUsed ? `<select id="shopForgeSelect">${forgeCands.map((c) => `<option value="${c.id}" ${c.id === state.shopForgeId ? "selected" : ""}>${c.label}</option>`).join("")}</select><div id="shopForgePreview" class="forge-preview">${selCard?.forgeDesc || ""}</div>` : ""}
      `;
      svcWrap.appendChild(fBox);
      if (forgeCands.length && !sel.shopForgedUsed) {
        $("shopForgeSelect").onchange = (ev) => {
          state.shopForgeId = ev.target.value;
          const curC = forgeCands.find((x) => x.id === state.shopForgeId);
          if ($("shopForgePreview")) $("shopForgePreview").textContent = curC?.forgeDesc || "";
        };
        $("btnShopForge").onclick = async () => {
          try {
            const cardId = $("shopForgeSelect").value;
            const res = await apiPost("/api/shop/forge", { nodeId: sel.id, cardId });
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
      }

      if (curses.length) {
        const pBox = document.createElement("div");
        pBox.className = "shop-service-box";
        pBox.innerHTML = `
          <div class="perk-name" style="color:#fecaca">✨ 黑市净化渠道（移除 1 张诅咒 · ${sel.shopPurgedUsed ? "本轮已用" : `${purgeCost} 军费`}）</div>
          <div class="btn-row" id="shopPurgeBtns"></div>
        `;
        const pBtns = pBox.querySelector("#shopPurgeBtns");
        for (const cid of curses) {
          const cObj = findCurse(cid);
          const pb = document.createElement("button");
          pb.className = "btn btn-danger btn-sm";
          pb.textContent = `净化 ${cObj ? cObj.icon + cObj.name : cid}`;
          pb.disabled = Boolean(sel.shopPurgedUsed) || profile.credits < purgeCost;
          pb.onclick = async () => {
            try {
              const res = await apiPost("/api/shop/purge", { nodeId: sel.id, curseId: cid });
              showToast(res.message);
              await refresh();
            } catch (e) { showToast(e.message, true); }
          };
          pBtns.appendChild(pb);
        }
        svcWrap.appendChild(pBox);
      }

      const dbEntriesShop = Object.entries(profile.run?.drawbacks || {}).filter(([, lv]) => Number(lv) > 0);
      const relieveCost = profile.shopRelieveCost ?? effectiveCost(90);
      if (dbEntriesShop.length) {
        const dbBox = document.createElement("div");
        dbBox.className = "shop-service-box";
        dbBox.innerHTML = `
          <div class="perk-name" style="color:#fed7aa">🔧 黑市整肃卸压（移除 1 层负面负担 · ${sel.shopDrawbackRelieved ? "本轮已用" : `${relieveCost} 军费`}）</div>
          <div class="btn-row" id="shopRelieveBtns"></div>
        `;
        const dbBtns = dbBox.querySelector("#shopRelieveBtns");
        for (const [dbid, lv] of dbEntriesShop) {
          const dObj = findDrawback(dbid);
          const rb = document.createElement("button");
          rb.className = "btn btn-secondary btn-sm";
          rb.textContent = `卸除 ${dObj ? dObj.icon + dObj.name : dbid} (Lv.${lv})`;
          rb.disabled = Boolean(sel.shopDrawbackRelieved) || profile.credits < relieveCost;
          rb.onclick = async () => {
            try {
              const res = await apiPost("/api/shop/relieve-drawback", { nodeId: sel.id, drawbackId: dbid });
              showToast(res.message);
              await refresh();
            } catch (e) { showToast(e.message, true); }
          };
          dbBtns.appendChild(rb);
        }
        svcWrap.appendChild(dbBox);
      }

      const reforgeCands = getReforgeEligibleCards();
      const reforgeCost = profile.shopReforgeCost ?? effectiveCost(40);
      const rfBox = document.createElement("div");
      rfBox.className = "shop-service-box";
      if (!reforgeCands.some((x) => x.id === state.shopReforgeId)) {
        state.shopReforgeId = reforgeCands[0]?.id || "";
      }
      rfBox.innerHTML = `
        <div class="card-row">
          <div>
            <div class="perk-name">♻ 战术重构熔炉（拆解换定向 3 选 1）</div>
            <div class="perk-desc">拆解 1 张已拥有卡牌，回收 +100 军费并触发主流行派定向 3 选 1（每店限 1 次）</div>
          </div>
          <button class="btn btn-secondary btn-sm" id="btnShopReforge" ${sel.shopReforgedUsed || !reforgeCands.length || profile.credits < reforgeCost ? "disabled" : ""}>
            ${sel.shopReforgedUsed ? "已重构" : !reforgeCands.length ? "无可拆解" : `重构 · ${reforgeCost}`}
          </button>
        </div>
        ${reforgeCands.length && !sel.shopReforgedUsed ? `<select id="shopReforgeSelect">${reforgeCands.map((c) => `<option value="${c.id}" ${c.id === state.shopReforgeId ? "selected" : ""}>${c.label}</option>`).join("")}</select>` : ""}
      `;
      svcWrap.appendChild(rfBox);
      if (reforgeCands.length && !sel.shopReforgedUsed) {
        $("shopReforgeSelect").onchange = (ev) => { state.shopReforgeId = ev.target.value; };
        $("btnShopReforge").onclick = async () => {
          try {
            const cardId = $("shopReforgeSelect").value;
            const res = await apiPost("/api/shop/reforge", { nodeId: sel.id, cardId });
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
      }

      $("btnLeaveShop").onclick = async () => {
        try {
          const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id });
          showToast(res.message);
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
    }
  } else if (sel.type === "camp") {
    const forgeCands = getForgeEligibleCards();
    const reforgeCands = getReforgeEligibleCards();
    const curses = profile.run?.curses || [];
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
      const dbEntriesCamp = Object.entries(profile.run?.drawbacks || {}).filter(([, lv]) => Number(lv) > 0);
      const fullLives = (profile.run?.lives ?? 3) >= (profile.run?.maxLives ?? 3);
      for (const act of catalog.campActions || []) {
        const realCost = effectiveCost(act.cost);
        const noForge = act.requiresTarget === "forge" && !forgeCands.length;
        const noReforge = act.requiresTarget === "reforge" && !reforgeCands.length;
        const noCurse = act.requiresTarget === "curse" && !curses.length;
        const noDb = act.requiresTarget === "drawback" && !dbEntriesCamp.length;
        const isFullHp = act.id === "repair_morale" && fullLives;
        const b = document.createElement("button");
        b.className = "choice-btn";
        b.innerHTML = `<strong>${act.title}${realCost > 0 ? ` (${realCost} 军费)` : " (免费)"}</strong><div class="perk-desc">${noForge ? "当前暂无可锻造的已拥有卡牌。" : noReforge ? "当前暂无可拆解重构的已拥有卡牌。" : noCurse ? "当前未携带任何持续诅咒。" : noDb ? "当前未携带任何负面负担。" : isFullHp ? "当前远征续航生命已满，无需恢复。" : act.desc}</div>`;
        b.disabled = (realCost > 0 && profile.credits < realCost) || noForge || noReforge || noCurse || noDb || isFullHp;
        b.onclick = async () => {
          if (act.requiresTarget) {
            state.campTargetMode = state.campTargetMode === act.id ? "" : act.id;
            renderSpire();
            return;
          }
          try {
            const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: act.id });
            state.campTargetMode = "";
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        wrap.appendChild(b);

        if (state.campTargetMode === act.id) {
          const panel = document.createElement("div");
          panel.className = "target-picker-panel";
          if (act.requiresTarget === "forge") {
            panel.innerHTML = `<div class="perk-name" style="margin-bottom:6px">选择要锻造为「+」的卡牌：</div>`;
            for (const c of forgeCands) {
              const tb = document.createElement("button");
              tb.className = "choice-btn";
              tb.textContent = `⚒ ${c.label}`;
              tb.onclick = async () => {
                try {
                  const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: act.id, targetId: c.id });
                  state.campTargetMode = "";
                  showToast(res.message);
                  await refresh();
                } catch (e) { showToast(e.message, true); }
              };
              panel.appendChild(tb);
            }
          } else if (act.requiresTarget === "reforge") {
            panel.innerHTML = `<div class="perk-name" style="margin-bottom:6px;color:var(--cyan)">选择要拆解重构的卡牌（返还 +100 军费并触发定向 3 选 1）：</div>`;
            for (const c of reforgeCands) {
              const tb = document.createElement("button");
              tb.className = "choice-btn";
              tb.textContent = `♻ ${c.label}`;
              tb.onclick = async () => {
                try {
                  const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: act.id, targetId: c.id });
                  state.campTargetMode = "";
                  showToast(res.message);
                  await refresh();
                } catch (e) { showToast(e.message, true); }
              };
              panel.appendChild(tb);
            }
          } else if (act.requiresTarget === "curse") {
            panel.innerHTML = `<div class="perk-name" style="margin-bottom:6px;color:#fecaca">选择要净化的诅咒：</div>`;
            for (const cid of curses) {
              const cObj = findCurse(cid);
              const tb = document.createElement("button");
              tb.className = "choice-btn";
              tb.textContent = `✨ 净化 ${cObj ? `${cObj.icon} ${cObj.name} — ${cObj.desc}` : cid}`;
              tb.onclick = async () => {
                try {
                  const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: act.id, targetId: cid });
                  state.campTargetMode = "";
                  showToast(res.message);
                  await refresh();
                } catch (e) { showToast(e.message, true); }
              };
              panel.appendChild(tb);
            }
          } else if (act.requiresTarget === "drawback") {
            panel.innerHTML = `<div class="perk-name" style="margin-bottom:6px;color:#fed7aa">选择要卸除 1 层的负面负担：</div>`;
            for (const [dbid, lv] of dbEntriesCamp) {
              const dObj = findDrawback(dbid);
              const tb = document.createElement("button");
              tb.className = "choice-btn";
              tb.textContent = `🔧 卸除 ${dObj ? `${dObj.icon} ${dObj.name} (Lv.${lv}) — ${dObj.perStack}` : dbid}`;
              tb.onclick = async () => {
                try {
                  const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: act.id, targetId: dbid });
                  state.campTargetMode = "";
                  showToast(res.message);
                  await refresh();
                } catch (e) { showToast(e.message, true); }
              };
              panel.appendChild(tb);
            }
          }
          wrap.appendChild(panel);
        }
      }
    }
  } else if (sel.type === "event") {
    const ev = catalog.events[sel.eventId];
    const forgeCands = getForgeEligibleCards();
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
        if (ch.addsCurse) b.style.borderColor = "rgba(248, 113, 113, 0.65)";
        b.textContent = realCost > 0 && realCost !== ch.cost ? `${ch.label} [折后 ${realCost}]` : ch.label;
        b.disabled = realCost > 0 && profile.credits < realCost;
        b.onclick = async () => {
          if (ch.requiresTarget === "forge" && forgeCands.length) {
            state.eventTargetChoiceId = state.eventTargetChoiceId === ch.id ? "" : ch.id;
            renderSpire();
            return;
          }
          try {
            const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: ch.id });
            state.eventTargetChoiceId = "";
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        wrap.appendChild(b);

        if (state.eventTargetChoiceId === ch.id && ch.requiresTarget === "forge" && forgeCands.length) {
          const panel = document.createElement("div");
          panel.className = "target-picker-panel";
          panel.innerHTML = `<div class="perk-name" style="margin-bottom:6px">选择免费锻造为「+」的卡牌：</div>`;
          for (const c of forgeCands) {
            const tb = document.createElement("button");
            tb.className = "choice-btn";
            tb.textContent = `⚒ ${c.label}`;
            tb.onclick = async () => {
              try {
                const res = await apiPost("/api/route/node/resolve", { nodeId: sel.id, choiceId: ch.id, targetId: c.id });
                state.eventTargetChoiceId = "";
                showToast(res.message);
                await refresh();
              } catch (e) { showToast(e.message, true); }
            };
            panel.appendChild(tb);
          }
          wrap.appendChild(panel);
        }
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

    const hasPendingDraft = Boolean((run.pendingRelicDraft || []).length || (run.pendingCardDraft || []).length);
    const launchBlocked = busy || sel.status !== "available" || Boolean(run.failed) || hasPendingDraft;
    const launchLabel = run.failed
      ? "续航生命已耗尽（请新开远征）"
      : hasPendingDraft
        ? "请先挑选战利品 / 遗物"
        : sel.status === "completed"
          ? "✓ 已征服该节点"
          : sel.status !== "available"
            ? "需先完成前置节点"
            : busy
              ? "对局进行中..."
              : "启动出击（进入 SC2）";

    detail.innerHTML = `
      <div class="card-row">
        <h3>⚔ ${sel.title}</h3>
        <div style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">
          <span class="m-tag ${m?.race || "terran"}">${m ? m.campaign : ""}${m?.mapStyleLabel ? ` · ${m.mapStyleLabel}` : ""}${m?.terranSwapped ? " · 泰伦换装" : ""}</span>
          ${m?.mapEdition === "umojan" ? `<span class="m-tag umojan">⚡ 尤摩扬重制</span>` : ""}
        </div>
      </div>
      <p class="muted" style="margin-top:6px">${m ? m.summary : ""}</p>
      ${m?.umojanHighlights ? `<div class="muted" style="font-size:12px;margin-top:4px;color:#67e8f9">🗺 重制差异化特性：${m.umojanHighlights}</div>` : ""}
      ${m?.mapEdition === "umojan" ? `<div class="muted" style="font-size:11px;margin-top:3px;color:#93c5fd">⚖ 尤摩扬敌军强度校准：自动降档原版波次并折半威胁/进阶倍率，杜绝双倍叠加强度</div>` : ""}
      <div class="kv"><span>战区敌军压迫</span><strong style="color:#f87171">🔥 Lv.${threatLvl}${threatObj ? ` · ${threatObj.label}` : ""}</strong></div>
      ${threatObj && threatLvl > 1 ? `<div class="muted" style="font-size:12px;margin-top:2px;color:#fca5a5">${threatObj.desc}</div>` : ""}
      <div class="kv"><span>战区协同类型</span><strong style="color:${(m?.hasAlly || getAiAllyMode(profile) !== "off") ? "var(--green)" : "var(--cyan)"}">${formatMissionAllyText(m, profile, "detailed")}</strong></div>
      ${(mutHtml || mechHtml) ? `<div class="mut-box">${mutHtml}${mechHtml}</div>` : ""}
      <div class="kv"><span>预估胜利军费</span><strong style="color:var(--gold)">${estReward} (+${totalBonus}%)</strong></div>
      <div class="kv"><span>战后特殊掉落</span><strong>${sel.grantsRelic ? "🎁 遗物 3 选 1" : "常规结算"}</strong></div>
      <div class="kv"><span>附加风险</span><strong>${sel.forcedContract ? `强制契约 (${sel.forcedContract})` : sel.eliteRisk ? "高危精英战区" : "标准战区"}${sel.dualContract ? " · 允许双契约(A9)" : ""}</strong></div>
      <div style="margin-top:14px">
        <button class="btn btn-primary" style="width:100%" id="btnLaunchNode" ${launchBlocked ? "disabled" : ""}>
          ${launchLabel}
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
  const allyWrap = $("aiAllyChoices");
  const allyDesc = $("aiAllyDesc");
  if (allyWrap) {
    const activeAlly = getAiAllyMode(profile);
    const allyModes = catalog.aiAllyModes || [];
    allyWrap.innerHTML = "";
    for (const am of allyModes) {
      const b = document.createElement("button");
      b.className = "seg-btn" + (activeAlly === am.id ? " active" : "");
      b.textContent = am.label;
      b.onclick = () => updateSetting({ aiAllyMode: am.id });
      allyWrap.appendChild(b);
    }
    const activeObj = allyModes.find((am) => am.id === activeAlly);
    if (allyDesc) allyDesc.textContent = activeObj ? activeObj.desc : "";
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
  const forgedSet = new Set(profile.forgedCards || []);
  const unitPerkLimit = profile.unitPerkLimit || 2;
  const maxSlots = profile.maxTechSlots || 8;
  const usedSlots = profile.usedTechSlots || 0;
  $("techSlotHeaderBadge").textContent = `槽位 ${usedSlots}/${maxSlots}`;

  const unitMap = Object.fromEntries(catalog.units.map((u) => [u.id, u]));
  const perkMap = {};
  for (const u of catalog.units) {
    for (const p of u.perks) perkMap[p.id] = { ...p, unitId: u.id, unitName: u.name };
  }
  for (const dp of catalog.doctrinePerks || []) {
    perkMap[dp.id] = { ...dp };
  }
  const regMap = Object.fromEntries((catalog.regularUpgrades || []).map((r) => [r.id, r]));

  // 统一全池刷新按钮与本层补给买次
  const buysLeft = Number(run.floorBuysLeft ?? 2);
  const buysMax = Number(run.floorBuysMax ?? 2);
  if ($("floorBuysTag")) {
    $("floorBuysTag").textContent = `本层补给买次 ${buysLeft}/${buysMax}`;
    $("floorBuysTag").className = "slot-counter-badge" + (buysLeft <= 0 ? " full" : "");
  }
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
  const lockedSet = new Set(draft.lockedOffers || []);
  const maxLocks = profile.maxLockedOffers ?? 2;
  $("lockCountTag").textContent = `锁定 ${lockedSet.size}/${maxLocks}`;

  const uDraftEl = $("unitDraftList");
  uDraftEl.innerHTML = "";
  const uOffers = draft.unitOffers || [];
  const halfSet = new Set(draft.halfPriceIds || []);
  if (!uOffers.length) {
    uDraftEl.innerHTML = `<div class="muted">全部 ${catalog.units.length} 种皇家精锐已解锁！</div>`;
  } else {
    for (const uid of uOffers) {
      const u = unitMap[uid];
      if (!u) continue;
      const done = unlockedUnits.has(uid);
      const isHalf = halfSet.has(uid);
      const isLocked = lockedSet.has(uid) && !done;
      const baseCost = effectiveCost(u.unlockCost, false);
      const cost = effectiveCost(u.unlockCost, isHalf);
      const row = document.createElement("div");
      row.className = "draft-item" + (done ? " bought" : "") + (isLocked ? " locked" : "");
      const skillPreview = (u.rankSkills || []).map((sk) => `${sk.star}${sk.name}`).join(" / ");
      row.innerHTML = `
        <div>
          <div class="perk-name">${u.name} <span class="unit-cost-tag">${u.inGameCost}</span>${isHalf && !done ? '<span class="half-badge">🔥 半价</span>' : ""}</div>
          <div class="perk-desc">${u.baseStats ? `【${u.baseStats}】` : ""}${u.role}${skillPreview ? ` · 升星：${skillPreview}` : ""}</div>
        </div>
        <div class="draft-actions">
          ${!done ? `<button class="btn-lock ${isLocked ? "locked" : ""}" title="锁定保留至下次刷新">${isLocked ? "🔒已锁" : "锁定"}</button>` : ""}
          <button class="btn ${done ? "btn-toggle-on" : "btn-gold"} btn-sm btn-buy" ${done || buysLeft <= 0 || profile.credits < cost ? "disabled" : ""} title="${buysLeft <= 0 ? "本层补给池买次已耗尽" : ""}">
            ${done ? "已招募" : buysLeft <= 0 ? "买次已尽" : isHalf ? `招募 · <s class="old-price">${baseCost}</s> ${cost}` : `招募 · ${cost}`}
          </button>
        </div>
      `;
      if (!done) {
        row.querySelector(".btn-lock").onclick = async () => {
          try {
            await apiPost("/api/draft/lock", { itemId: uid, locked: !isLocked });
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        row.querySelector(".btn-buy").onclick = async () => {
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
      const isLocked = lockedSet.has(pid) && !done;
      const baseCost = effectiveCost(p.cost, false);
      const cost = effectiveCost(p.cost, isHalf);
      const row = document.createElement("div");
      row.className = "draft-item" + (done ? " bought" : "") + (isLocked ? " locked" : "");
      row.innerHTML = `
        <div>
          <div class="perk-name"><span class="cat-badge ${p.unitId === "__all__" ? "doctrine" : "elite"}">${p.unitName}</span> ${p.name}${isHalf && !done ? '<span class="half-badge">🔥 半价</span>' : ""}${renderTagChips(p.tags)}</div>
          <div class="perk-desc">${p.desc}</div>
          ${p.forgeDesc ? `<div class="forge-preview">${p.forgeDesc}</div>` : ""}
        </div>
        <div class="draft-actions">
          ${!done ? `<button class="btn-lock ${isLocked ? "locked" : ""}" title="锁定保留至下次刷新">${isLocked ? "🔒已锁" : "锁定"}</button>` : ""}
          <button class="btn ${done ? "btn-toggle-on" : "btn-gold"} btn-sm btn-buy" ${done || buysLeft <= 0 || profile.credits < cost ? "disabled" : ""} title="${buysLeft <= 0 ? "本层补给池买次已耗尽" : ""}">
            ${done ? "已获取" : buysLeft <= 0 ? "买次已尽" : isHalf ? `装配 · <s class="old-price">${baseCost}</s> ${cost}` : `装配 · ${cost}`}
          </button>
        </div>
      `;
      if (!done) {
        row.querySelector(".btn-lock").onclick = async () => {
          try {
            await apiPost("/api/draft/lock", { itemId: pid, locked: !isLocked });
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        row.querySelector(".btn-buy").onclick = async () => {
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
      const isLocked = lockedSet.has(rid) && !done;
      const baseCost = effectiveCost(rg.cost, false);
      const cost = effectiveCost(rg.cost, isHalf);
      const row = document.createElement("div");
      row.className = "draft-item" + (done ? " bought" : "") + (isLocked ? " locked" : "");
      row.innerHTML = `
        <div>
          <div class="perk-name"><span class="cat-badge ${rg.category}">${rg.categoryLabel}</span> ${rg.name}${isHalf && !done ? '<span class="half-badge">🔥 半价</span>' : ""}${renderTagChips(rg.tags)}</div>
          <div class="perk-desc">${rg.desc}</div>
          ${rg.forgeDesc ? `<div class="forge-preview">${rg.forgeDesc}</div>` : ""}
        </div>
        <div class="draft-actions">
          ${!done ? `<button class="btn-lock ${isLocked ? "locked" : ""}" title="锁定保留至下次刷新">${isLocked ? "🔒已锁" : "锁定"}</button>` : ""}
          <button class="btn ${done ? "btn-toggle-on" : "btn-gold"} btn-sm btn-buy" ${done || buysLeft <= 0 || profile.credits < cost ? "disabled" : ""} title="${buysLeft <= 0 ? "本层补给池买次已耗尽" : ""}">
            ${done ? "已研发" : buysLeft <= 0 ? "买次已尽" : isHalf ? `研发 · <s class="old-price">${baseCost}</s> ${cost}` : `研发 · ${cost}`}
          </button>
        </div>
      `;
      if (!done) {
        row.querySelector(".btn-lock").onclick = async () => {
          try {
            await apiPost("/api/draft/lock", { itemId: rid, locked: !isLocked });
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
        row.querySelector(".btn-buy").onclick = async () => {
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
  const focusUnitId = run.focusUnitId || "";
  $("unlockedCountTag").textContent = `${unlockedUnits.size}/${catalog.units.length}`;
  const ownedGrid = $("ownedUnitGrid");
  ownedGrid.innerHTML = "";
  for (const u of catalog.units) {
    if (!unlockedUnits.has(u.id)) continue;
    const card = document.createElement("div");
    card.className = "card unit-card";
    const isFocused = focusUnitId === u.id;
    const rankHtml = (u.rankSkills || []).map(
      (sk) => `<div class="rank-skill-row"><span class="rank-star">${sk.star}</span><strong>${sk.name}</strong>：${sk.desc}</div>`
    ).join("");
    const activeHtml = u.activeSkill
      ? `<div class="unit-active-skill-box">🎯 <strong>主动技能 · ${u.activeSkill.name}</strong> (${u.activeSkill.cooldown})：${u.activeSkill.desc}</div>`
      : "";
    const unitEqCnt = u.perks.filter((p) => equippedPerks.has(p.id)).length;
    card.innerHTML = `
      <div class="unit-head">
        <div>
          <span class="unit-name">${u.name}</span>
          <span class="unit-sub">${u.subtitle}</span>
        </div>
        <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
          <button class="unit-focus-btn ${isFocused ? "focused" : ""}" type="button" title="设为定向专注：空投/天赋池权重显著提高">${isFocused ? "⭐ 专注中(60%)" : "☆ 设为专注"}</button>
          <span class="slot-counter-badge" style="margin:0;font-size:11px">天赋 ${unitEqCnt}/${unitPerkLimit}</span>
          <span class="unit-cost-tag">${u.inGameCost}</span>
        </div>
      </div>
      ${(u.baseStats || rankHtml) ? `<div class="rank-skills-box"><div class="rank-skills-head">${u.baseStats || ""} · 3★累计成长：+80%生命 / +63%伤害 / +44%攻速</div>${rankHtml}</div>` : ""}
      ${activeHtml}
      <div class="perk-list"></div>
    `;
    card.querySelector(".unit-focus-btn").onclick = async () => {
      try {
        await apiPost("/api/unit/focus", { unitId: isFocused ? "" : u.id });
        showToast(isFocused ? `已取消「${u.name}」的定向专注` : `已将「${u.name}」设为定向专注：空投舱 60% 定向且天赋池权重×3！`);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
    const list = card.querySelector(".perk-list");
    for (const p of u.perks) {
      const isOwned = ownedPerks.has(p.id);
      const isEq = equippedPerks.has(p.id);
      const isForged = forgedSet.has(p.id);
      const row = document.createElement("div");
      row.className = "perk-row" + (isEq ? " equipped" : "");
      row.innerHTML = `
        <div>
          <div class="perk-name">${isOwned ? p.name : `🔒 ${p.name}（在天赋池刷新获取）`}${isForged ? '<span class="forge-badge">+ 精炼</span>' : ""}${renderTagChips(p.tags)}</div>
          <div class="perk-desc">${p.desc}</div>
          ${p.forgeDesc ? `<div class="forge-preview">${p.forgeDesc}</div>` : ""}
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
      const isForged = forgedSet.has(dp.id);
      const card = document.createElement("div");
      card.className = "card";
      card.innerHTML = `
        <div class="card-row">
          <div>
            <div class="perk-name"><span class="cat-badge doctrine">精锐战法</span> ${dp.name}${isForged ? '<span class="forge-badge">+ 精炼</span>' : ""}${renderTagChips(dp.tags)}</div>
            <div class="perk-desc">${dp.desc}</div>
            ${dp.forgeDesc ? `<div class="forge-preview">${dp.forgeDesc}</div>` : ""}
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
      const isForged = forgedSet.has(rg.id);
      const card = document.createElement("div");
      card.className = "card";
      card.innerHTML = `
        <div class="card-row">
          <div>
            <div class="perk-name"><span class="cat-badge ${rg.category}">${rg.categoryLabel}</span> ${rg.name}${isForged ? '<span class="forge-badge">+ 精炼</span>' : ""}${renderTagChips(rg.tags)}</div>
            <div class="perk-desc">${rg.desc}</div>
            ${rg.forgeDesc ? `<div class="forge-preview">${rg.forgeDesc}</div>` : ""}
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
  const { catalog, launch, content, profile } = state.data;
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
            <span class="m-tag ${m.race}">${m.campaign}${m.mapStyleLabel ? ` · ${m.mapStyleLabel}` : ""}${m.terranSwapped ? " · 泰伦换装" : ""}</span>
            ${m.mapEdition === "umojan" ? `<span class="m-tag umojan">⚡ 尤摩扬重制</span>` : ""}
            ${m.hasAlly ? `<span class="m-tag ally">${formatMissionAllyText(m, profile, "badge")}</span>` : `<span class="m-tag ${getAiAllyMode(profile) !== "off" ? "ally" : ""}">${formatMissionAllyText(m, profile, "badge")}</span>`}
          </div>
          <span style="color:var(--gold);font-size:12px">${tierTxt} (威胁Lv.${threatLv}) ${"★".repeat(m.difficultyStars)}</span>
        </div>
        <div class="m-title">${m.name}</div>
        <p class="m-desc">${m.summary}</p>
        ${m.umojanHighlights ? `<div class="muted" style="font-size:11px;margin-top:4px;color:#67e8f9">⚡ ${m.umojanHighlights}</div>` : ""}
      </div>
      <div class="m-foot">
        <span class="practice-note">🧪 练习模式 · 不计攀登军费/续航</span>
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
    ? `完整就绪 (MOD + ${content.mapsReady}/${content.mapsTotal} 张地图${content.umojanActive ? ` + 尤摩扬重制依赖 ${content.umojanModsReady}/${content.umojanModsTotal}` : ""})`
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

function calcMetaCost(u, curLv) {
  const base = u.baseCost || 1;
  if (u.costMode === "linear2") return base + curLv * 2;
  if (u.costMode === "linear1") return base + curLv;
  return base + Math.floor(curLv / 2);
}

function renderMeta() {
  const { profile, catalog } = state.data;
  const meta = profile.meta || {};
  const upgrades = meta.upgrades || {};
  const clearedDocs = new Set(meta.clearedDoctrines || []);
  const diffLabel = (catalog.difficulties || []).find((d) => d.id === meta.highestDifficultyCleared)?.label || "暂无";

  $("metaStatCards").innerHTML = `
    <div class="card stat-card"><div class="stat-num" style="color:var(--gold)">${meta.medals ?? 0}</div><div class="stat-label">可用远征勋章</div></div>
    <div class="card stat-card"><div class="stat-num">${meta.totalClears ?? 0}</div><div class="stat-label">完全通关次数</div></div>
    <div class="card stat-card"><div class="stat-num" style="color:var(--green)">${diffLabel}</div><div class="stat-label">最高通关难度</div></div>
    <div class="card stat-card"><div class="stat-num" style="color:var(--purple)">${meta.totalMedalsEarned ?? 0}</div><div class="stat-label">累计获得勋章</div></div>
  `;

  $("metaDoctrineBadges").innerHTML = (catalog.doctrines || []).map((d) => {
    const done = clearedDocs.has(d.id);
    return `<span class="doc-clear-chip ${done ? "done" : ""}">${d.icon} ${d.name} ${done ? "★ 已首通" : "（未首通 +2勋章）"}</span>`;
  }).join("");

  const grid = $("metaUpgradeGrid");
  grid.innerHTML = "";
  for (const u of catalog.metaUpgrades || []) {
    const lv = Math.min(u.maxLevel, upgrades[u.id] || 0);
    const maxed = lv >= u.maxLevel;
    const cost = calcMetaCost(u, lv);
    const pct = Math.round((lv / u.maxLevel) * 100);
    const card = document.createElement("div");
    card.className = "card meta-card" + (maxed ? " maxed" : "");
    card.innerHTML = `
      <div class="card-row">
        <div>
          <div class="perk-name">${u.icon} ${u.name}</div>
          <div class="perk-desc">${u.perLevelDesc}</div>
        </div>
        <span class="slot-counter-badge" style="margin:0">Lv.${lv}/${u.maxLevel}</span>
      </div>
      <div class="meta-progress"><div style="width:${pct}%"></div></div>
      <p class="perk-desc">${u.desc}</p>
      <div class="card-row" style="margin-top:auto">
        <span class="muted">${maxed ? "✓ 已达最高等级" : `下一级消耗 ${cost} 勋章`}</span>
        <button class="btn ${maxed ? "btn-toggle-on" : "btn-gold"} btn-sm" ${maxed || (meta.medals || 0) < cost ? "disabled" : ""}>
          ${maxed ? "已满级" : `升级 · ${cost} 勋章`}
        </button>
      </div>
    `;
    if (!maxed) {
      card.querySelector("button").onclick = async () => {
        try {
          const res = await apiPost("/api/meta/buy", { upgradeId: u.id });
          showToast(res.message);
          await refresh();
        } catch (e) { showToast(e.message, true); }
      };
    }
    grid.appendChild(card);
  }
}

function renderHero() {
  const { profile, catalog } = state.data;
  const heroCfg = catalog.hero;
  if (!heroCfg) return;
  const run = profile.run || {};
  const hero = run.hero || { archetype: "raynor_ultimate", level: 1, tiers: {} };
  const archetypes = heroCfg.archetypes || [];
  const activeArchId = hero.archetype || archetypes[0]?.id || "raynor_ultimate";
  const activeArch = archetypes.find(a => a.id === activeArchId) || archetypes[0] || {
    id: "raynor_ultimate", icon: "🎖", name: heroCfg.name, subtitle: heroCfg.subtitle,
    baseLife: 450, baseShield: 100, baseArmor: 2,
  };
  const lv = Number(hero.level || 1);
  const maxLv = Number(heroCfg.maxLevel || 10);
  const hasCrown = (run.relics || []).includes("relic_hero_crown");
  const hasReactor = (run.relics || []).includes("relic_hero_reactor");
  const effLv = lv + (hasCrown ? 2 : 0);
  const statStacks = Math.min(11, Math.max(0, effLv - 1));
  const armorBonus = lv >= 9 ? 2 : (lv >= 5 ? 1 : 0);
  const t1Pick = hero.tiers?.["1"] || "";
  const extraHp = (profile.equippedPerks || []).includes("doc_hero_banner") ? 150 : 0;
  const estLife = Number(activeArch.baseLife || 450) + statStacks * 50 + extraHp;
  const estShield = Number(activeArch.baseShield || 100) + statStacks * 20 + (lv >= 3 && t1Pick === "h_t1_aegis" ? 120 : 0);
  const estArmor = Number(activeArch.baseArmor || 2) + armorBonus + (lv >= 3 && t1Pick === "h_t1_aegis" ? 1 : 0) + (activeArch.id === "hybrid_behemoth" ? 1 : 0);
  const estDmgPct = statStacks * 6;
  const estAsPct = statStacks * 3;
  const upgCost = Number(profile.heroUpgradeCost || 0);
  const maxed = lv >= maxLv;
  const canAfford = !maxed && Number(profile.credits || 0) >= upgCost;

  const synergyBadges = [];
  if (hasCrown) synergyBadges.push(`<span class="mini-pill gold">👑 元帅权杖：升级7折 · 等效+2级</span>`);
  if (hasReactor) synergyBadges.push(`<span class="mini-pill cyan">⚡ 聚变核：技能冷却-25% · 击杀溅射</span>`);
  if ((profile.equippedPerks || []).includes("doc_hero_lonewolf")) synergyBadges.push(`<span class="mini-pill purple">⚔ 战法·孤胆突击</span>`);
  if ((profile.equippedPerks || []).includes("doc_hero_banner")) synergyBadges.push(`<span class="mini-pill green">🚩 战法·旗帜共鸣</span>`);
  if ((profile.equippedPerks || []).includes("doc_hero_drop")) synergyBadges.push(`<span class="mini-pill cyan">🪂 战法·前线空降信标</span>`);

  const archCardsHtml = archetypes.length ? `
    <div class="hero-archetype-grid" style="width:100%">
      ${archetypes.map(a => {
        const isCur = a.id === activeArch.id;
        return `
          <button class="hero-arch-card ${isCur ? "selected" : ""}" data-arch-id="${a.id}" type="button">
            <div style="display:flex;justify-content:space-between;align-items:center;width:100%">
              <span style="font-size:18px">${a.icon} <strong>${a.name}</strong></span>
              <span class="mini-pill ${isCur ? "gold" : "cyan"}">${isCur ? "✓ 当前出战" : "点击切换"}</span>
            </div>
            <div class="muted" style="font-size:12px">${a.subtitle}</div>
            <div style="font-size:12px;color:#cbd5e1">${a.desc}</div>
          </button>`;
      }).join("")}
    </div>` : "";

  $("heroOverviewCard").innerHTML = `
    ${archCardsHtml}
    <div class="hero-info-col">
      <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
        <span style="font-size:28px">${activeArch.icon || "🎖"}</span>
        <div>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
            <h2 style="margin:0;font-size:20px;color:var(--cyan)">${activeArch.name}</h2>
            <span class="hero-lv-badge">Lv.${lv} / ${maxLv}${hasCrown ? ` (等效 Lv.${effLv})` : ""}</span>
          </div>
          <div class="muted">${activeArch.subtitle || heroCfg.subtitle}</div>
        </div>
      </div>
      <div class="hero-stats-grid">
        <span class="hero-stat-pill">❤ 生命 <strong>${estLife}</strong></span>
        <span class="hero-stat-pill">💠 护盾 <strong>${estShield}</strong></span>
        <span class="hero-stat-pill">🛡 护甲 <strong>${estArmor}</strong></span>
        <span class="hero-stat-pill">🎯 成长伤害 <strong>+${estDmgPct}%</strong></span>
        <span class="hero-stat-pill">⚡ 成长攻速 <strong>+${estAsPct}%</strong></span>
      </div>
      <div class="muted" style="font-size:12px">${heroCfg.perLevelDesc}</div>
      ${synergyBadges.length ? `<div class="pill-row">${synergyBadges.join("")}</div>` : `<div class="muted" style="font-size:12px">提示：在天赋池或遗物中抽到「英雄向」组件时，可重点投资培养指挥官！</div>`}
      <div class="hero-actives-grid">
        ${(heroCfg.commanderCalldowns || []).map(sk => `
          <div class="hero-active-card">
            <div style="display:flex;justify-content:space-between"><strong>⚡ ${sk.name} (${sk.hotkey})</strong><span class="muted">${sk.cooldown}</span></div>
            <div class="muted" style="margin-top:3px">${sk.desc}</div>
          </div>`).join("")}
        ${(activeArch.activeSkills || []).map(sk => `
          <div class="hero-active-card" style="border-color:rgba(250,204,21,0.35)">
            <div style="display:flex;justify-content:space-between"><strong>🎯 ${sk.name} (${sk.hotkey})</strong><span class="muted">${sk.cooldown}</span></div>
            <div class="muted" style="margin-top:3px">${sk.desc}</div>
          </div>`).join("")}
      </div>
    </div>
    <div class="hero-upgrade-col">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span class="muted">下一级强化</span>
        <strong style="color:var(--gold)">${maxed ? "已满级" : `Lv.${lv} → Lv.${lv + 1}`}</strong>
      </div>
      <div class="meta-progress"><div style="width:${Math.round((lv / maxLv) * 100)}%"></div></div>
      <button class="btn ${maxed ? "btn-ghost" : "btn-gold"}" id="btnUpgradeHero" ${maxed || !canAfford ? "disabled" : ""}>
        ${maxed ? "★ 指挥官已达巅峰 Lv.10" : canAfford ? `花费 ${upgCost} 军费升级至 Lv.${lv + 1}` : `军费不足（需 ${upgCost}）`}
      </button>
    </div>
  `;
  $("heroOverviewCard").querySelectorAll("button[data-arch-id]").forEach(btn => {
    btn.onclick = async () => {
      const aid = btn.getAttribute("data-arch-id");
      if (!aid || aid === activeArch.id) return;
      try {
        const res = await apiPost("/api/hero/archetype", { archetypeId: aid });
        showToast(res.message);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
  });
  const upgBtn = $("btnUpgradeHero");
  if (upgBtn && !maxed) {
    upgBtn.onclick = async () => {
      try {
        const res = await apiPost("/api/hero/upgrade");
        showToast(res.message);
        await refresh();
      } catch (e) { showToast(e.message, true); }
    };
  }

  const listEl = $("heroTierList");
  listEl.innerHTML = "";
  for (const tCfg of heroCfg.tiers || []) {
    const unlocked = lv >= Number(tCfg.unlockLevel);
    const curPick = hero.tiers?.[String(tCfg.tier)] || (unlocked ? tCfg.skills[0]?.id : "");
    const row = document.createElement("div");
    row.className = "hero-tier-row" + (unlocked ? "" : " locked");
    row.innerHTML = `
      <div class="hero-tier-head">
        <strong>${tCfg.title}</strong>
        <span class="mini-pill ${unlocked ? "green" : "red"}">${unlocked ? `✓ Lv.${tCfg.unlockLevel} 已解锁（点击可免费切换）` : `🔒 需英雄 Lv.${tCfg.unlockLevel} 解锁`}</span>
      </div>
      <div class="hero-skills-grid"></div>
    `;
    const skGrid = row.querySelector(".hero-skills-grid");
    for (const sk of tCfg.skills || []) {
      const isSel = unlocked && curPick === sk.id;
      const btn = document.createElement("button");
      btn.className = "hero-skill-card" + (isSel ? " selected" : "");
      btn.disabled = !unlocked;
      btn.innerHTML = `
        <div style="display:flex;justify-content:space-between;width:100%;align-items:center">
          <span style="font-size:20px">${sk.icon} <strong>${sk.name}</strong></span>
          ${isSel ? `<span class="mini-pill gold">✓ 已启用</span>` : ""}
        </div>
        <div>${renderTagChips(sk.tags)}</div>
        <div class="muted" style="font-size:12px">${sk.desc}</div>
      `;
      if (unlocked) {
        btn.onclick = async () => {
          if (isSel) return;
          try {
            const res = await apiPost("/api/hero/skill", { tier: tCfg.tier, skillId: sk.id });
            showToast(res.message);
            await refresh();
          } catch (e) { showToast(e.message, true); }
        };
      }
      skGrid.appendChild(btn);
    }
    listEl.appendChild(row);
  }
}

function renderAll() {
  if (!state.data) return;
  renderTopbar();
  renderRelicModal();
  renderRelicBars();
  renderSpire();
  renderHero();
  renderArmory();
  renderMeta();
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
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

$("metaMedalPill").onclick = () => switchTab("meta");
if ($("heroPill")) $("heroPill").onclick = () => switchTab("hero");

$("btnGrantMedals").onclick = async () => {
  try {
    await apiPost("/api/meta/grant", { amount: 3 });
    showToast("已发放 +3 测试远征勋章！");
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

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

$("btnSkipDoctrine").onclick = async () => {
  try {
    const res = await apiPost("/api/run/doctrine", { doctrineId: "__standard__" });
    showToast(res.message);
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnSkipCardReward").onclick = async () => {
  try {
    const res = await apiPost("/api/reward/pick", { targetId: "__skip__" });
    showToast(res.message);
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnNewRunKeep").onclick = async () => {
  try {
    const ascVal = $("ascSelect") ? Number($("ascSelect").value) : null;
    await apiPost("/api/run/new", { keepUnlocks: true, ascensionLevel: ascVal });
    state.selectedNodeId = "";
    state.selectedAscension = undefined;
    showToast("已生成全新 8 层爬塔星图（保留已解锁兵种与科技）！");
    await refresh();
  } catch (e) { showToast(e.message, true); }
};

$("btnNewRunFresh").onclick = async () => {
  if (!confirm("确定开启纯净新一轮远征吗？已解锁精锐、科技与遗物将重置为开局状态。")) return;
  try {
    const ascVal = $("ascSelect") ? Number($("ascSelect").value) : 0;
    await apiPost("/api/run/new", { keepUnlocks: false, ascensionLevel: ascVal });
    state.selectedNodeId = "";
    state.selectedAscension = undefined;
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
setInterval(() => {
  if (document.activeElement && document.activeElement.tagName === "SELECT") return;
  refresh();
}, 2500);
