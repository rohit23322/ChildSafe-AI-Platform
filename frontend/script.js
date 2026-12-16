
// ======================================
// CHILDSAFE API CONFIGURATION
// ======================================

const API_URL = "http://127.0.0.1:8000";


// ======================================
// 1. COMMON FUNCTIONS
// ======================================

function getToken() {
    return localStorage.getItem("access_token") ||
           sessionStorage.getItem("access_token");
}

function logout() {
    localStorage.removeItem("access_token");
    sessionStorage.removeItem("access_token");

    localStorage.removeItem("user");
    sessionStorage.removeItem("user");

    window.location.href = "login.html";
}

async function apiRequest(endpoint, options = {}) {

    const token = getToken();

    if (!token) {
        window.location.href = "login.html";
        throw new Error("Please login first.");
    }

    const headers = {
        ...(options.headers || {}),
        Authorization: `Bearer ${token}`
    };

    if (
        options.body &&
        !(options.body instanceof FormData) &&
        !headers["Content-Type"]
    ) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(API_URL + endpoint, {
        ...options,
        headers
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {

        if (response.status === 401) {
            logout();
        }

        throw new Error(
            typeof data.detail === "string"
                ? data.detail
                : JSON.stringify(data.detail || "API request failed.")
        );
    }

    return data;
}


function showMessage(elementId, message, color = "red") {

    const element = document.getElementById(elementId);

    if (element) {
        element.textContent = message;
        element.style.color = color;
    }
}


function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}


// ======================================
// 2. USER REGISTRATION
// ======================================

const registerForm = document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const fullName =
            document.getElementById("full_name").value.trim();

        const email =
            document.getElementById("reg_email").value.trim();

        const password =
            document.getElementById("reg_password").value;

        const message =
            document.getElementById("registerMessage");

        const registerButton =
            document.getElementById("registerButton");

        if (!fullName || !email || !password) {

            message.style.color = "red";
            message.textContent = "Please fill all fields.";

            return;
        }

        const registerData = {
            full_name: fullName,
            email: email,
            password: password
        };

        try {

            message.style.color = "#0284c7";
            message.textContent = "Creating your account...";

            registerButton.disabled = true;
            registerButton.textContent = "Please wait...";

            const response = await fetch(`${API_URL}/auth/register`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(registerData)

            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok) {

                const errorMessage = Array.isArray(data.detail)
                    ? data.detail.map(error => error.msg).join(", ")
                    : data.detail || "Registration failed.";

                throw new Error(errorMessage);
            }

            message.style.color = "green";

            message.textContent =
                "Account created successfully! Redirecting to login...";

            registerForm.reset();

            setTimeout(() => {
                window.location.href = "login.html";
            }, 1500);

        } catch (error) {

            message.style.color = "red";
            message.textContent = error.message;

        } finally {

            registerButton.disabled = false;
            registerButton.textContent = "Create Account";

        }

    });

}


// ======================================
// 3. USER DASHBOARD
// ======================================

async function loadDashboard() {

    const dashboardExists =
        document.getElementById("totalReports") ||
        document.getElementById("totalMissing") ||
        document.getElementById("totalFound") ||
        document.getElementById("recentReports");

    if (!dashboardExists) return;

    try {

        const data = await apiRequest("/dashboard/summary");

        const stats = data.statistics || {};

        const totalReports = document.getElementById("totalReports");
        const totalMissing = document.getElementById("totalMissing");
        const totalFound = document.getElementById("totalFound");
        const totalBoys = document.getElementById("totalBoys");
        const totalGirls = document.getElementById("totalGirls");

        if (totalReports) totalReports.textContent = stats.total_reports ?? 0;
        if (totalMissing) totalMissing.textContent = stats.total_missing ?? 0;
        if (totalFound) totalFound.textContent = stats.total_found ?? 0;
        if (totalBoys) totalBoys.textContent = stats.total_boys ?? 0;
        if (totalGirls) totalGirls.textContent = stats.total_girls ?? 0;

        const recentReports = document.getElementById("recentReports");

        if (recentReports) {

            recentReports.innerHTML = "";

            const reports = data.recent_reports || [];

            if (reports.length === 0) {

                recentReports.innerHTML = `
                    <tr>
                        <td colspan="6">No recent reports found.</td>
                    </tr>
                `;

            } else {

                reports.forEach(child => {

                    const row = document.createElement("tr");

                    const status = String(child.status || "Missing").toLowerCase();

                    row.innerHTML = `
                        <td>${escapeHTML(child.child_name)}</td>
                        <td>${escapeHTML(child.age)}</td>
                        <td>${escapeHTML(child.gender)}</td>
                        <td>${escapeHTML(child.last_seen_location)}</td>
                        <td>
                            <span class="status-badge ${status === "found" ? "found" : "missing"}">
                                ${escapeHTML(child.status || "Missing")}
                            </span>
                        </td>
                        <td>
                            <a href="child-details.html?id=${encodeURIComponent(child.id)}">
                                View Details
                            </a>
                            <button type="button" onclick="openAIMatching(${Number(child.id)})">
                                AI Match
                            </button>
                        </td>
                    `;

                    recentReports.appendChild(row);

                });

            }

        }

    } catch (error) {

        console.error("Dashboard error:", error);
        showMessage("dashboardMessage", error.message);

    }
}


// ======================================
// 4. REPORT MISSING CHILD
// ======================================

const reportForm = document.getElementById("reportForm");

if (reportForm) {

    reportForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const reportButton = reportForm.querySelector(
            'button[type="submit"]'
        );

        if (reportButton) reportButton.disabled = true;

        try {

            const childData = {

                child_name: document.getElementById("child_name").value.trim(),

                age: Number(document.getElementById("age").value),

                gender: document.getElementById("gender").value,

                height_cm: document.getElementById("height_cm").value
                    ? Number(document.getElementById("height_cm").value)
                    : null,

                last_seen_location: document.getElementById(
                    "last_seen_location"
                ).value.trim(),

                missing_date: document.getElementById("missing_date").value,

                description: document.getElementById("description").value.trim()

            };

            const imageInput = document.getElementById("image");
            const imageFile = imageInput?.files[0];

            const child = await apiRequest("/children/", {

                method: "POST",

                body: JSON.stringify(childData)

            });

            if (imageFile) {

                const imageData = new FormData();
                imageData.append("file", imageFile);

                await apiRequest(`/images/upload/${child.id}`, {

                    method: "POST",

                    body: imageData

                });

            }

            showMessage(
                "reportMessage",
                "Child report submitted successfully!",
                "green"
            );

            reportForm.reset();

        } catch (error) {

            showMessage("reportMessage", error.message);

        } finally {

            if (reportButton) reportButton.disabled = false;

        }

    });

}


// ======================================
// 5. SEARCH CHILDREN
// ======================================

const searchForm = document.getElementById("searchForm");

if (searchForm) {

    searchForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const searchInput =
            document.getElementById("searchName") ||
            document.getElementById("name");

        const name = searchInput?.value.trim();

        if (!name || name.length < 2) {

            showMessage("searchMessage", "Enter at least 2 characters.");

            return;
        }

        try {

            showMessage("searchMessage", "Searching...", "blue");

            const data = await apiRequest(
                `/children/search?name=${encodeURIComponent(name)}`
            );

            const results = document.getElementById("searchResults");

            if (!results) return;

            results.innerHTML = "";

            if (!Array.isArray(data) || data.length === 0) {

                results.innerHTML = "<p>No children found.</p>";

                return;
            }

            data.forEach(child => {

                const card = document.createElement("div");

                card.className = "report-card";

                card.innerHTML = `
                    <h3>${escapeHTML(child.child_name)}</h3>
                    <p>Report ID: #${escapeHTML(child.id)}</p>
                    <p>Age: ${escapeHTML(child.age)}</p>
                    <p>Gender: ${escapeHTML(child.gender)}</p>
                    <p>Location: ${escapeHTML(child.last_seen_location)}</p>
                    <p>Status: ${escapeHTML(child.status || "Missing")}</p>

                    <a href="child-details.html?id=${encodeURIComponent(child.id)}">
                        View Details
                    </a>

                    <button type="button" onclick="openAIMatching(${Number(child.id)})">
                        AI Match
                    </button>
                `;

                results.appendChild(card);

            });

            showMessage(
                "searchMessage",
                `${data.length} results found.`,
                "green"
            );

        } catch (error) {

            showMessage("searchMessage", error.message);

        }

    });

}


// ======================================
// 6. MY CHILD REPORTS
// ======================================

async function loadMyReports() {

    const table = document.getElementById("myReportsTable");

    if (!table) return;

    table.innerHTML = `
        <tr>
            <td colspan="7">Loading reports...</td>
        </tr>
    `;

    try {

        const children = await apiRequest("/children/my-reports");

        table.innerHTML = "";

        if (!Array.isArray(children) || children.length === 0) {

            table.innerHTML = `
                <tr>
                    <td colspan="7">No reports found.</td>
                </tr>
            `;

            return;
        }

        children.forEach(child => {

            const status = String(child.status || "Missing").toLowerCase();

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${escapeHTML(child.id)}</td>
                <td>${escapeHTML(child.child_name)}</td>
                <td>${escapeHTML(child.age)}</td>
                <td>${escapeHTML(child.gender)}</td>
                <td>${escapeHTML(child.last_seen_location)}</td>
                <td>
                    <span class="status-badge ${status === "found" ? "found" : "missing"}">
                        ${escapeHTML(child.status || "Missing")}
                    </span>
                </td>
                <td></td>
            `;

            const actionCell = row.lastElementChild;

            const viewButton = document.createElement("button");

            viewButton.textContent = "View";
            viewButton.type = "button";

            viewButton.addEventListener("click", () => {
                window.location.href = `child-details.html?id=${encodeURIComponent(child.id)}`;
            });

            actionCell.appendChild(viewButton);


            const editButton = document.createElement("button");

            editButton.textContent = "Edit";
            editButton.type = "button";

            editButton.addEventListener("click", () => {
                window.location.href = `edit-child.html?id=${encodeURIComponent(child.id)}`;
            });

            actionCell.appendChild(editButton);


            const aiButton = document.createElement("button");

            aiButton.textContent = "AI Match";
            aiButton.type = "button";

            aiButton.addEventListener("click", () => {
                openAIMatching(child.id);
            });

            actionCell.appendChild(aiButton);


            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";
            deleteButton.type = "button";

            deleteButton.addEventListener("click", async () => {

                if (!confirm("Are you sure you want to delete this report?")) {
                    return;
                }

                try {

                    await apiRequest(`/children/${child.id}`, {
                        method: "DELETE"
                    });

                    alert("Report deleted successfully!");

                    await loadMyReports();

                } catch (error) {

                    alert(error.message);

                }

            });

            actionCell.appendChild(deleteButton);


            const statusButton = document.createElement("button");

            statusButton.type = "button";

            statusButton.textContent =
                status === "found" ? "Reopen" : "Mark as Found";

            statusButton.addEventListener("click", async () => {

                const action = status === "found" ? "reopen" : "found";

                const newStatus = action === "found" ? "Found" : "Missing";

                if (!confirm(`Change this report status to ${newStatus}?`)) {
                    return;
                }

                statusButton.disabled = true;

                try {

                    const result = await apiRequest(
                        `/children/${child.id}/${action}`,
                        { method: "PUT" }
                    );

                    alert(result.message || "Status updated successfully!");

                    await loadMyReports();

                } catch (error) {

                    alert(error.message);

                    statusButton.disabled = false;

                }

            });

            actionCell.appendChild(statusButton);

            table.appendChild(row);

        });

        showMessage(
            "myReportsMessage",
            `${children.length} reports found.`,
            "green"
        );

    } catch (error) {

        table.innerHTML = `
            <tr>
                <td colspan="7">${escapeHTML(error.message)}</td>
            </tr>
        `;

    }

}


// ======================================
// 7. USER PROFILE
// ======================================

async function loadProfile() {

    const profileForm = document.getElementById("profileForm");

    if (!profileForm) return;

    try {

        const profile = await apiRequest("/profile/me");

        ["full_name", "email", "phone", "address"].forEach(field => {

            const input = document.getElementById(field);

            if (input && profile[field] !== undefined) {
                input.value = profile[field] ?? "";
            }

        });

    } catch (error) {

        showMessage("profileMessage", error.message);

    }

}


// UPDATE PROFILE

const profileUpdateForm = document.getElementById("profileForm");

if (profileUpdateForm) {

    profileUpdateForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const profileData = {};

        ["full_name", "phone", "address"].forEach(field => {

            const input = document.getElementById(field);

            if (input) {
                profileData[field] = input.value.trim();
            }

        });

        try {

            await apiRequest("/profile/me", {

                method: "PUT",

                body: JSON.stringify(profileData)

            });

            showMessage(
                "profileMessage",
                "Profile updated successfully!",
                "green"
            );

        } catch (error) {

            showMessage("profileMessage", error.message);

        }

    });

}


// ======================================
// 8. CHILD DETAILS
// ======================================

async function loadChildDetails() {

    const detailsContainer = document.getElementById("childDetails");

    if (!detailsContainer) return;

    const params = new URLSearchParams(window.location.search);

    const childId = params.get("id");

    if (!childId || !/^\d+$/.test(childId)) {

        detailsContainer.textContent = "Valid Child ID not found.";

        return;
    }

    try {

        const child = await apiRequest(`/children/${childId}`);

        detailsContainer.innerHTML = `
            <h2>${escapeHTML(child.child_name)}</h2>
            <p><strong>Report ID:</strong> #${escapeHTML(child.id)}</p>
            <p><strong>Age:</strong> ${escapeHTML(child.age)}</p>
            <p><strong>Gender:</strong> ${escapeHTML(child.gender)}</p>
            <p><strong>Height:</strong> ${escapeHTML(child.height_cm ?? "N/A")} cm</p>
            <p><strong>Last Seen:</strong> ${escapeHTML(child.last_seen_location)}</p>
            <p><strong>Missing Date:</strong> ${escapeHTML(child.missing_date)}</p>
            <p><strong>Description:</strong> ${escapeHTML(child.description || "N/A")}</p>
            <p><strong>Status:</strong> ${escapeHTML(child.status || "Missing")}</p>

            <button type="button" onclick="openAIMatching(${Number(child.id)})">
                Find AI Matches
            </button>
        `;

        const imageElement = document.getElementById("childImage");

        if (imageElement && child.image_path) {

            try {

                const response = await fetch(`${API_URL}/images/${childId}`, {

                    headers: {
                        Authorization: `Bearer ${getToken()}`
                    }

                });

                if (!response.ok) {
                    throw new Error("Unable to load child image.");
                }

                const blob = await response.blob();

                if (!blob.type.startsWith("image/")) {
                    throw new Error("Invalid image response.");
                }

                imageElement.src = URL.createObjectURL(blob);

                imageElement.style.display = "block";

            } catch (error) {

                showMessage("imageMessage", error.message);

            }

        } else {

            showMessage(
                "imageMessage",
                "No photo uploaded or image not found."
            );

        }

    } catch (error) {

        detailsContainer.textContent = error.message;

    }

}


// ======================================
// 9. EDIT CHILD REPORT
// ======================================

async function loadEditChild() {

    const editForm = document.getElementById("editChildForm");

    if (!editForm) return;

    const params = new URLSearchParams(window.location.search);

    const childId = params.get("id");

    if (!childId || !/^\d+$/.test(childId)) {

        showMessage("editMessage", "Valid Child ID not found.");

        return;
    }

    try {

        const child = await apiRequest(`/children/${childId}`);

        [
            "child_name",
            "age",
            "gender",
            "height_cm",
            "last_seen_location",
            "missing_date",
            "description"
        ].forEach(field => {

            const input = document.getElementById(field);

            if (input) {
                input.value = child[field] ?? "";
            }

        });

        editForm.addEventListener("submit", async function(event) {

            event.preventDefault();

            const childData = {

                child_name: document.getElementById("child_name").value.trim(),

                age: Number(document.getElementById("age").value),

                gender: document.getElementById("gender").value,

                height_cm: document.getElementById("height_cm").value
                    ? Number(document.getElementById("height_cm").value)
                    : null,

                last_seen_location: document.getElementById(
                    "last_seen_location"
                ).value.trim(),

                missing_date: document.getElementById("missing_date").value,

                description: document.getElementById("description").value.trim()

            };

            try {

                await apiRequest(`/children/${childId}`, {

                    method: "PUT",

                    body: JSON.stringify(childData)

                });

                showMessage(
                    "editMessage",
                    "Child report updated successfully!",
                    "green"
                );

            } catch (error) {

                showMessage("editMessage", error.message);

            }

        });

    } catch (error) {

        showMessage("editMessage", error.message);

    }

}


// ======================================
// 10. OPEN AI MATCHING PAGE
// ======================================

function openAIMatching(childId) {

    const validId = Number(childId);

    if (!Number.isInteger(validId) || validId <= 0) {

        alert("Invalid child report ID. Please select a valid report.");

        console.error("Invalid AI Matching ID:", childId);

        return;
    }

    window.location.href = `ai-matches.html?id=${validId}`;

}


// ======================================
// 11. AI MATCHING RESULTS
// ======================================

async function loadAIMatches() {

    const resultsContainer = document.getElementById("aiMatchResults");

    if (!resultsContainer) return;

    const params = new URLSearchParams(window.location.search);

    const childId = params.get("id");

    if (!childId || !/^\d+$/.test(childId)) {

        resultsContainer.innerHTML = `
            <p style="color:red;">
                Report ID is missing. Please select a valid child report.
            </p>
        `;

        console.error("AI Matching: Invalid child ID:", childId);

        return;
    }

    try {

        resultsContainer.innerHTML = `
            <p>Searching for potential child matches...</p>
        `;

        const data = await apiRequest(
            `/children/ai-matches/${childId}`
        );

        resultsContainer.innerHTML = "";

        if (!Array.isArray(data.matches) || data.matches.length === 0) {

            resultsContainer.innerHTML = `
                <div class="match-card">
                    <h3>No Potential Matches Found</h3>
                    <p>No matching reports are currently available.</p>
                </div>
            `;

            return;
        }

        let html = `
            <h2>Potential Match Results</h2>

            <p>
                <strong>${escapeHTML(data.total_matches ?? data.matches.length)}</strong>
                Matches
            </p>

            <p>
                Source Report ID:
                <strong>#${escapeHTML(data.child_id)}</strong>
            </p>
        `;

        data.matches.forEach(match => {

            const reportId = match.report_id ?? match.id;

            const score =
                match.similarity_score ??
                match.match_percentage ??
                0;

            const reasons = Array.isArray(match.match_reasons)
                ? match.match_reasons
                : [];

            html += `
                <div class="match-card">

                    <h3>
                        Potential ${escapeHTML(match.report_type || "Found")} Report
                    </h3>

                    <p>
                        Report ID:
                        <strong>#${escapeHTML(reportId ?? "N/A")}</strong>
                    </p>

                    <p>
                        Child Name:
                        <strong>${escapeHTML(match.child_name || "N/A")}</strong>
                    </p>

                    <p>
                        Similarity Score:
                        <strong>${escapeHTML(score)}%</strong>
                    </p>

                    <p>
                        Age: ${escapeHTML(match.age ?? "N/A")}
                    </p>

                    <p>
                        Gender: ${escapeHTML(match.gender || "N/A")}
                    </p>

                    <p>
                        Location: ${escapeHTML(match.last_seen_location || "N/A")}
                    </p>

                    <p>
                        Status: ${escapeHTML(match.status || "N/A")}
                    </p>

                    <p>
                        Description: ${escapeHTML(match.description || "N/A")}
                    </p>

                    <h4>Matching Reasons</h4>

                    <ul>
                        ${
                            reasons.length > 0
                                ? reasons.map(reason =>
                                    `<li>${escapeHTML(reason)}</li>`
                                ).join("")
                                : "<li>No matching reasons available.</li>"
                        }
                    </ul>

                    ${
                        Number.isInteger(Number(reportId)) && Number(reportId) > 0
                            ? `
                                <button
                                    type="button"
                                    onclick="window.location.href='child-details.html?id=${encodeURIComponent(reportId)}'">
                                    View Matched Report
                                </button>
                            `
                            : ""
                    }

                </div>
            `;

        });

        resultsContainer.innerHTML = html;

    } catch (error) {

        console.error("AI Matching Error:", error);

        resultsContainer.innerHTML = `
            <div class="match-card">
                <h3>Unable to Load AI Matches</h3>
                <p>${escapeHTML(error.message)}</p>
            </div>
        `;

    }

}


// ======================================
// 12. LOGOUT BUTTONS
// ======================================

document.querySelectorAll("#logoutBtn, .logoutBtn").forEach(button => {

    button.addEventListener("click", function(event) {

        event.preventDefault();

        logout();

    });

});


// ======================================
// 13. START PAGE FUNCTIONS
// ======================================

loadDashboard();

loadMyReports();

loadProfile();

loadChildDetails();

loadEditChild();

loadAIMatches();
