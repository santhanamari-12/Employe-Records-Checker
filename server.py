
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json
import mysql.connector
from urllib.parse import urlparse, parse_qs

BASE_DIR = Path(__file__).resolve().parent

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "employee_db"
}


def connect_db():
    return mysql.connector.connect(**DB_CONFIG)


class EmployeeHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header(
            "Access-Control-Allow-Methods",
            "GET, POST, PUT, DELETE, OPTIONS"
        )
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    # Send HTML, CSS or JavaScript files
    def send_file(self, file_path, content_type):
        if not file_path.is_file():
            self.send_json({"message": "File not found"}, 404)
            return

        content = file_path.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self):
        self.send_json({})

    # GET: Load website and employee records
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        # Homepage
        if parsed.path == "/":
            self.send_file(
                BASE_DIR / "index.html",
                "text/html; charset=utf-8"
            )
            return

        # CSS and JavaScript files
        static_files = {
            "/style.css": (
                "style.css",
                "text/css; charset=utf-8"
            ),
            "/script.js": (
                "script.js",
                "application/javascript; charset=utf-8"
            )
        }

        if parsed.path in static_files:
            filename, content_type = static_files[parsed.path]
            self.send_file(BASE_DIR / filename, content_type)
            return

        # Employee records
        if parsed.path != "/employees":
            self.send_json({"message": "Not found"}, 404)
            return

        try:
            db = connect_db()
            cursor = db.cursor(dictionary=True)

            search = params.get("search", [""])[0]

            cursor.execute(
                """SELECT * FROM employees
                WHERE name LIKE %s
                OR CAST(id AS CHAR) LIKE %s
                ORDER BY id DESC""",
                (f"%{search}%", f"%{search}%")
            )

            result = cursor.fetchall()
            self.send_json(result)

            cursor.close()
            db.close()

        except Exception as e:
            self.send_json({"error": str(e)}, 500)

    # POST: Add employee
    def do_POST(self):
        try:
            data = json.loads(
                self.rfile.read(
                    int(self.headers["Content-Length"])
                )
            )

            db = connect_db()
            cursor = db.cursor()

            cursor.execute(
                """INSERT INTO employees
                (name, email, phone, department, designation, status)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (
                    data["name"],
                    data["email"],
                    data.get("phone", ""),
                    data.get("department", ""),
                    data.get("designation", ""),
                    data.get("status", "Active")
                )
            )

            db.commit()
            self.send_json(
                {"message": "Employee added successfully"}
            )

            cursor.close()
            db.close()

        except Exception as e:
            self.send_json({"error": str(e)}, 400)

    # PUT: Update employee
    def do_PUT(self):
        try:
            data = json.loads(
                self.rfile.read(
                    int(self.headers["Content-Length"])
                )
            )

            db = connect_db()
            cursor = db.cursor()

            cursor.execute(
                """UPDATE employees SET name=%s, email=%s,
                phone=%s, department=%s, designation=%s,
                status=%s WHERE id=%s""",
                (
                    data["name"],
                    data["email"],
                    data.get("phone", ""),
                    data.get("department", ""),
                    data.get("designation", ""),
                    data.get("status", "Active"),
                    data["id"]
                )
            )

            db.commit()
            self.send_json(
                {"message": "Employee updated successfully"}
            )

            cursor.close()
            db.close()

        except Exception as e:
            self.send_json({"error": str(e)}, 400)

    # DELETE: Remove employee
    def do_DELETE(self):
        try:
            data = json.loads(
                self.rfile.read(
                    int(self.headers["Content-Length"])
                )
            )

            db = connect_db()
            cursor = db.cursor()

            cursor.execute(
                "DELETE FROM employees WHERE id=%s",
                (data["id"],)
            )

            db.commit()
            self.send_json(
                {"message": "Employee deleted successfully"}
            )

            cursor.close()
            db.close()

        except Exception as e:
            self.send_json({"error": str(e)}, 400)


# Start server
server = HTTPServer(
    ("localhost", 8000),
    EmployeeHandler
)

print("Server running at http://localhost:8000")
server.serve_forever()
