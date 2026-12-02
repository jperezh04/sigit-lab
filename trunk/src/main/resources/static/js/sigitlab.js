/* ==========================================================================
   SIGIT-Lab Progressive Enhancement Script (CSP-safe, zero inline handlers)
   ========================================================================== */
(function () {
  'use strict';

  /* ------------------------------------------------------------------------
     1. Theme Persistence (Light default for lab daylight; Dark toggleable)
     ------------------------------------------------------------------------ */
  const THEME_KEY = 'sigitlab-theme';
  const root = document.documentElement;

  function applyTheme(theme) {
    if (theme === 'dark') {
      root.setAttribute('data-theme', 'dark');
    } else {
      root.removeAttribute('data-theme');
    }
    const btn = document.getElementById('btn-theme-toggle');
    if (btn) {
      const isDark = theme === 'dark';
      btn.setAttribute('aria-pressed', String(isDark));
      const label = btn.querySelector('.theme-label');
      if (label) label.textContent = isDark ? 'Claro' : 'Oscuro';
    }
  }

  const savedTheme = (() => {
    try { return localStorage.getItem(THEME_KEY); } catch { return null; }
  })();
  if (savedTheme === 'dark' || savedTheme === 'light') {
    applyTheme(savedTheme);
  }

  const themeBtn = document.getElementById('btn-theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      try { localStorage.setItem(THEME_KEY, next); } catch { /* ignore */ }
    });
  }

  /* ------------------------------------------------------------------------
     2. Responsive Popover Navbar (modern-web-guidance: navbar)
        Measures natural inline row width via ResizeObserver; uses setAttribute
     ------------------------------------------------------------------------ */
  const header = document.querySelector('.site-header');
  const inner = header ? header.querySelector('.header-inner') : null;
  const menu = document.getElementById('site-menu');

  if (header && inner && menu) {
    const supportsPopover = Object.hasOwn(HTMLElement.prototype, 'popover');
    let lastHeaderWidth = 0;

    function syncNavLayout(forceMeasure) {
      const currentWidth = header.clientWidth;
      const isCurrentlyWide = header.classList.contains('is-wide');
      if (!forceMeasure && !isCurrentlyWide && currentWidth <= lastHeaderWidth) {
        return;
      }
      lastHeaderWidth = currentWidth;

      const wasOpen = supportsPopover && menu.matches(':popover-open');
      header.classList.add('is-measuring');
      header.classList.add('is-wide');
      menu.removeAttribute('popover');

      const fitsInline = inner.scrollWidth <= inner.clientWidth + 1;

      if (fitsInline) {
        header.classList.add('is-wide');
        menu.removeAttribute('popover');
      } else {
        header.classList.remove('is-wide');
        menu.setAttribute('popover', 'auto');
        if (wasOpen && typeof menu.showPopover === 'function') {
          try { menu.showPopover(); } catch { /* already open */ }
        }
      }

      requestAnimationFrame(() => header.classList.remove('is-measuring'));
    }

    if (typeof ResizeObserver !== 'undefined') {
      const ro = new ResizeObserver(() => syncNavLayout(false));
      ro.observe(header);
      ro.observe(menu);
    }
    window.addEventListener('resize', () => syncNavLayout(true));
    syncNavLayout(true);
  }

  /* ------------------------------------------------------------------------
     3. Login Page: Password Visibility Toggle & Demo Quick-Fill Buttons
     ------------------------------------------------------------------------ */
  const pwdInput = document.getElementById('password');
  const toggleBtn = document.getElementById('toggle-password');
  if (pwdInput && toggleBtn) {
    toggleBtn.addEventListener('click', () => {
      const visible = pwdInput.type === 'text';
      pwdInput.type = visible ? 'password' : 'text';
      toggleBtn.setAttribute('aria-pressed', String(!visible));
      toggleBtn.textContent = visible ? 'Mostrar' : 'Ocultar';
    });
  }

  document.querySelectorAll('.demo-fill-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const userField = document.getElementById('username');
      const passField = document.getElementById('password');
      if (userField && passField) {
        userField.value = btn.dataset.user || '';
        passField.value = btn.dataset.pass || '';
        userField.focus();
      }
    });
  });

  /* ------------------------------------------------------------------------
     4. Form UX: Double-Submit Protection, Blur Validation & Character Counter
     ------------------------------------------------------------------------ */
  document.querySelectorAll('form[data-prevent-double-submit]').forEach((form) => {
    form.addEventListener('submit', (e) => {
      if (!form.checkValidity()) {
        const firstInvalid = form.querySelector(':invalid');
        if (firstInvalid) firstInvalid.focus();
        return;
      }
      const submitBtn = form.querySelector('button[type="submit"]');
      if (submitBtn && !submitBtn.disabled) {
        submitBtn.disabled = true;
        submitBtn.dataset.originalText = submitBtn.textContent;
        submitBtn.textContent = 'Procesando...';
      }
    });
  });

  document.querySelectorAll('textarea[data-char-counter]').forEach((ta) => {
    const counter = document.getElementById(ta.dataset.charCounter);
    const min = Number(ta.getAttribute('minlength') || 0);
    const max = Number(ta.getAttribute('maxlength') || 800);
    if (!counter) return;

    function updateCounter() {
      const len = ta.value.trim().length;
      if (len < min) {
        counter.textContent = `${len} / ${max} caracteres (minimo ${min})`;
      } else {
        counter.textContent = `${len} / ${max} caracteres`;
      }
    }
    ta.addEventListener('input', updateCounter);
    updateCounter();
  });

  /* ------------------------------------------------------------------------
     5. New Incident Page: Live Deterministic Priority Matrix Preview (RF-07)
     ------------------------------------------------------------------------ */
  const catSelect = document.getElementById('categoria');
  const impactRadios = document.querySelectorAll('input[name="impacto"]');
  const previewBadge = document.getElementById('priority-preview-badge');
  const previewReason = document.getElementById('priority-preview-reason');

  if (catSelect && impactRadios.length > 0 && previewBadge) {
    function computePriority(cat, imp) {
      if (!cat || !imp) return null;
      if (imp === 'ALTO') return 'ALTA';
      if (cat === 'RED' && imp === 'MEDIO') return 'ALTA';
      if (imp === 'MEDIO') return 'MEDIA';
      return 'BAJA';
    }

    function updatePriorityPreview() {
      const cat = catSelect.value;
      const checked = document.querySelector('input[name="impacto"]:checked');
      const imp = checked ? checked.value : '';

      document.querySelectorAll('.matrix-cell').forEach((cell) => {
        const active = cell.dataset.cat === cat && cell.dataset.imp === imp;
        cell.classList.toggle('is-active', active);
      });

      const prio = computePriority(cat, imp);
      if (!prio) {
        previewBadge.className = 'badge badge-REGISTRADA';
        previewBadge.textContent = 'Pendiente';
        if (previewReason) {
          previewReason.textContent = 'Seleccione categoria e impacto para calcular prioridad v1.0.';
        }
        return;
      }

      previewBadge.className = `badge badge-${prio}`;
      previewBadge.textContent = `Prioridad ${prio}`;
      if (previewReason) {
        if (cat === 'RED' && imp === 'MEDIO') {
          previewReason.textContent = 'Regla SC-01 / RN-05: RED + MEDIO se eleva automaticamente a ALTA.';
        } else {
          previewReason.textContent = `Matriz determinista v1.0: ${cat} + ${imp} -> ${prio}.`;
        }
      }
    }

    catSelect.addEventListener('change', updatePriorityPreview);
    impactRadios.forEach((r) => r.addEventListener('change', updatePriorityPreview));
    updatePriorityPreview();
  }

  /* ------------------------------------------------------------------------
     6. Instant Table Filtering & Accessible Sorting (Equipos & Incidencias)
     ------------------------------------------------------------------------ */
  document.querySelectorAll('[data-filter-table]').forEach((toolbar) => {
    const tableId = toolbar.dataset.filterTable;
    const table = document.getElementById(tableId);
    if (!table) return;

    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr[data-row]'));
    const countEl = document.getElementById(`${tableId}-count`);
    const emptyRow = document.getElementById(`${tableId}-empty-filter`);
    const searchInput = toolbar.querySelector('[data-filter-search]');
    const selectFilters = Array.from(toolbar.querySelectorAll('select[data-filter-key]'));
    const clearBtn = toolbar.querySelector('[data-filter-clear]');

    function applyFilters() {
      const query = (searchInput ? searchInput.value : '').trim().toLowerCase();
      let visible = 0;

      rows.forEach((row) => {
        let match = true;
        if (query) {
          const hay = (row.dataset.search || row.textContent || '').toLowerCase();
          if (!hay.includes(query)) match = false;
        }
        if (match) {
          for (const sel of selectFilters) {
            const val = sel.value;
            if (val && row.dataset[sel.dataset.filterKey] !== val) {
              match = false;
              break;
            }
          }
        }
        row.hidden = !match;
        if (match) visible++;
      });

      if (emptyRow) {
        emptyRow.hidden = visible > 0 || rows.length === 0;
      }
      if (countEl) {
        countEl.textContent = `Mostrando ${visible} de ${rows.length} registros`;
      }
    }

    if (searchInput) searchInput.addEventListener('input', applyFilters);
    selectFilters.forEach((sel) => sel.addEventListener('change', applyFilters));
    if (clearBtn) {
      clearBtn.addEventListener('click', () => {
        if (searchInput) searchInput.value = '';
        selectFilters.forEach((sel) => { sel.value = ''; });
        applyFilters();
        if (searchInput) searchInput.focus();
      });
    }

    // Column sorting with aria-sort
    table.querySelectorAll('thead th button.sort-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const th = btn.closest('th');
        const colIdx = Array.from(th.parentElement.children).indexOf(th);
        const current = th.getAttribute('aria-sort');
        const nextDir = current === 'ascending' ? 'descending' : 'ascending';

        table.querySelectorAll('thead th').forEach((h) => h.removeAttribute('aria-sort'));
        th.setAttribute('aria-sort', nextDir);

        rows.sort((a, b) => {
          const aCell = a.children[colIdx];
          const bCell = b.children[colIdx];
          const aVal = (aCell?.dataset.sortValue ?? aCell?.textContent ?? '').trim().toLowerCase();
          const bVal = (bCell?.dataset.sortValue ?? bCell?.textContent ?? '').trim().toLowerCase();
          const numA = Number(aVal);
          const numB = Number(bVal);
          let cmp;
          if (!Number.isNaN(numA) && !Number.isNaN(numB) && aVal !== '' && bVal !== '') {
            cmp = numA - numB;
          } else {
            cmp = aVal.localeCompare(bVal, 'es');
          }
          return nextDir === 'ascending' ? cmp : -cmp;
        });

        rows.forEach((r) => tbody.appendChild(r));
        if (emptyRow) tbody.appendChild(emptyRow);
      });
    });

    applyFilters();
  });

  /* ------------------------------------------------------------------------
     7. Recurrence Report: Quick Date Presets, Print & UTF-8 CSV Export
     ------------------------------------------------------------------------ */
  document.querySelectorAll('[data-date-preset]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const days = Number(btn.dataset.datePreset);
      const desde = document.getElementById('desde');
      const hasta = document.getElementById('hasta');
      if (!desde || !hasta) return;

      const end = new Date();
      const start = new Date();
      start.setDate(end.getDate() - days);

      const fmt = (d) => {
        const y = d.getFullYear();
        const m = String(d.getMonth() + 1).padStart(2, '0');
        const day = String(d.getDate()).padStart(2, '0');
        return `${y}-${m}-${day}`;
      };
      desde.value = fmt(start);
      hasta.value = fmt(end);
      desde.form?.requestSubmit();
    });
  });

  const printBtn = document.getElementById('btn-print-report');
  if (printBtn) {
    printBtn.addEventListener('click', () => window.print());
  }

  const csvBtn = document.getElementById('btn-export-csv');
  if (csvBtn) {
    csvBtn.addEventListener('click', () => {
      const table = document.getElementById('tabla-recurrencia');
      if (!table) return;
      const lines = [];
      table.querySelectorAll('tr').forEach((tr) => {
        if (tr.hidden || tr.querySelector('td[colspan]')) return;
        const cells = Array.from(tr.querySelectorAll('th, td')).map((cell) => {
          const text = (cell.dataset.csvValue ?? cell.textContent ?? '').replace(/\s+/g, ' ').trim();
          return `"${text.replace(/"/g, '""')}"`;
        });
        if (cells.length) lines.push(cells.join(','));
      });
      const csv = '\uFEFF' + lines.join('\r\n');
      const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      const desde = document.getElementById('desde')?.value || 'inicio';
      const hasta = document.getElementById('hasta')?.value || 'fin';
      link.href = url;
      link.download = `SIGIT-Lab_Recurrencia_${desde}_a_${hasta}.csv`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    });
  }

  /* ------------------------------------------------------------------------
     8. Native <dialog> Confirmation for Closing Resolved Incident (RF-08)
     ------------------------------------------------------------------------ */
  const openCloseDialogBtn = document.getElementById('btn-open-close-dialog');
  const closeDialog = document.getElementById('dialog-cerrar-incidencia');
  const cancelCloseDialogBtn = document.getElementById('btn-cancel-close-dialog');
  if (openCloseDialogBtn && closeDialog && typeof closeDialog.showModal === 'function') {
    openCloseDialogBtn.addEventListener('click', () => closeDialog.showModal());
    if (cancelCloseDialogBtn) {
      cancelCloseDialogBtn.addEventListener('click', () => closeDialog.close());
    }
    closeDialog.addEventListener('click', (e) => {
      if (e.target === closeDialog) closeDialog.close();
    });
  }

  /* ------------------------------------------------------------------------
     9. SC-04: Technical Alert Polling (ROLE_TECNICO) & Previous Solution Copy
     ------------------------------------------------------------------------ */
  const alertBadge = document.getElementById('nav-alert-badge');
  if (alertBadge) {
    let pollTimer = null;

    async function refreshAlerts() {
      try {
        const res = await fetch('/api/alertas/resumen', { headers: { Accept: 'application/json' } });
        if (!res.ok) return;
        const data = await res.json();
        const total = Number(data.totalAlertas || 0);
        alertBadge.textContent = String(total);
        alertBadge.hidden = total <= 0;
        alertBadge.title = `${total} alertas activas (${data.criticas || 0} criticas)`;
      } catch {
        /* silencioso en modo desconectado/recarga */
      }
    }

    refreshAlerts();
    pollTimer = window.setInterval(refreshAlerts, 15000);
    window.addEventListener('beforeunload', () => {
      if (pollTimer) window.clearInterval(pollTimer);
    });
  }

  document.querySelectorAll('.btn-copy-solution').forEach((btn) => {
    btn.addEventListener('click', () => {
      const target = document.getElementById('solucion');
      if (target) {
        target.value = btn.dataset.solutionText || '';
        target.dispatchEvent(new Event('input', { bubbles: true }));
        target.focus();
      }
    });
  });
})();
