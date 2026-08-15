// ---------- Guest Management page logic ----------

async function loadGuests(nameFilter = "") {
  const tbody = document.getElementById("guestTableBody");
  tbody.innerHTML = `<tr><td colspan="7" class="empty-state">Loading guests...</td></tr>`;
  try {
    const guests = nameFilter
      ? await apiRequest(`/guests/search?name=${encodeURIComponent(nameFilter)}`)
      : await apiRequest("/guests");

    if (!guests.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No guests found.</td></tr>`;
      return;
    }

    tbody.innerHTML = guests
      .map(
        (g) => `
      <tr>
        <td>${g.id}</td>
        <td>${escapeHtml(g.name)}</td>
        <td>${escapeHtml(g.email)}</td>
        <td>${escapeHtml(g.phone)}</td>
        <td>${escapeHtml(g.address || "—")}</td>
        <td>${escapeHtml(g.id_proof || "—")}</td>
        <td class="row-actions">
          <button class="btn btn-secondary btn-small" onclick="openEditGuest(${g.id})">✏️ Edit</button>
          <button class="btn btn-danger btn-small" onclick="deleteGuest(${g.id})">🗑️ Delete</button>
        </td>
      </tr>`
      )
      .join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-state">Failed to load guests: ${escapeHtml(e.message)}</td></tr>`;
  }
}

document.getElementById("addGuestForm").addEventListener("submit", async (evt) => {
  evt.preventDefault();
  const payload = {
    name: document.getElementById("name").value.trim(),
    email: document.getElementById("email").value.trim(),
    phone: document.getElementById("phone").value.trim(),
    address: document.getElementById("address").value.trim() || null,
    id_proof: document.getElementById("idProof").value.trim() || null,
  };
  try {
    await apiRequest("/guests", { method: "POST", body: JSON.stringify(payload) });
    showMessage("guestMessage", "Guest added successfully!", "success");
    evt.target.reset();
    loadGuests();
  } catch (e) {
    showMessage("guestMessage", `Error: ${e.message}`, "error");
  }
});

document.getElementById("searchBtn").addEventListener("click", () => {
  loadGuests(document.getElementById("searchInput").value.trim());
});
document.getElementById("searchInput").addEventListener("keyup", (e) => {
  if (e.key === "Enter") loadGuests(e.target.value.trim());
});
document.getElementById("clearSearchBtn").addEventListener("click", () => {
  document.getElementById("searchInput").value = "";
  loadGuests();
});

let currentGuests = [];

async function openEditGuest(id) {
  try {
    const g = await apiRequest(`/guests/${id}`);
    document.getElementById("editId").value = g.id;
    document.getElementById("editName").value = g.name;
    document.getElementById("editEmail").value = g.email;
    document.getElementById("editPhone").value = g.phone;
    document.getElementById("editAddress").value = g.address || "";
    document.getElementById("editIdProof").value = g.id_proof || "";
    openModal("editModal");
  } catch (e) {
    showMessage("guestMessage", `Error: ${e.message}`, "error");
  }
}

document.getElementById("editGuestForm").addEventListener("submit", async (evt) => {
  evt.preventDefault();
  const id = document.getElementById("editId").value;
  const payload = {
    name: document.getElementById("editName").value.trim(),
    email: document.getElementById("editEmail").value.trim(),
    phone: document.getElementById("editPhone").value.trim(),
    address: document.getElementById("editAddress").value.trim() || null,
    id_proof: document.getElementById("editIdProof").value.trim() || null,
  };
  try {
    await apiRequest(`/guests/${id}`, { method: "PUT", body: JSON.stringify(payload) });
    showMessage("guestMessage", "Guest updated successfully!", "success");
    closeModal("editModal");
    loadGuests();
  } catch (e) {
    showMessage("guestMessage", `Error: ${e.message}`, "error");
  }
});

async function deleteGuest(id) {
  if (!confirm("Are you sure you want to delete this guest? This cannot be undone.")) return;
  try {
    await apiRequest(`/guests/${id}`, { method: "DELETE" });
    showMessage("guestMessage", "Guest deleted successfully!", "success");
    loadGuests();
  } catch (e) {
    showMessage("guestMessage", `Error: ${e.message}`, "error");
  }
}

loadGuests();
