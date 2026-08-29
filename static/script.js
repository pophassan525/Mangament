const API = "/api/employees";
let allEmployees = [];
let currentList = [];
let currentPage = 1;
const PAGE_SIZE = 15;

// ---------- helpers ----------
function toast(msg, isError = false) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.toggle("error", isError);
  el.classList.add("show");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => el.classList.remove("show"), 2600);
}

function fmt(n) {
  return new Intl.NumberFormat("en-US").format(Math.round(n));
}

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "حدث خطأ غير متوقع");
  return data;
}

// ---------- rendering ----------
function renderTable(list, resetPage = true) {
  currentList = list;
  if (resetPage) currentPage = 1;

  const body = document.getElementById("roster-body");
  const emptyMsg = document.getElementById("empty-msg");
  body.innerHTML = "";

  document.getElementById("row-count").textContent = `${list.length} EMPLOYEES`;

  if (list.length === 0) {
    emptyMsg.style.display = "block";
    updatePager(0, 0);
    return;
  }
  emptyMsg.style.display = "none";

  const totalPages = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
  if (currentPage > totalPages) currentPage = totalPages;
  const start = (currentPage - 1) * PAGE_SIZE;
  const pageItems = list.slice(start, start + PAGE_SIZE);

  pageItems.forEach((emp) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="en">#${emp.id}</td>
      <td>${escapeHtml(emp.name)}</td>
      <td class="en">${emp.age}</td>
      <td class="salary">${fmt(emp.salary)}</td>
      <td>${escapeHtml(emp.department || "General")}</td>
      <td>
        <div class="row-actions">
          <button class="icon-btn" title="تعديل" data-edit="${emp.id}">✎</button>
          <button class="icon-btn danger" title="حذف" data-del="${emp.id}">✕</button>
        </div>
      </td>`;
    body.appendChild(tr);
  });

  body.querySelectorAll("[data-edit]").forEach((btn) =>
    btn.addEventListener("click", () => openEdit(btn.dataset.edit))
  );
  body.querySelectorAll("[data-del]").forEach((btn) =>
    btn.addEventListener("click", () => deleteOne(btn.dataset.del))
  );

  updatePager(currentPage, totalPages);
}

function updatePager(page, totalPages) {
  const pager = document.getElementById("pager");
  const info = document.getElementById("pager-info");
  const prev = document.getElementById("pager-prev");
  const next = document.getElementById("pager-next");

  if (totalPages <= 1) {
    pager.style.display = "none";
    return;
  }
  pager.style.display = "flex";
  info.textContent = `PAGE ${page} / ${totalPages}`;
  prev.disabled = page <= 1;
  next.disabled = page >= totalPages;
}

document.getElementById("pager-prev").addEventListener("click", () => {
  currentPage -= 1;
  renderTable(currentList, false);
});
document.getElementById("pager-next").addEventListener("click", () => {
  currentPage += 1;
  renderTable(currentList, false);
});

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

async function refreshAll() {
  const [employees, stats] = await Promise.all([
    api(API),
    api("/api/stats"),
  ]);
  allEmployees = employees;
  renderTable(allEmployees);
  updateGauges(employees, stats);
}

function updateGauges(employees, stats) {
  const count = employees.length;
  const maxCountRef = Math.max(count, 10);
  setGauge("gauge-count", "stat-count", count, (count / maxCountRef) * 100, fmt(count));

  const totalPayroll = stats.total || 0;
  setGauge(
    "gauge-payroll", "stat-payroll",
    totalPayroll,
    Math.min((totalPayroll / Math.max(totalPayroll, 1)) * 100, 100),
    totalPayroll >= 1000 ? `${fmt(totalPayroll / 1000)}K` : fmt(totalPayroll)
  );

  const avgAge = stats.avg_age || 0;
  setGauge("gauge-age", "stat-age", avgAge, Math.min((avgAge / 65) * 100, 100), fmt(avgAge));

  const avgSalary = stats.avg_salary || 0;
  setGauge(
    "gauge-salary", "stat-salary",
    avgSalary,
    Math.min((avgSalary / 20000) * 100, 100),
    avgSalary >= 1000 ? `${fmt(avgSalary / 1000)}K` : fmt(avgSalary)
  );
}

function setGauge(gaugeId, valueId, raw, pct, label) {
  const gauge = document.getElementById(gaugeId);
  gauge.style.setProperty("--pct", Math.max(0, Math.min(100, pct)));
  document.getElementById(valueId).textContent = label;
}

// ---------- add employee ----------
document.getElementById("add-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = document.getElementById("f-name").value.trim();
  const age = document.getElementById("f-age").value;
  const salary = document.getElementById("f-salary").value;
  const department = document.getElementById("f-department").value.trim() || "General";

  try {
    await api(API, {
      method: "POST",
      body: JSON.stringify({ name, age, salary, department }),
    });
    toast(`تم تسجيل الموظف "${name}" بنجاح ✅`);
    e.target.reset();
    await refreshAll();
  } catch (err) {
    toast(err.message, true);
  }
});

// ---------- update salary by name ----------
document.getElementById("btn-update-salary").addEventListener("click", async () => {
  const name = document.getElementById("us-name").value.trim();
  const salary = document.getElementById("us-salary").value;
  if (!name || !salary) return toast("اكتب الاسم والراتب الجديد", true);
  try {
    await api("/api/employees/update-salary", {
      method: "POST",
      body: JSON.stringify({ name, salary }),
    });
    toast(`تم تحديث راتب "${name}"`);
    document.getElementById("us-name").value = "";
    document.getElementById("us-salary").value = "";
    await refreshAll();
  } catch (err) {
    toast(err.message, true);
  }
});

// ---------- delete by age range ----------
document.getElementById("btn-delete-range").addEventListener("click", async () => {
  const from = document.getElementById("del-from").value;
  const to = document.getElementById("del-to").value;
  if (from === "" || to === "") return toast("حدد نطاق العمر (من - إلى)", true);
  if (!confirm(`هل أنت متأكد من حذف كل الموظفين من عمر ${from} إلى ${to}؟`)) return;
  try {
    const res = await api("/api/employees/delete-by-age", {
      method: "POST",
      body: JSON.stringify({ age_from: from, age_to: to }),
    });
    toast(`تم حذف ${res.deleted} موظف`);
    document.getElementById("del-from").value = "";
    document.getElementById("del-to").value = "";
    await refreshAll();
  } catch (err) {
    toast(err.message, true);
  }
});

// ---------- single delete ----------
async function deleteOne(id) {
  const emp = allEmployees.find((e) => String(e.id) === String(id));
  if (!confirm(`حذف "${emp?.name}"؟`)) return;
  try {
    await api(`${API}/${id}`, { method: "DELETE" });
    toast("تم الحذف");
    await refreshAll();
  } catch (err) {
    toast(err.message, true);
  }
}

// ---------- edit modal ----------
const modal = document.getElementById("edit-modal");

function openEdit(id) {
  const emp = allEmployees.find((e) => String(e.id) === String(id));
  if (!emp) return;
  document.getElementById("edit-id").value = emp.id;
  document.getElementById("edit-name").value = emp.name;
  document.getElementById("edit-age").value = emp.age;
  document.getElementById("edit-salary").value = emp.salary;
  document.getElementById("edit-department").value = emp.department || "General";
  modal.classList.add("show");
}

document.getElementById("edit-cancel").addEventListener("click", () => modal.classList.remove("show"));
modal.addEventListener("click", (e) => { if (e.target === modal) modal.classList.remove("show"); });

document.getElementById("edit-save").addEventListener("click", async () => {
  const id = document.getElementById("edit-id").value;
  const name = document.getElementById("edit-name").value.trim();
  const age = document.getElementById("edit-age").value;
  const salary = document.getElementById("edit-salary").value;
  const department = document.getElementById("edit-department").value.trim();

  try {
    await api(`${API}/${id}`, {
      method: "PUT",
      body: JSON.stringify({ name, age, salary, department }),
    });
    toast("تم حفظ التعديل");
    modal.classList.remove("show");
    await refreshAll();
  } catch (err) {
    toast(err.message, true);
  }
});

// ---------- search ----------
document.getElementById("search-box").addEventListener("input", (e) => {
  const q = e.target.value.trim().toLowerCase();
  if (!q) return renderTable(allEmployees);
  const filtered = allEmployees.filter(
    (emp) =>
      emp.name.toLowerCase().includes(q) ||
      (emp.department || "").toLowerCase().includes(q)
  );
  renderTable(filtered);
});

// ---------- init ----------
refreshAll().catch((err) => toast(err.message, true));
