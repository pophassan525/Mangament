"""
Employee model + database access layer (SQLite).
Keeps the same concepts as the original console app (Employee / EmployeeManager)
but backed by a real database instead of an in-memory list, so data survives
a restart and can be shared by the web frontend.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "employees.db"


class Employee:
    """Just holds employee data + a couple of convenience helpers."""

    def __init__(self, id, name, age, salary, department="General"):
        self.id = id
        self.name = name
        self.age = age
        self.salary = salary
        self.department = department

    def __str__(self):
        return f'Employee (Name = "{self.name}", Age = {self.age}, Salary = {self.salary})'

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "salary": self.salary,
            "department": self.department,
        }


class EmployeeManager:
    """Same responsibilities as the original class: add / list / delete / update,
    plus search — now persisted in SQLite instead of a python list."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    salary INTEGER NOT NULL,
                    department TEXT DEFAULT 'General'
                )
                """
            )
            conn.commit()

    # ---- add ----
    def add_employee(self, name, age, salary, department="General"):
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO employees (name, age, salary, department) VALUES (?, ?, ?, ?)",
                (name, age, salary, department),
            )
            conn.commit()
            return cur.lastrowid

    # ---- list ----
    def list_employees(self):
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM employees ORDER BY id").fetchall()
            return [Employee(**dict(r)) for r in rows]

    # ---- delete by age range (kept from the original idea) ----
    def delete_employee_with_age(self, age_from, age_to):
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM employees WHERE age BETWEEN ? AND ?", (age_from, age_to)
            )
            conn.commit()
            return cur.rowcount

    # ---- delete single ----
    def delete_employee_by_id(self, emp_id):
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
            conn.commit()
            return cur.rowcount

    # ---- search ----
    def search_employee_by_name(self, name):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM employees WHERE name = ?", (name,)
            ).fetchone()
            return Employee(**dict(row)) if row else None

    # ---- update salary ----
    def update_salary_by_name(self, name, salary):
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE employees SET salary = ? WHERE name = ?", (salary, name)
            )
            conn.commit()
            return cur.rowcount

    # ---- update full record (extra, for the "edit" button in the UI) ----
    def update_employee(self, emp_id, name, age, salary, department):
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE employees SET name=?, age=?, salary=?, department=? WHERE id=?",
                (name, age, salary, department, emp_id),
            )
            conn.commit()
            return cur.rowcount

    # ---- stats for the dashboard ----
    def stats(self):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(salary),0) AS total, "
                "COALESCE(AVG(age),0) AS avg_age, COALESCE(AVG(salary),0) AS avg_salary "
                "FROM employees"
            ).fetchone()
            return dict(row)
