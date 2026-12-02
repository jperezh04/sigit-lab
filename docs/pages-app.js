(function () {
  "use strict";

  // --- Tabs accesibles ---
  document.querySelectorAll("[data-tab-group]").forEach((group) => {
    const buttons = group.querySelectorAll('[role="tab"]');
    const panels = group.querySelectorAll('[role="tabpanel"]');
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetId = btn.getAttribute("aria-controls");
        buttons.forEach((b) => b.setAttribute("aria-selected", String(b === btn)));
        panels.forEach((p) => { p.hidden = p.id !== targetId; });
      });
    });
  });

  // --- Simulador determinista SC-04 (Espejo exacto de SaludService v1.0 y AnomaliaService) ---
  const BASE_MONTHS = {
    "2026-07": {
      label: "Jul 2026",
      pcs: {
        "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "SW-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
      },
    },
    "2026-08": {
      label: "Ago 2026",
      pcs: {
        "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "SW-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
      },
    },
    "2026-09": {
      label: "Sep 2026",
      pcs: {
        "PC-LA-01": { alta: 0, media: 0, baja: 1, abiertas: 0, recaidas: 0 },
        "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "SW-LB-01": { alta: 0, media: 1, baja: 0, abiertas: 0, recaidas: 0 },
      },
    },
    "2026-10": {
      label: "Oct 2026",
      pcs: {
        "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LA-02": { alta: 0, media: 1, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LB-01": { alta: 0, media: 0, baja: 1, abiertas: 0, recaidas: 0 },
        "SW-LB-01": { alta: 1, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
      },
    },
    "2026-11": {
      label: "Nov 2026",
      pcs: {
        "PC-LA-01": { alta: 0, media: 1, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "SW-LB-01": { alta: 1, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
      },
    },
    "2026-12": {
      label: "Dic 2026",
      pcs: {
        "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "PC-LA-02": { alta: 0, media: 1, baja: 0, abiertas: 1, recaidas: 0 },
        "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
        "SW-LB-01": { alta: 2, media: 0, baja: 0, abiertas: 1, recaidas: 0 },
      },
    },
  };

  const LABS = [
    { code: "LAB-A", name: "Laboratorio de Desarrollo", loc: "Pabellon Sistemas - Piso 2", pcs: ["PC-LA-01", "PC-LA-02"] },
    { code: "LAB-B", name: "Laboratorio de Redes", loc: "Pabellon Sistemas - Piso 3", pcs: ["PC-LB-01", "SW-LB-01"] },
  ];

  let simState = JSON.parse(JSON.stringify(BASE_MONTHS));
  const monthKeys = Object.keys(BASE_MONTHS);
  let selectedMonth = "2026-12";

  function calcScore(m) {
    const raw = 100 - 20 * m.alta - 10 * m.media - 5 * m.baja - 10 * m.abiertas - 15 * m.recaidas;
    return Math.max(0, Math.min(100, raw));
  }

  function classify(score) {
    if (score >= 85) return { code: "SALUDABLE", cls: "ok", color: "#15803d" };
    if (score >= 60) return { code: "OBSERVACION", cls: "warn", color: "#b45309" };
    return { code: "CRITICO", cls: "crit", color: "#b91c1c" };
  }

  function avg(arr) {
    return Math.round(arr.reduce((a, b) => a + b, 0) / arr.length);
  }

  function getMonthGlobal(key) {
    const scores = Object.values(simState[key].pcs).map(calcScore);
    return avg(scores);
  }

  function renderSimulator() {
    const idx = monthKeys.indexOf(selectedMonth);
    const prevKey = idx > 0 ? monthKeys[idx - 1] : null;
    const curPcs = simState[selectedMonth].pcs;
    const prevPcs = prevKey ? simState[prevKey].pcs : null;

    const globalNow = getMonthGlobal(selectedMonth);
    const globalPrev = prevKey ? getMonthGlobal(prevKey) : globalNow;
    const globalDelta = globalNow - globalPrev;

    let okCount = 0;
    let critCount = 0;
    const anomalies = [];

    const labHtml = LABS.map((lab) => {
      const scoresNow = lab.pcs.map((p) => calcScore(curPcs[p]));
      const scoresPrev = lab.pcs.map((p) => (prevPcs ? calcScore(prevPcs[p]) : calcScore(curPcs[p])));
      const labAvg = avg(scoresNow);
      const labPrev = avg(scoresPrev);
      const labDelta = labAvg - labPrev;
      const labClass = classify(labAvg);
      const dash = (labAvg * 2.513).toFixed(1);

      let labCrit = 0;
      let labInc = 0;
      const pcHtml = lab.pcs.map((code) => {
        const m = curPcs[code];
        const sc = calcScore(m);
        const c = classify(sc);
        const total = m.alta + m.media + m.baja;
        labInc += total;
        if (sc >= 85) okCount++;
        if (sc < 60) { critCount++; labCrit++; }
        if (total >= 2) {
          anomalies.push({
            code: "ANO-01", sev: "ALTA",
            title: `Reincidencia rapida en ${code}`,
            detail: `${total} incidencias registradas en ${lab.code}. Evaluar mantenimiento preventivo.`,
          });
        }
        if (m.recaidas > 0) {
          anomalies.push({
            code: "ANO-04", sev: "CRITICA",
            title: `Recaida post-cierre (<48h) en ${code}`,
            detail: `${m.recaidas} recaida(s) detectada(s) tras cierre previo en ${lab.code}.`,
          });
        }
        return `
          <div class="pc-tile ${c.cls}">
            <div class="pc-top">
              <span class="mono">${code}</span>
              <span class="mono tabular" style="color:${c.color}">${sc}/100</span>
            </div>
            <div class="bar-track"><div class="bar-fill" style="width:${sc}%;background:${c.color}"></div></div>
            <div style="font-size:0.74rem;color:#475569">
              ${total} inc. (${m.abiertas} ab.) · A:${m.alta} M:${m.media} B:${m.baja} R:${m.recaidas}
            </div>
            <div class="pc-actions">
              <button type="button" class="btn btn-secondary btn-xs" data-sim-act="alta" data-pc="${code}">+ ALTA</button>
              <button type="button" class="btn btn-secondary btn-xs" data-sim-act="media" data-pc="${code}">+ MEDIA</button>
              <button type="button" class="btn btn-secondary btn-xs" data-sim-act="recaida" data-pc="${code}">+ Recaida</button>
            </div>
          </div>`;
      }).join("");

      if (labDelta <= -15) {
        anomalies.push({
          code: "SALUD-01", sev: "CRITICA",
          title: `Deterioro acelerado en ${lab.code} (${labDelta} pts)`,
          detail: `Salud bajo de ${labPrev}/100 a ${labAvg}/100 frente al mes anterior.`,
        });
      } else if (labCrit > 0) {
        anomalies.push({
          code: "SALUD-01", sev: "MEDIA",
          title: `${labCrit} equipo(s) en estado critico en ${lab.code}`,
          detail: `Salud promedio del laboratorio: ${labAvg}/100.`,
        });
      }
      if (lab.pcs.filter((p) => (curPcs[p].alta + curPcs[p].media) > 0).length >= 2) {
        anomalies.push({
          code: "ANO-02", sev: "ALTA",
          title: `Correlacion multi-equipo en ${lab.code}`,
          detail: `Multiples estaciones afectadas en el mismo laboratorio (${labInc} incidencias). Revisar infraestructura comun.`,
        });
      }

      return `
        <article class="lab-card">
          <div class="lab-head">
            <div><h3>${lab.code} — ${lab.name}</h3><div style="font-size:0.78rem;color:#64748b">${lab.loc}</div></div>
            <span class="badge badge-${labClass.cls}">${labClass.code}</span>
          </div>
          <div class="gauge-row">
            <svg width="84" height="84" viewBox="0 0 100 100" role="img" aria-label="Salud ${lab.code}: ${labAvg} de 100">
              <circle cx="50" cy="50" r="40" fill="none" stroke="#e2e8f0" stroke-width="10"></circle>
              <circle cx="50" cy="50" r="40" fill="none" stroke="${labClass.color}" stroke-width="10"
                stroke-linecap="round" stroke-dasharray="${dash} 251.3" transform="rotate(-90 50 50)"></circle>
              <text x="50" y="56" text-anchor="middle" font-size="22" font-weight="800" fill="#0f172a">${labAvg}</text>
            </svg>
            <div style="font-size:0.84rem">
              <div style="font-weight:700;color:${labDelta < 0 ? '#b91c1c' : '#15803d'}">
                ${labDelta >= 0 ? '▲ +' : '▼ '}${labDelta} pts vs mes anterior (${labPrev})
              </div>
              <div style="color:#64748b;margin-top:0.2rem">Formula: 100 − 20A − 10M − 5B − 10Ab − 15Rec</div>
              ${labDelta <= -15 ? '<span class="badge badge-crit" style="margin-top:0.3rem">Deterioro acelerado</span>' : ''}
            </div>
          </div>
          <div class="pc-grid">${pcHtml}</div>
        </article>`;
    }).join("");

    document.getElementById("sim-global-score").textContent = `${globalNow} / 100`;
    document.getElementById("sim-global-score").style.color = classify(globalNow).color;
    document.getElementById("sim-global-delta").textContent = `${globalDelta >= 0 ? '▲ +' : '▼ '}${globalDelta} pts vs mes anterior`;
    document.getElementById("sim-ok-count").textContent = String(okCount);
    document.getElementById("sim-crit-count").textContent = String(critCount);
    document.getElementById("sim-alert-count").textContent = String(anomalies.length);
    document.getElementById("sim-labs-container").innerHTML = labHtml;

    const alBox = document.getElementById("sim-anomalies");
    if (anomalies.length === 0) {
      alBox.innerHTML = '<li class="anomaly-item" style="border-left-color:#15803d;background:#dcfce7;color:#14532d"><strong>Sin anomalias activas:</strong> todos los laboratorios operan en rangos nominales.</li>';
    } else {
      alBox.innerHTML = anomalies.map((a) => `
        <li class="anomaly-item ${a.sev}">
          <span class="badge ${a.sev === 'CRITICA' ? 'badge-crit' : (a.sev === 'ALTA' ? 'badge-warn' : 'badge-info')}">${a.code} · ${a.sev}</span>
          <strong style="margin-left:0.4rem">${a.title}</strong>
          <div style="color:#334155;margin-top:0.2rem">${a.detail}</div>
        </li>`).join("");
    }

    const trendEl = document.getElementById("sim-trend");
    trendEl.innerHTML = monthKeys.map((k) => {
      const sc = getMonthGlobal(k);
      const c = classify(sc);
      const isCur = k === selectedMonth;
      return `
        <div class="trend-col">
          <div class="mono tabular" style="font-size:0.78rem;font-weight:${isCur ? '800' : '600'}">${sc}</div>
          <div class="trend-track" style="${isCur ? 'outline:2px solid #7a1432;' : ''}">
            <div class="trend-fill" style="height:${sc}%;background:${c.color}"></div>
          </div>
          <div class="trend-lbl">${simState[k].label.split(' ')[0]}</div>
        </div>`;
    }).join("");
  }

  const monthSelect = document.getElementById("sim-month-select");
  if (monthSelect) {
    monthSelect.addEventListener("change", (e) => {
      selectedMonth = e.target.value;
      renderSimulator();
    });
    document.getElementById("sim-reset-btn").addEventListener("click", () => {
      simState = JSON.parse(JSON.stringify(BASE_MONTHS));
      selectedMonth = "2026-12";
      monthSelect.value = selectedMonth;
      renderSimulator();
    });
    document.getElementById("sim-labs-container").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sim-act]");
      if (!btn) return;
      const pc = btn.dataset.pc;
      const act = btn.dataset.simAct;
      const target = simState[selectedMonth].pcs[pc];
      if (act === "alta") { target.alta += 1; target.abiertas += 1; }
      if (act === "media") { target.media += 1; target.abiertas += 1; }
      if (act === "recaida") { target.recaidas += 1; }
      renderSimulator();
    });
    renderSimulator();
  }

  // --- Calculadora de Prioridad v1.0 (RF-07 / RN-05) ---
  const catSel = document.getElementById("calc-cat");
  const impSel = document.getElementById("calc-imp");
  function updateCalc() {
    const cat = catSel.value;
    const imp = impSel.value;
    let prio = "BAJA";
    let sla = "72 horas";
    let reason = "Regla base v1.0: impacto BAJO asigna prioridad BAJA.";
    if (imp === "ALTO") {
      prio = "ALTA"; sla = "4 horas";
      reason = "Regla v1.0: cualquier incidencia de impacto ALTO requiere atencion inmediata (ALTA).";
    } else if (imp === "MEDIO" && cat === "RED") {
      prio = "ALTA"; sla = "4 horas";
      reason = "Regla RN-05 (SC-01): RED + MEDIO se eleva automaticamente a prioridad ALTA por impacto colectivo en laboratorio.";
    } else if (imp === "MEDIO") {
      prio = "MEDIA"; sla = "24 horas";
      reason = "Regla v1.0: impacto MEDIO en HARDWARE/SOFTWARE/PERIFERICO asigna prioridad MEDIA.";
    }
    const badgeCls = prio === "ALTA" ? "badge-crit" : (prio === "MEDIA" ? "badge-warn" : "badge-ok");
    document.getElementById("calc-out-badge").className = `badge ${badgeCls}`;
    document.getElementById("calc-out-badge").textContent = `PRIORIDAD ${prio}`;
    document.getElementById("calc-out-sla").textContent = `SLA objetivo (ANO-03): ${sla}`;
    document.getElementById("calc-out-reason").textContent = reason;
    document.querySelectorAll(".matrix-tbl td[data-cell]").forEach((td) => {
      td.classList.toggle("active-cell", td.dataset.cell === `${cat}-${imp}`);
    });
  }
  if (catSel && impSel) {
    catSel.addEventListener("change", updateCalc);
    impSel.addEventListener("change", updateCalc);
    updateCalc();
  }

  // --- Lightbox nativo <dialog> ---
  const dlg = document.getElementById("gallery-lightbox");
  const dlgImg = document.getElementById("lightbox-img");
  const dlgCap = document.getElementById("lightbox-cap");
  document.querySelectorAll(".shot-card").forEach((card) => {
    card.addEventListener("click", () => {
      dlgImg.src = card.dataset.src;
      dlgImg.alt = card.dataset.cap;
      dlgCap.textContent = card.dataset.cap;
      dlg.showModal();
    });
  });
  if (dlg) {
    document.getElementById("lightbox-close").addEventListener("click", () => dlg.close());
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
  }

  // --- Copiar comandos ---
  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const el = document.getElementById(btn.dataset.copyTarget);
      if (!el || !navigator.clipboard) return;
      navigator.clipboard.writeText(el.textContent.trim()).then(() => {
        const orig = btn.textContent;
        btn.textContent = "Copiado";
        setTimeout(() => { btn.textContent = orig; }, 1600);
      });
    });
  });
})();
