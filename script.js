
const API_URL = "http://localhost:8000";

const employeeForm = document.getElementById("employeeForm");
const employeeTable = document.getElementById("employeeTable");
const searchInput = document.getElementById("searchInput");

let employees = [];

async function loadEmployees(search = "") {
    try {
        const response = await fetch(
            `${API_URL}/employees?search=${encodeURIComponent(search)}`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load records");
        }

        employees = data;
        displayEmployees(data);

    } catch (error) {
        employeeTable.innerHTML =
            `<tr><td colspan="8">${error.message}</td></tr>`;
    }
}

// Display employee records
function displayEmployees(data) {
    employeeTable.innerHTML = "";

    if (data.length === 0) {
        employeeTable.innerHTML =
            '<tr><td colspan="8">No employee records found</td></tr>';
        return;
    }

    data.forEach(employee => {
        const row = document.createElement("tr");

        const values = [
            employee.id,
            employee.name,
            employee.email,
            employee.phone || "",
            employee.department || "",
            employee.designation || "",
            employee.status || "Active"
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        const actionCell = document.createElement("td");

        const editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.className = "action-btn";
        editButton.addEventListener("click", () => editEmployee(employee.id));

        const deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.className = "action-btn delete-btn";
        deleteButton.addEventListener("click", () => deleteEmployee(employee.id));

        actionCell.append(editButton, deleteButton);
        row.appendChild(actionCell);

        employeeTable.appendChild(row);
    });
}

// Add or update employee
employeeForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const id = document.getElementById("employeeId").value;

    const employee = {
        name: document.getElementById("name").value.trim(),
        email: document.getElementById("email").value.trim(),
        phone: document.getElementById("phone").value.trim(),
        department: document.getElementById("department").value.trim(),
        designation: document.getElementById("designation").value.trim(),
        status: document.getElementById("status").value
    };

    if (!employee.name || !employee.email) {
        alert("Please enter employee name and email");
        return;
    }

    if (id) {
        employee.id = Number(id);
    }

    try {
        const response = await fetch(`${API_URL}/employees`, {
            method: id ? "PUT" : "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(employee)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Operation failed");
        }

        alert(result.message);
        resetForm();
        loadEmployees();

    } catch (error) {
        alert(error.message);
    }
});

function editEmployee(id) {
    const employee = employees.find(item => item.id === id);

    if (!employee) return;

    document.getElementById("employeeId").value = employee.id;
    document.getElementById("name").value = employee.name;
    document.getElementById("email").value = employee.email;
    document.getElementById("phone").value = employee.phone || "";
    document.getElementById("department").value = employee.department || "";
    document.getElementById("designation").value = employee.designation || "";
    document.getElementById("status").value = employee.status || "Active";

    document.getElementById("formTitle").textContent = "Update Employee";
    document.getElementById("submitBtn").textContent = "Update Employee";

    window.scrollTo({ top: 0, behavior: "smooth" });
}

async function deleteEmployee(id) {
    if (!confirm("Are you sure you want to delete this employee?")) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/employees`, {
            method: "DELETE",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ id })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Delete failed");
        }

        alert(result.message);
        loadEmployees();

    } catch (error) {
        alert(error.message);
    }
}

function resetForm() {
    employeeForm.reset();
    document.getElementById("employeeId").value = "";
    document.getElementById("formTitle").textContent = "Add Employee";
    document.getElementById("submitBtn").textContent = "Add Employee";
}


searchInput.addEventListener("input", function() {
    loadEmployees(this.value.trim());
});

document.getElementById("resetBtn").addEventListener("click", resetForm);

loadEmployees();
 