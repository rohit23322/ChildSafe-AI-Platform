
const API_URL = "http://127.0.0.1:8000";

// Get login token
function getToken() {
    return localStorage.getItem("access_token") ||
           sessionStorage.getItem("access_token");
}

// Common API request
async function apiRequest(endpoint, options = {}) {
    const token = getToken();

    if (!token) {
        window.location.href = "login.html";
        throw new Error("Please login first.");
    }

    const response = await fetch(API_URL + endpoint, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {}),
            Authorization: `Bearer ${token}`
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || `Request failed: ${response.status}`);
    }

    return data;
}

// Logout
document.getElementById("logoutBtn")?.addEventListener("click", function () {
    localStorage.removeItem("access_token");
    sessionStorage.removeItem("access_token");
    localStorage.removeItem("user");
    sessionStorage.removeItem("user");
    window.location.href = "login.html";
});

// Get children from either a direct list or an object
function extractChildren(data) {
    if (Array.isArray(data)) return data;
    if (Array.isArray(data.children)) return data.children;
    if (Array.isArray(data.reports)) return data.reports;
    return [];
}

// Load all children
async function loadChildren() {
    const table = document.getElementById("childrenTable");
    const message = document.getElementById("message");

    table.innerHTML = "<tr><td colspan='9'>Loading reports...</td></tr>";
    message.textContent = "";

    try {
        const data = await apiRequest("/children/admin/all");
        const children = extractChildren(data);

        displayChildren(children);

        message.textContent = `Total reports: ${children.length}`;
    } catch (error) {
        table.innerHTML = `
            <tr><td colspan="9">${escapeHTML(error.message)}</td></tr>
        `;
        message.textContent = error.message;
    }
}

// Display children
function displayChildren(children) {
    const table = document.getElementById("childrenTable");

    table.innerHTML = "";

    if (!children.length) {
        table.innerHTML = `
            <tr><td colspan="9">No child reports found.</td></tr>
        `;
        return;
    }

    children.forEach(child => {
        const status = String(child.status || "Missing").toLowerCase();
        const isFound = status === "found";

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${escapeHTML(child.id)}</td>
            <td>${escapeHTML(child.child_name)}</td>
            <td>${escapeHTML(child.age)}</td>
            <td>${escapeHTML(child.gender)}</td>
            <td>${escapeHTML(child.last_seen_location)}</td>
            <td>${escapeHTML(child.missing_date || "N/A")}</td>
            <td>
                <span class="status-badge ${isFound ? "found" : "missing"}">
                    ${isFound ? "Found" : "Missing"}
                </span>
            </td>
            <td>${escapeHTML(child.reported_by)}</td>
            <td>
                <button class="action-button view-button"
                    onclick="viewChild(${Number(child.id)})">
                    View
                </button>

                <button class="action-button ${isFound ? "reopen-button" : "found-button"}"
                    onclick="updateStatus(${Number(child.id)}, '${isFound ? "reopen" : "found"}')">
                    ${isFound ? "Reopen" : "Mark Found"}
                </button>
            </td>
        `;

        table.appendChild(row);
    });
}

// Escape text before displaying it
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

// View child details
function viewChild(childId) {
    window.location.href = `child-details.html?id=${childId}`;
}

// Update child status
async function updateStatus(childId, action) {
    const newStatus = action === "found" ? "Found" : "Missing";

    if (!confirm(`Change this report status to ${newStatus}?`)) {
        return;
    }

    try {
        await apiRequest(`/children/${childId}/${action}`, {
            method: "PUT"
        });

        alert(`Report status updated to ${newStatus}.`);

        await loadChildren();

    } catch (error) {
        alert(error.message);
    }
}

// Search children by name
async function searchChildren() {
    const searchValue = document.getElementById("searchInput")
        .value.trim().toLowerCase();

    try {
        const data = await apiRequest("/children/admin/all");
        const children = extractChildren(data);

        const filteredChildren = children.filter(child =>
            String(child.child_name || "")
                .toLowerCase()
                .includes(searchValue)
        );

        displayChildren(filteredChildren);

        document.getElementById("message").textContent =
            `Found ${filteredChildren.length} matching reports.`;

    } catch (error) {
        document.getElementById("message").textContent = error.message;
    }
}

// Search button
document.getElementById("searchBtn")?.addEventListener("click", searchChildren);

// Search on Enter
document.getElementById("searchInput")?.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        searchChildren();
    }
});

// Reset search
document.getElementById("resetBtn")?.addEventListener("click", function() {
    document.getElementById("searchInput").value = "";
    loadChildren();
});

// Start
loadChildren();
