// ---------- Booking Management page logic ----------

async function populateGuestAndRoomSelects() {
  const guestSelect = document.getElementById("guestSelect");
  const roomSelect = document.getElementById("roomSelect");
  try {
    const [guests, rooms] = await Promise.all([
      apiRequest("/guests"),
      apiRequest("/rooms/available"),
    ]);

    guestSelect.innerHTML =
      `<option value="">Select guest</option>` +
      guests.map((g) => `<option value="${g.id}">${escapeHtml(g.name)} (${escapeHtml(g.email)})</option>`).join("");

    roomSelect.innerHTML =
      `<option value="">Select room</option>` +
      rooms
        .map(
          (r) =>
            `<option value="${r.id}">Room ${escapeHtml(r.room_number)} — ${escapeHtml(r.room_type)} (${formatCurrency(r.price_per_night)}/night)</option>`
        )
        .join("");
  } catch (e) {
    showMessage("bookingMessage", `Error loading guests/rooms: ${e.message}`, "error");
  }
}

async function loadBookings(guestNameFilter = "") {
  const tbody = document.getElementById("bookingTableBody");
  tbody.innerHTML = `<tr><td colspan="8" class="empty-state">Loading bookings...</td></tr>`;
  try {
    const bookings = guestNameFilter
      ? await apiRequest(`/bookings/search?guest_name=${encodeURIComponent(guestNameFilter)}`)
      : await apiRequest("/bookings");

    if (!bookings.length) {
      tbody.innerHTML = `<tr><td colspan="8" class="empty-state">No bookings found.</td></tr>`;
      return;
    }

    tbody.innerHTML = bookings
      .map(
        (b) => `
      <tr>
        <td>${b.id}</td>
        <td>${escapeHtml(b.guest_name || "—")}</td>
        <td>${escapeHtml(b.room_number || "—")} (${escapeHtml(b.room_type || "")})</td>
        <td>${formatDate(b.check_in_date)}</td>
        <td>${formatDate(b.check_out_date)}</td>
        <td>${formatCurrency(b.total_amount)}</td>
        <td><span class="badge badge-${b.status}">${b.status.replace("_", " ")}</span></td>
        <td class="row-actions">
          <button class="btn btn-secondary btn-small" onclick="openEditBooking(${b.id})">✏️ Edit</button>
          ${b.status === "confirmed" ? `<button class="btn btn-danger btn-small" onclick="cancelBooking(${b.id})">❌ Cancel</button>` : ""}
        </td>
      </tr>`
      )
      .join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" class="empty-state">Failed to load bookings: ${escapeHtml(e.message)}</td></tr>`;
  }
}

document.getElementById("addBookingForm").addEventListener("submit", async (evt) => {
  evt.preventDefault();
  const payload = {
    guest_id: parseInt(document.getElementById("guestSelect").value, 10),
    room_id: parseInt(document.getElementById("roomSelect").value, 10),
    check_in_date: document.getElementById("checkIn").value,
    check_out_date: document.getElementById("checkOut").value,
  };
  try {
    await apiRequest("/bookings", { method: "POST", body: JSON.stringify(payload) });
    showMessage("bookingMessage", "Room booked successfully!", "success");
    evt.target.reset();
    loadBookings();
    populateGuestAndRoomSelects();
  } catch (e) {
    showMessage("bookingMessage", `Error: ${e.message}`, "error");
  }
});

document.getElementById("searchBtn").addEventListener("click", () => {
  loadBookings(document.getElementById("searchInput").value.trim());
});
document.getElementById("searchInput").addEventListener("keyup", (e) => {
  if (e.key === "Enter") loadBookings(e.target.value.trim());
});
document.getElementById("clearSearchBtn").addEventListener("click", () => {
  document.getElementById("searchInput").value = "";
  loadBookings();
});

async function openEditBooking(id) {
  try {
    const b = await apiRequest(`/bookings/${id}`);
    const rooms = await apiRequest("/rooms/available");
    // Ensure current room is selectable even if not "available" (it's occupied by this booking)
    const roomSelect = document.getElementById("editRoomSelect");
    const currentRoom = await apiRequest(`/rooms/${b.room_id}`);
    const roomOptions = [...rooms];
    if (!roomOptions.find((r) => r.id === currentRoom.id)) roomOptions.unshift(currentRoom);

    roomSelect.innerHTML = roomOptions
      .map(
        (r) =>
          `<option value="${r.id}" ${r.id === b.room_id ? "selected" : ""}>Room ${escapeHtml(r.room_number)} — ${escapeHtml(r.room_type)} (${formatCurrency(r.price_per_night)}/night)</option>`
      )
      .join("");

    document.getElementById("editId").value = b.id;
    document.getElementById("editCheckIn").value = b.check_in_date;
    document.getElementById("editCheckOut").value = b.check_out_date;
    document.getElementById("editStatus").value = b.status;
    openModal("editModal");
  } catch (e) {
    showMessage("bookingMessage", `Error: ${e.message}`, "error");
  }
}

document.getElementById("editBookingForm").addEventListener("submit", async (evt) => {
  evt.preventDefault();
  const id = document.getElementById("editId").value;
  const payload = {
    room_id: parseInt(document.getElementById("editRoomSelect").value, 10),
    check_in_date: document.getElementById("editCheckIn").value,
    check_out_date: document.getElementById("editCheckOut").value,
    status: document.getElementById("editStatus").value,
  };
  try {
    await apiRequest(`/bookings/${id}`, { method: "PUT", body: JSON.stringify(payload) });
    showMessage("bookingMessage", "Booking updated successfully!", "success");
    closeModal("editModal");
    loadBookings();
    populateGuestAndRoomSelects();
  } catch (e) {
    showMessage("bookingMessage", `Error: ${e.message}`, "error");
  }
});

async function cancelBooking(id) {
  if (!confirm("Cancel this booking? The room will become available again.")) return;
  try {
    await apiRequest(`/bookings/${id}`, { method: "DELETE" });
    showMessage("bookingMessage", "Booking cancelled successfully!", "success");
    loadBookings();
    populateGuestAndRoomSelects();
  } catch (e) {
    showMessage("bookingMessage", `Error: ${e.message}`, "error");
  }
}

populateGuestAndRoomSelects();
loadBookings();
