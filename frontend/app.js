const API = "http://127.0.0.1:8000";

// NAVIGATION
function showPage(page) {
    document.querySelectorAll(".page").forEach(section => {
        section.classList.add("hidden");
    });

    document.getElementById(page).classList.remove("hidden");

    if (page === "dashboard") loadDashboard();
    if (page === "books") loadBooks();
    if (page === "students") loadStudents();
    if (page === "issues") {
        loadIssues();
        loadBooksForIssue();
        loadStudentsForIssue();
    }
}


// DASHBOARD
async function loadDashboard() {
    const response = await fetch(`${API}/dashboard`);
    const data = await response.json();

    document.getElementById("total-books").textContent = data.total_books;
    document.getElementById("total-students").textContent = data.total_students;
    document.getElementById("issued-books").textContent = data.issued_books;
}


// BOOKS
async function loadBooks() {
    const response = await fetch(`${API}/books`);
    const books = await response.json();

    const table = document.getElementById("books-table");
    table.innerHTML = "";

    books.forEach(book => {
        table.innerHTML += `
            <tr>
                <td>${book.id}</td>
                <td>${book.title}</td>
                <td>${book.author}</td>
                <td>${book.category}</td>
                <td>${book.available_copies}/${book.total_copies}</td>
                <td>
                    <button onclick="editBook(${book.id})">Edit</button>
                    <button onclick="deleteBook(${book.id})">Delete</button>
                </td>
            </tr>
        `;
    });
}


document.getElementById("book-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const data = {
        title: document.getElementById("book-title").value,
        author: document.getElementById("book-author").value,
        category: document.getElementById("book-category").value,
        total_copies: Number(document.getElementById("book-copies").value)
    };

    const response = await fetch(`${API}/books`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        alert(result.detail || "Unable to add book");
        return;
    }

    alert("Book added successfully!");
    this.reset();
    loadBooks();
    loadDashboard();
});


async function deleteBook(id) {
    if (!confirm("Are you sure you want to delete this book?")) return;

    const response = await fetch(`${API}/books/${id}`, {
        method: "DELETE"
    });

    const result = await response.json();
    alert(result.message || result.detail);

    loadBooks();
    loadDashboard();
}


async function editBook(id) {
    const response = await fetch(`${API}/books`);
    const books = await response.json();

    const book = books.find(item => item.id === id);

    const title = prompt("Enter book title:", book.title);
    if (title === null) return;

    const author = prompt("Enter author:", book.author);
    if (author === null) return;

    const category = prompt("Enter category:", book.category);
    if (category === null) return;

    const copies = prompt("Enter total copies:", book.total_copies);
    if (copies === null) return;

    const data = {
        title: title,
        author: author,
        category: category,
        total_copies: Number(copies)
    };

    const updateResponse = await fetch(`${API}/books/${id}`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });

    const result = await updateResponse.json();

    alert(result.message || result.detail);
    loadBooks();
}


// STUDENTS
async function loadStudents() {
    const response = await fetch(`${API}/students`);
    const students = await response.json();

    const table = document.getElementById("students-table");
    table.innerHTML = "";

    students.forEach(student => {
        table.innerHTML += `
            <tr>
                <td>${student.id}</td>
                <td>${student.name}</td>
                <td>${student.email}</td>
                <td>${student.department}</td>
                <td>
                    <button onclick="editStudent(${student.id})">Edit</button>
                    <button onclick="deleteStudent(${student.id})">Delete</button>
                </td>
            </tr>
        `;
    });
}


document.getElementById("student-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const data = {
        name: document.getElementById("student-name").value,
        email: document.getElementById("student-email").value,
        department: document.getElementById("student-department").value
    };

    const response = await fetch(`${API}/students`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        alert(result.detail || "Unable to add student");
        return;
    }

    alert("Student added successfully!");
    this.reset();
    loadStudents();
    loadDashboard();
});


async function deleteStudent(id) {
    if (!confirm("Are you sure you want to delete this student?")) return;

    const response = await fetch(`${API}/students/${id}`, {
        method: "DELETE"
    });

    const result = await response.json();
    alert(result.message || result.detail);

    loadStudents();
    loadDashboard();
}


async function editStudent(id) {
    const response = await fetch(`${API}/students`);
    const students = await response.json();

    const student = students.find(item => item.id === id);

    const name = prompt("Enter student name:", student.name);
    if (name === null) return;

    const email = prompt("Enter email:", student.email);
    if (email === null) return;

    const department = prompt("Enter department:", student.department);
    if (department === null) return;

    const data = {
        name: name,
        email: email,
        department: department
    };

    const updateResponse = await fetch(`${API}/students/${id}`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });

    const result = await updateResponse.json();

    alert(result.message || result.detail);
    loadStudents();
}


// ISSUE BOOK
async function loadBooksForIssue() {
    const response = await fetch(`${API}/books`);
    const books = await response.json();

    const select = document.getElementById("issue-book");
    select.innerHTML = `<option value="">Select Book</option>`;

    books.filter(book => book.available_copies > 0).forEach(book => {
        select.innerHTML += `
            <option value="${book.id}">
                ${book.title} (${book.available_copies} available)
            </option>
        `;
    });
}


async function loadStudentsForIssue() {
    const response = await fetch(`${API}/students`);
    const students = await response.json();

    const select = document.getElementById("issue-student");
    select.innerHTML = `<option value="">Select Student</option>`;

    students.forEach(student => {
        select.innerHTML += `
            <option value="${student.id}">
                ${student.name}
            </option>
        `;
    });
}


document.getElementById("issue-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const data = {
        book_id: Number(document.getElementById("issue-book").value),
        student_id: Number(document.getElementById("issue-student").value),
        due_date: document.getElementById("due-date").value
    };

    const response = await fetch(`${API}/issues`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        alert(result.detail || "Unable to issue book");
        return;
    }

    alert("Book issued successfully!");
    this.reset();

    loadIssues();
    loadBooksForIssue();
    loadDashboard();
});


// VIEW ISSUE RECORDS
async function loadIssues() {
    const response = await fetch(`${API}/issues`);
    const issues = await response.json();

    const table = document.getElementById("issues-table");
    table.innerHTML = "";

    issues.forEach(issue => {
        table.innerHTML += `
            <tr>
                <td>${issue.id}</td>
                <td>${issue.book_title}</td>
                <td>${issue.student_name}</td>
                <td>${issue.due_date}</td>
                <td>${issue.status}</td>
                <td>
                    ${
                        issue.status === "Issued"
                        ? `<button onclick="returnBook(${issue.id})">Return</button>`
                        : "Completed"
                    }
                </td>
            </tr>
        `;
    });
}


// RETURN BOOK
async function returnBook(id) {
    if (!confirm("Confirm book return?")) return;

    const response = await fetch(`${API}/issues/${id}/return`, {
        method: "PUT"
    });

    const result = await response.json();

    alert(result.message || result.detail);

    loadIssues();
    loadBooksForIssue();
    loadDashboard();
}


// INITIAL LOAD
loadDashboard();