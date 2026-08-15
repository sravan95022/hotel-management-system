// ---------- Room Management page logic ----------

let showingAvailableOnly = false;

async function loadRooms(typeFilter = "") {
  const tbody = document.getElementById("roomTableBody");
  tbody.innerHTML = `<tr><td colspan="8" class="empty-state">Loading rooms...</td></tr>`;
  try {
    let rooms;
    if (showingAvailableOnly) {
      rooms = await apiRequest("/rooms/available");
    } else if (typeFilter) {
      rooms = await apiRequest(`/rooms/search?room_type=${encodeURIComponent(typeFilter)}`);
    } else {
      rooms = await apiRequest("/rooms");
    }

    if (!rooms.length) {
      tbody.innerHTML = `<tr><td colspan="8" class="empty-state">No rooms found.</td></tr>`;
      return;
    }

    tbody.innerHTML = rooms
      .map(
        (r) => `
      <tr>
        <td>${r.id}</td>
        <td>${escapeHtml(r.room_number)}</td>
        <td>${escapeHtml(r.room_type)}</td>
        <td>${formatCurrency(r.price_per_night)}</td>
        <td>${r.capacity}</td>
        <td>${escapeHtml(r.description || "—")}</td>
        <td><span class="badge badge-${r.status}">${r.status}</span></td>
        <td class="row-actions">
          <button class="btn btn-secondary btn-small" onclick="openEditRoom(${r.id})">✏️ Edit</button>
          <button class="btn btn-danger btn-small" onclick="deleteRoom(${r.id})">🗑️ Delete</button>
        </td>
      </tr>`
      )
      .join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" class="empty-state">Failed to load rooms: ${escapeHtml(e.message)}</td></tr>`;
  }
}

document.getElementById("addRoomForm").addEventListener("submit", async (evt) => {
  evt.preventDefault();
  const payload = {
    room_number: document.getElementById("roomNumber").value.trim(),
    room_type: document.getElementById("roomType").value,
    price_per_night: parseFloat(document.getElementById("price").value),
    capacity: parseInt(document.getElementById("capacity").value, 10),
    status: document.getElementById("status").value,
    description: document.getElementById("description").value.trim() || null,
  };
  try {
    await apiRequest("/rooms", { method: "POST", body: JSON.stringify(payload) });
    showMessage("roomMessage", "Room added successfully!", "success");
    evt.target.reset();
    loadRooms();
  } catch (e) {
    showMessage("roomMessage", `Error: ${e.message}`, "error");
  }
});

document.getElementById("searchBtn").addEventListener("click", () => {
  showingAvailableOnly = false;
  loadRooms(document.getElementById("searchInput").value.trim());
});
document.getElementById("searchInput").addEventListener("keyup", (e) => {
  if (e.key === "Enter") {
    showingAvailableOnly = false;
    loadRooms(e.target.value.trim());
  }
});
document.getElementById("availableBtn").addEventListener("click", () => {
  showingAvailableOnly = true;
  document.getElementById("searchInput").value = "";
  loadRooms();
});
document.getElementById("clearSearchBtn").addEventListener("click", () => {
  showingAvailableOnly = false;
  document.getElementById("searchInput").value = "";
  loadRooms();
});

async function openEditRoom(id) {
  try {
    const r = await apiRequest(`/rooms/${id}`);
    document.getElementById("editId").value = r.id;
    document.getElementById("editRoomNumber").value = r.room_number;
    document.getElementById("editRoomType").value = r.room_type;
    document.getElementById("editPrice").value = r.price_per_night;
    document.getElementById("editCapacity").value = r.capacity;
    document.getElementById("editStatus").value = r.status;
    document.getElementById("editDescription").value = r.description || "";
    openModal("editModal");
  } catch (e) {
    showMessage("roomMessage", `Error: ${e.message}`, "error");
  }
}

document.getElementById("editRoomForm").addEventListener("submit", async (evt) => {
  evt.preventDefault();
  const id = document.getElementById("editId").value;
  const payload = {
    room_number: document.getElementById("editRoomNumber").value.trim(),
    room_type: document.getElementById("editRoomType").value,
    price_per_night: parseFloat(document.getElementById("editPrice").value),
    capacity: parseInt(document.getElementById("editCapacity").value, 10),
    status: document.getElementById("editStatus").value,
    description: document.getElementById("editDescription").value.trim() || null,
  };
  try {
    await apiRequest(`/rooms/${id}`, { method: "PUT", body: JSON.stringify(payload) });
    showMessage("roomMessage", "Room updated successfully!", "success");
    closeModal("editModal");
    loadRooms();
  } catch (e) {
    showMessage("roomMessage", `Error: ${e.message}`, "error");
  }
});

async function deleteRoom(id) {
  if (!confirm("Are you sure you want to delete this room? This cannot be undone.")) return;
  try {
    await apiRequest(`/rooms/${id}`, { method: "DELETE" });
    showMessage("roomMessage", "Room deleted successfully!", "success");
    loadRooms();
  } catch (e) {
    showMessage("roomMessage", `Error: ${e.message}`, "error");
  }
}

loadRooms();
