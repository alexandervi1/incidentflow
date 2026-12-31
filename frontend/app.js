const API = "/api";
let token = localStorage.getItem("if_token") || "";
let currentUser = null;
let usersCache = [];

const $ = (id) => document.getElementById(id);

function showAlert(msg, isError = true) {
  const box = $("alert-box");
  box.textContent = msg;
  box.className = `alert ${isError ? "error" : "ok"}`;
}

function clearAlert() {
  const box = $("alert-box");
  box.className = "alert hidden";
  box.textContent = "";
}

function formatDetail(detail) {
  if (!detail) return "Error inesperado";
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((d) => d.msg || JSON.stringify(d)).join("; ");
  }
  return JSON.stringify(detail);
}

async function apiFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API}${path}`, { ...options, headers });
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = text; }

  if (res.status === 401 && path !== "/auth/login") {
    token = "";
    localStorage.removeItem("if_token");
    setLoggedOut();
    showAlert("Sesión expirada o no válida.");
    throw new Error("401");
  }

  if (!res.ok) {
    const msg = formatDetail(data?.detail || data);
    throw new Error(`${res.status}: ${msg}`);
  }
  return data;
}

function setLoggedOut() {
  currentUser = null;
  $("session-bar").classList.add("hidden");
  $("view-auth").classList.remove("hidden");
  $("view-app").classList.add("hidden");
}

async function setLoggedIn() {
  currentUser = await apiFetch("/auth/me");
  $("user-badge").textContent = `${currentUser.nombre} (${currentUser.rol})`;
  $("session-bar").classList.remove("hidden");
  $("view-auth").classList.add("hidden");
  $("view-app").classList.remove("hidden");

  try {
    usersCache = await apiFetch("/usuarios");
  } catch {
    usersCache = [];
  }
  await Promise.all([loadKpis(), loadIncidents()]);
}

async function loadKpis() {
  try {
    const k = await apiFetch("/indicadores");
    const tiempo = k.tiempo_promedio_resolucion_horas;
    $("kpis-box").innerHTML = `
      <div class="kpi"><strong>Total</strong><span>${k.total ?? 0}</span></div>
      <div class="kpi"><strong>% Resueltas</strong><span>${k.porcentaje_resueltas ?? 0}%</span></div>
      <div class="kpi"><strong>Sin asignar</strong><span>${k.sin_asignar ?? 0}</span></div>
      <div class="kpi"><strong>Tiempo prom.</strong><span>${tiempo != null ? `${tiempo} h` : "-"}</span></div>
    `;
  } catch {
    $("kpis-box").innerHTML = "";
  }
}

async function loadIncidents() {
  const params = new URLSearchParams();
  const q = $("filter-q").value.trim();
  const prioridad = $("filter-prioridad").value;
  const estado = $("filter-estado").value;
  if (q) params.set("q", q);
  if (prioridad) params.set("prioridad", prioridad);
  if (estado) params.set("estado", estado);

  const query = params.toString() ? `?${params.toString()}` : "";
  const items = await apiFetch(`/incidencias${query}`);
  const list = Array.isArray(items) ? items : (items?.items || []);
  const tbody = $("incidents-tbody");

  tbody.innerHTML = list.map((inc) => {
    const userOptions = [
      `<option value="">Sin asignar</option>`,
      ...usersCache.map((u) =>
        `<option value="${u.id}" ${u.id === inc.responsable_id ? "selected" : ""}>${escapeHtml(u.nombre)}</option>`
      ),
    ].join("");

    const deleteBtn = currentUser?.rol === "admin"
      ? `<button type="button" class="danger" data-action="delete" data-id="${inc.id}">Eliminar</button>`
      : "";

    return `
      <tr>
        <td>${inc.id}</td>
        <td><strong>${escapeHtml(inc.titulo)}</strong><div class="sub">${escapeHtml(inc.descripcion || "")}</div></td>
        <td>${escapeHtml(inc.prioridad)}</td>
        <td>
          <select data-action="estado" data-id="${inc.id}" aria-label="Estado de la incidencia ${inc.id}">
            ${["pendiente", "en_proceso", "resuelta", "cerrada"].map((st) =>
              `<option value="${st}" ${st === inc.estado ? "selected" : ""}>${st}</option>`
            ).join("")}
          </select>
        </td>
        <td>
          <select data-action="asignar" data-id="${inc.id}" aria-label="Responsable de la incidencia ${inc.id}">${userOptions}</select>
        </td>
        <td class="td-actions">
          <button type="button" data-action="edit" data-id="${inc.id}">Editar</button>
          ${deleteBtn}
        </td>
      </tr>
    `;
  }).join("") || `<tr><td colspan="6">Sin incidencias.</td></tr>`;
}

function escapeHtml(str) {
  return String(str).replace(/[&<>"']/g, (m) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[m]));
}

function openIncidentForm(inc = null) {
  const form = $("form-incident");
  form.reset();
  form.elements.id.value = inc ? inc.id : "";
  $("form-title").textContent = inc ? `Editar incidencia #${inc.id}` : "Nueva incidencia";
  $("fecha-resolucion-wrap").classList.toggle("hidden", !inc);

  if (inc) {
    form.elements.titulo.value = inc.titulo || "";
    form.elements.descripcion.value = inc.descripcion || "";
    form.elements.prioridad.value = inc.prioridad || "media";
    if (inc.fecha_resolucion) {
      form.elements.fecha_resolucion.value = String(inc.fecha_resolucion).slice(0, 16);
    }
  }
  $("incident-form-card").classList.remove("hidden");
}

$("tab-login").addEventListener("click", () => {
  $("tab-login").classList.add("active");
  $("tab-register").classList.remove("active");
  $("form-login").classList.remove("hidden");
  $("form-register").classList.add("hidden");
});

$("tab-register").addEventListener("click", () => {
  $("tab-register").classList.add("active");
  $("tab-login").classList.remove("active");
  $("form-register").classList.remove("hidden");
  $("form-login").classList.add("hidden");
});

$("form-login").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();
  try {
    const fd = new FormData(e.target);
    const data = await apiFetch("/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: fd.get("email").trim(),
        password: fd.get("password"),
      }),
    });
    token = data.access_token;
    localStorage.setItem("if_token", token);
    await setLoggedIn();
    showAlert("Sesión iniciada.", false);
  } catch (err) {
    showAlert(err.message);
  }
});

$("form-register").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();
  try {
    const fd = new FormData(e.target);
    await apiFetch("/auth/registro", {
      method: "POST",
      body: JSON.stringify({
        nombre: fd.get("nombre").trim(),
        email: fd.get("email").trim(),
        password: fd.get("password"),
      }),
    });
    showAlert("Usuario registrado. Ya puedes iniciar sesión.", false);
    $("tab-login").click();
  } catch (err) {
    showAlert(err.message);
  }
});

$("btn-logout").addEventListener("click", async () => {
  try { await apiFetch("/auth/logout", { method: "POST" }); } catch {}
  token = "";
  localStorage.removeItem("if_token");
  setLoggedOut();
});

$("btn-filter").addEventListener("click", () => loadIncidents().catch((e) => showAlert(e.message)));
$("btn-new-incident").addEventListener("click", () => openIncidentForm(null));
$("btn-cancel-form").addEventListener("click", () => $("incident-form-card").classList.add("hidden"));

$("form-incident").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();
  const fd = new FormData(e.target);
  const id = fd.get("id");
  const titulo = fd.get("titulo").trim();
  const descripcion = fd.get("descripcion").trim();
  const prioridad = fd.get("prioridad");

  try {
    if (!id) {
      await apiFetch("/incidencias", {
        method: "POST",
        body: JSON.stringify({ titulo, descripcion, prioridad }),
      });
      showAlert("Incidencia creada.", false);
    } else {
      const payload = { titulo, descripcion, prioridad };
      const fechaRes = fd.get("fecha_resolucion");
      if (fechaRes) payload.fecha_resolucion = new Date(fechaRes).toISOString();
      await apiFetch(`/incidencias/${id}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      showAlert("Incidencia actualizada.", false);
    }
    $("incident-form-card").classList.add("hidden");
    await Promise.all([loadKpis(), loadIncidents()]);
  } catch (err) {
    showAlert(err.message);
  }
});

$("incidents-tbody").addEventListener("change", async (e) => {
  const el = e.target;
  const id = el.dataset.id;
  if (!id) return;
  clearAlert();

  try {
    if (el.dataset.action === "estado") {
      await apiFetch(`/incidencias/${id}/estado`, {
        method: "PATCH",
        body: JSON.stringify({ estado: el.value }),
      });
      showAlert("Estado actualizado.", false);
      await Promise.all([loadKpis(), loadIncidents()]);
    } else if (el.dataset.action === "asignar" && el.value) {
      await apiFetch(`/incidencias/${id}/asignar`, {
        method: "PATCH",
        body: JSON.stringify({ responsable_id: Number(el.value) }),
      });
      showAlert("Responsable asignado.", false);
      await Promise.all([loadKpis(), loadIncidents()]);
    }
  } catch (err) {
    showAlert(err.message);
    await loadIncidents();
  }
});

$("incidents-tbody").addEventListener("click", async (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  const { action, id } = btn.dataset;
  clearAlert();

  try {
    if (action === "edit") {
      const inc = await apiFetch(`/incidencias/${id}`);
      openIncidentForm(inc);
    } else if (action === "delete") {
      await apiFetch(`/incidencias/${id}`, { method: "DELETE" });
      showAlert("Incidencia eliminada.", false);
      await Promise.all([loadKpis(), loadIncidents()]);
    }
  } catch (err) {
    showAlert(err.message);
  }
});

if (token) {
  setLoggedIn().catch(() => setLoggedOut());
} else {
  setLoggedOut();
}
