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

  // --- Estado vivo compartido del Sandbox SIGIT-Lab (Espejo de DataInitializer + servicios Java v1.0) ---
  const LABS = [
    { code: "LAB-A", name: "Laboratorio de Desarrollo", loc: "Pabellon Sistemas - Piso 2", pcs: ["PC-LA-01", "PC-LA-02"] },
    { code: "LAB-B", name: "Laboratorio de Redes", loc: "Pabellon Sistemas - Piso 3", pcs: ["PC-LB-01", "SW-LB-01"] },
  ];

  const HIST_MONTHS = {
    "2026-07": { label: "Jul 2026", pcs: { "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "SW-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 } } },
    "2026-08": { label: "Ago 2026", pcs: { "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "SW-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 } } },
    "2026-09": { label: "Sep 2026", pcs: { "PC-LA-01": { alta: 0, media: 0, baja: 1, abiertas: 0, recaidas: 0 }, "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "SW-LB-01": { alta: 0, media: 1, baja: 0, abiertas: 0, recaidas: 0 } } },
    "2026-10": { label: "Oct 2026", pcs: { "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LA-02": { alta: 0, media: 1, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LB-01": { alta: 0, media: 0, baja: 1, abiertas: 0, recaidas: 0 }, "SW-LB-01": { alta: 1, media: 0, baja: 0, abiertas: 0, recaidas: 0 } } },
    "2026-11": { label: "Nov 2026", pcs: { "PC-LA-01": { alta: 0, media: 1, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 }, "SW-LB-01": { alta: 1, media: 0, baja: 0, abiertas: 0, recaidas: 0 } } },
  };

  function seedTickets() {
    return [
      {
        id: 1, codigo: "INC-2026-0001", equipo: "PC-LA-02", lab: "LAB-A",
        categoria: "SOFTWARE", impacto: "MEDIO", prioridad: "MEDIA", estado: "EN_ATENCION",
        solicitante: "solicitante1", tecnico: "tecnico1",
        descripcion: "IDE NetBeans no detecta JDK 17 al compilar proyectos Maven en la estacion.",
        solucion: "", recaida: false,
        historial: [
          "01/12 08:15 · solicitante1 · REGISTRADA (Prioridad MEDIA v1.0)",
          "01/12 08:22 · tecnico1 · REGISTRADA → ASIGNADA",
          "01/12 08:25 · tecnico1 · ASIGNADA → EN_ATENCION",
        ],
      },
      {
        id: 2, codigo: "INC-2026-0002", equipo: "SW-LB-01", lab: "LAB-B",
        categoria: "RED", impacto: "MEDIO", prioridad: "ALTA", estado: "REGISTRADA",
        solicitante: "solicitante1", tecnico: null,
        descripcion: "Intermitencia en puertos 9-16 del switch de laboratorio durante practica de redes.",
        solucion: "", recaida: false,
        historial: [
          "01/12 09:10 · solicitante1 · REGISTRADA (Elevacion RN-05: RED+MEDIO → ALTA)",
        ],
      },
      {
        id: 3, codigo: "INC-2026-0003", equipo: "SW-LB-01", lab: "LAB-B",
        categoria: "RED", impacto: "ALTO", prioridad: "ALTA", estado: "CERRADA",
        solicitante: "solicitante2", tecnico: "tecnico1",
        descripcion: "Caida total del enlace troncal hacia el rack principal del piso 3.",
        solucion: "Se reemplazo patch cord Cat6 danado y se verifico enlace 1 Gbps.",
        recaida: false,
        historial: [
          "01/12 07:30 · solicitante2 · REGISTRADA (Prioridad ALTA v1.0)",
          "01/12 07:34 · tecnico1 · REGISTRADA → ASIGNADA",
          "01/12 07:35 · tecnico1 · ASIGNADA → EN_ATENCION",
          "01/12 08:02 · tecnico1 · EN_ATENCION → RESUELTA (Solucion RN-04 registrada)",
          "01/12 08:05 · tecnico1 · RESUELTA → CERRADA (Equipo verificado)",
        ],
      },
    ];
  }

  let currentRole = "SOLICITANTE"; // SOLICITANTE | TECNICO
  let tickets = seedTickets();
  let nextSeq = 4;
  let selectedMonth = "2026-12";
  const monthKeys = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"];

  function labOfPc(pc) {
    return pc.startsWith("PC-LA") ? "LAB-A" : "LAB-B";
  }

  function calcPriority(cat, imp) {
    if (imp === "ALTO") return { prio: "ALTA", sla: "4 horas", rule: "Impacto ALTO → prioridad ALTA (v1.0)." };
    if (imp === "MEDIO" && cat === "RED") return { prio: "ALTA", sla: "4 horas", rule: "RN-05 (SC-01): RED + MEDIO eleva automaticamente a prioridad ALTA." };
    if (imp === "MEDIO") return { prio: "MEDIA", sla: "24 horas", rule: "Impacto MEDIO en HARDWARE/SOFTWARE/PERIFERICO → prioridad MEDIA." };
    return { prio: "BAJA", sla: "72 horas", rule: "Impacto BAJO → prioridad BAJA (v1.0)." };
  }

  function nowShort() {
    const d = new Date();
    const hh = String(d.getHours()).padStart(2, "0");
    const mm = String(d.getMinutes()).padStart(2, "0");
    return `01/12 ${hh}:${mm}`;
  }

  function buildDecMetricsFromTickets() {
    const m = {
      "PC-LA-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
      "PC-LA-02": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
      "PC-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
      "SW-LB-01": { alta: 0, media: 0, baja: 0, abiertas: 0, recaidas: 0 },
    };
    tickets.forEach((t) => {
      const slot = m[t.equipo];
      if (!slot) return;
      if (t.prioridad === "ALTA") slot.alta++;
      else if (t.prioridad === "MEDIA") slot.media++;
      else slot.baja++;
      if (t.estado !== "CERRADA") slot.abiertas++;
      if (t.recaida) slot.recaidas++;
    });
    return m;
  }

  function getMonthPcs(key) {
    if (key === "2026-12") return buildDecMetricsFromTickets();
    return HIST_MONTHS[key].pcs;
  }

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
    return avg(Object.values(getMonthPcs(key)).map(calcScore));
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  // --- Render Bandeja de Incidencias + Rol ---
  function renderRoleAndTickets() {
    document.querySelectorAll("[data-role-btn]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.roleBtn === currentRole));
    });
    const roleHint = document.getElementById("role-status-text");
    if (roleHint) {
      roleHint.textContent = currentRole === "SOLICITANTE"
        ? "Conectado como solicitante1 (SOLICITANTE · RN-06: ve solo sus tickets; bloqueado 403 en acciones tecnicas)"
        : "Conectado como tecnico1 (TECNICO · Acceso total: Tomar y atender, Resolver RN-04, Cerrar y Salud SC-04)";
    }

    const filterState = document.getElementById("filter-ticket-state")?.value || "TODAS";
    const visible = tickets.filter((t) => {
      if (currentRole === "SOLICITANTE" && t.solicitante !== "solicitante1") return false;
      if (filterState !== "TODAS" && t.estado !== filterState) return false;
      return true;
    });

    const countEl = document.getElementById("live-ticket-count");
    if (countEl) {
      countEl.textContent = `${visible.length} incidencia(s) visible(s) · ${currentRole === "SOLICITANTE" ? "Propias (RN-06)" : "Todas las estaciones"}`;
    }

    const rbacBox = document.getElementById("salud-rbac-notice");
    if (rbacBox) {
      rbacBox.hidden = currentRole === "TECNICO";
    }

    const container = document.getElementById("live-tickets-list");
    if (!container) return;

    if (visible.length === 0) {
      container.innerHTML = '<div class="panel" style="text-align:center;color:#64748b">No hay incidencias para el filtro seleccionado. Registra una falla en el formulario izquierdo.</div>';
      return;
    }

    container.innerHTML = visible.map((t) => {
      const prioCls = t.prioridad === "ALTA" ? "badge-crit" : (t.prioridad === "MEDIA" ? "badge-warn" : "badge-ok");
      const stCls = t.estado === "CERRADA" ? "badge-ok" : (t.estado === "REGISTRADA" ? "badge-crit" : "badge-info");
      let actionsHtml = "";

      if (currentRole === "TECNICO") {
        if (t.estado === "REGISTRADA") {
          actionsHtml = `<button type="button" class="btn btn-primary btn-sm" data-act="tomar" data-id="${t.id}">Tomar y atender (SC-04)</button>`;
        } else if (t.estado === "EN_ATENCION") {
          actionsHtml = `
            <div class="sol-row">
              <input type="text" id="sol-in-${t.id}" placeholder="Solucion aplicada (min. 10 caracteres, RN-04)..." aria-label="Solucion para ${t.codigo}">
              <button type="button" class="btn btn-primary btn-sm" data-act="resolver" data-id="${t.id}">Resolver</button>
            </div>`;
        } else if (t.estado === "RESUELTA") {
          actionsHtml = `<button type="button" class="btn btn-primary btn-sm" data-act="cerrar" data-id="${t.id}">Confirmar cierre (RN-03)</button>`;
        } else {
          actionsHtml = `<span class="badge badge-ok">Ciclo completado · Equipo retornado a OPERATIVO</span>`;
        }
      } else {
        actionsHtml = `<span style="font-size:0.76rem;color:#64748b">Cambia al rol <strong>TECNICO</strong> arriba para atender/resolver este ticket (control RBAC RNF-02).</span>`;
      }

      return `
        <article class="ticket-card">
          <div class="ticket-head">
            <div>
              <strong class="mono">${escapeHtml(t.codigo)}</strong>
              <span class="mono" style="margin-left:0.4rem;font-size:0.82rem;color:#475569">${escapeHtml(t.equipo)} (${escapeHtml(t.lab)})</span>
            </div>
            <div style="display:flex;gap:0.35rem;flex-wrap:wrap">
              <span class="badge ${prioCls}">Prioridad ${t.prioridad}</span>
              <span class="badge ${stCls}">${t.estado}</span>
            </div>
          </div>
          <div class="ticket-meta">
            Categoria: <strong>${t.categoria}</strong> · Impacto: <strong>${t.impacto}</strong> · Solicitante: <span class="mono">${t.solicitante}</span>${t.tecnico ? ` · Tecnico: <span class="mono">${t.tecnico}</span>` : ""}
          </div>
          <p style="margin:0 0 0.35rem;font-size:0.86rem">${escapeHtml(t.descripcion)}</p>
          ${t.solucion ? `<div style="font-size:0.82rem;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:6px;padding:0.4rem 0.6rem;color:#14532d"><strong>Solucion (RN-04):</strong> ${escapeHtml(t.solucion)}</div>` : ""}
          <div class="ticket-actions">${actionsHtml}</div>
          <details style="margin-top:0.45rem;font-size:0.78rem">
            <summary style="cursor:pointer;color:#7a1432;font-weight:600">Historial auditable RN-03 (${t.historial.length} evento${t.historial.length === 1 ? "" : "s"})</summary>
            <ul class="hist-list">${t.historial.map((h) => `<li class="mono">${escapeHtml(h)}</li>`).join("")}</ul>
          </details>
        </article>`;
    }).join("");
  }

  // --- Render Dashboard Salud SC-04 (Alimentado en vivo por los tickets reales del sandbox) ---
  function renderSaludDashboard() {
    const idx = monthKeys.indexOf(selectedMonth);
    const prevKey = idx > 0 ? monthKeys[idx - 1] : null;
    const curPcs = getMonthPcs(selectedMonth);
    const prevPcs = prevKey ? getMonthPcs(prevKey) : null;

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
      const pcHtml = lab.pcs.map((code) => {
        const m = curPcs[code];
        const sc = calcScore(m);
        const c = classify(sc);
        const total = m.alta + m.media + m.baja;
        if (sc >= 85) okCount++;
        if (sc < 60) { critCount++; labCrit++; }
        if (total >= 2) {
          anomalies.push({
            code: "ANO-01", sev: "ALTA",
            title: `Reincidencia rapida en ${code}`,
            detail: `${total} incidencias en el periodo (${lab.code}). Evaluar mantenimiento preventivo.`,
          });
        }
        if (m.recaidas > 0) {
          anomalies.push({
            code: "ANO-04", sev: "CRITICA",
            title: `Recaida post-cierre (<48h) en ${code}`,
            detail: `Se reporto nueva falla en ${code} tras cierre reciente.`,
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
          detail: `Dos o mas estaciones con fallas activas en ${lab.code}. Revisar switch/energia comun.`,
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

    const tabBadge = document.getElementById("tab-alert-pill");
    if (tabBadge) tabBadge.textContent = String(anomalies.length);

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

    const trendLabels = { "2026-07": "Jul", "2026-08": "Ago", "2026-09": "Sep", "2026-10": "Oct", "2026-11": "Nov", "2026-12": "Dic" };
    document.getElementById("sim-trend").innerHTML = monthKeys.map((k) => {
      const sc = getMonthGlobal(k);
      const c = classify(sc);
      const isCur = k === selectedMonth;
      return `
        <div class="trend-col">
          <div class="mono tabular" style="font-size:0.78rem;font-weight:${isCur ? '800' : '600'}">${sc}</div>
          <div class="trend-track" style="${isCur ? 'outline:2px solid #7a1432;' : ''}">
            <div class="trend-fill" style="height:${sc}%;background:${c.color}"></div>
          </div>
          <div class="trend-lbl">${trendLabels[k]}</div>
        </div>`;
    }).join("");
  }

  function renderAll() {
    renderRoleAndTickets();
    renderSaludDashboard();
  }

  // --- Eventos del Formulario Inmediato de Reporte ---
  const repForm = document.getElementById("live-report-form");
  const repCat = document.getElementById("rep-cat");
  const repImp = document.getElementById("rep-imp");
  const repPrev = document.getElementById("rep-prio-preview");

  function updateReportPreview() {
    if (!repCat || !repImp || !repPrev) return;
    const p = calcPriority(repCat.value, repImp.value);
    const cls = p.prio === "ALTA" ? "badge-crit" : (p.prio === "MEDIA" ? "badge-warn" : "badge-ok");
    repPrev.innerHTML = `<span class="badge ${cls}">Prioridad calculada: ${p.prio}</span> <span class="mono" style="font-size:0.76rem;color:#475569">SLA: ${p.sla}</span>`;
  }

  if (repForm) {
    repCat.addEventListener("change", updateReportPreview);
    repImp.addEventListener("change", updateReportPreview);
    updateReportPreview();

    repForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const eq = document.getElementById("rep-equipo").value;
      const cat = repCat.value;
      const imp = repImp.value;
      const desc = document.getElementById("rep-desc").value.trim();
      const fb = document.getElementById("rep-feedback");

      if (desc.length < 10) {
        fb.hidden = false;
        fb.className = "form-feedback err";
        fb.textContent = "Validacion RF-04: la descripcion debe tener al menos 10 caracteres.";
        return;
      }

      const p = calcPriority(cat, imp);
      const hadClosedBefore = tickets.some((t) => t.equipo === eq && t.estado === "CERRADA");
      const code = `INC-2026-${String(nextSeq).padStart(4, "0")}`;
      const author = currentRole === "SOLICITANTE" ? "solicitante1" : "tecnico1";

      tickets.unshift({
        id: nextSeq++,
        codigo: code,
        equipo: eq,
        lab: labOfPc(eq),
        categoria: cat,
        impacto: imp,
        prioridad: p.prio,
        estado: "REGISTRADA",
        solicitante: author,
        tecnico: null,
        descripcion: desc,
        solucion: "",
        recaida: hadClosedBefore,
        historial: [
          `${nowShort()} · ${author} · REGISTRADA (Prioridad ${p.prio} — ${p.rule})`,
        ],
      });

      document.getElementById("rep-desc").value = "";
      selectedMonth = "2026-12";
      const ms = document.getElementById("sim-month-select");
      if (ms) ms.value = "2026-12";

      fb.hidden = false;
      fb.className = "form-feedback ok";
      fb.textContent = `Ticket ${code} registrado en ${eq} (Prioridad ${p.prio}). La Salud Operativa SC-04 y alertas se actualizaron en vivo.`;
      renderAll();
    });
  }

  // --- Acciones del Técnico sobre tickets (RN-03 / RN-04 / SC-04) ---
  const listEl = document.getElementById("live-tickets-list");
  if (listEl) {
    listEl.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-act]");
      if (!btn || currentRole !== "TECNICO") return;
      const id = Number(btn.dataset.id);
      const act = btn.dataset.act;
      const t = tickets.find((x) => x.id === id);
      if (!t) return;

      if (act === "tomar" && t.estado === "REGISTRADA") {
        t.tecnico = "tecnico1";
        t.estado = "EN_ATENCION";
        t.historial.push(`${nowShort()} · tecnico1 · REGISTRADA → ASIGNADA (accion atomica SC-04)`);
        t.historial.push(`${nowShort()} · tecnico1 · ASIGNADA → EN_ATENCION`);
      } else if (act === "resolver" && t.estado === "EN_ATENCION") {
        const inp = document.getElementById(`sol-in-${t.id}`);
        const sol = inp ? inp.value.trim() : "";
        if (sol.length < 10) {
          if (inp) { inp.style.borderColor = "#b91c1c"; inp.focus(); inp.placeholder = "RN-04: Minimo 10 caracteres de solucion"; }
          return;
        }
        t.solucion = sol;
        t.estado = "RESUELTA";
        t.historial.push(`${nowShort()} · tecnico1 · EN_ATENCION → RESUELTA (Solucion RN-04 registrada)`);
      } else if (act === "cerrar" && t.estado === "RESUELTA") {
        t.estado = "CERRADA";
        t.historial.push(`${nowShort()} · tecnico1 · RESUELTA → CERRADA (Verificacion completada)`);
      }
      renderAll();
    });
  }

  // --- Cambio de rol, filtro y reinicio ---
  document.querySelectorAll("[data-role-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      currentRole = btn.dataset.roleBtn;
      renderAll();
    });
  });

  document.getElementById("filter-ticket-state")?.addEventListener("change", renderRoleAndTickets);
  document.getElementById("sim-month-select")?.addEventListener("change", (e) => {
    selectedMonth = e.target.value;
    renderSaludDashboard();
  });
  document.getElementById("sandbox-reset-btn")?.addEventListener("click", () => {
    tickets = seedTickets();
    nextSeq = 4;
    selectedMonth = "2026-12";
    const ms = document.getElementById("sim-month-select");
    if (ms) ms.value = "2026-12";
    const fb = document.getElementById("rep-feedback");
    if (fb) fb.hidden = true;
    renderAll();
  });

  renderAll();

  // --- Calculadora de Prioridad v1.0 (RF-07 / RN-05) ---
  const catSel = document.getElementById("calc-cat");
  const impSel = document.getElementById("calc-imp");
  function updateCalc() {
    const cat = catSel.value;
    const imp = impSel.value;
    const res = calcPriority(cat, imp);
    const badgeCls = res.prio === "ALTA" ? "badge-crit" : (res.prio === "MEDIA" ? "badge-warn" : "badge-ok");
    document.getElementById("calc-out-badge").className = `badge ${badgeCls}`;
    document.getElementById("calc-out-badge").textContent = `PRIORIDAD ${res.prio}`;
    document.getElementById("calc-out-sla").textContent = `SLA objetivo (ANO-03): ${res.sla}`;
    document.getElementById("calc-out-reason").textContent = res.rule;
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
