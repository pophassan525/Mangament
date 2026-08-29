"""
Flask REST API for the Employee Management System.
Same operations as the original console menu (add / list / delete by age / update salary),
plus a couple of extras (single delete, full edit, stats) to power the web UI.
"""

from flask import Flask, jsonify, request, render_template
from models import EmployeeManager

app = Flask(__name__)
manager = EmployeeManager()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/employees", methods=["GET"])
def get_employees():
    employees = manager.list_employees()
    return jsonify([e.to_dict() for e in employees])


@app.route("/api/employees", methods=["POST"])
def add_employee():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    age = data.get("age")
    salary = data.get("salary")
    department = (data.get("department") or "General").strip()

    if not name or age is None or salary is None:
        return jsonify({"error": "Name, age and salary are required."}), 400
    try:
        age = int(age)
        salary = int(salary)
    except (TypeError, ValueError):
        return jsonify({"error": "Age and salary must be numbers."}), 400
    if age <= 0 or salary < 0:
        return jsonify({"error": "Age must be positive and salary can't be negative."}), 400

    new_id = manager.add_employee(name, age, salary, department)
    return jsonify({"id": new_id}), 201


@app.route("/api/employees/<int:emp_id>", methods=["PUT"])
def update_employee(emp_id):
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    age = data.get("age")
    salary = data.get("salary")
    department = (data.get("department") or "General").strip()

    if not name or age is None or salary is None:
        return jsonify({"error": "Name, age and salary are required."}), 400

    updated = manager.update_employee(emp_id, name, int(age), int(salary), department)
    if not updated:
        return jsonify({"error": "Employee not found."}), 404
    return jsonify({"ok": True})


@app.route("/api/employees/<int:emp_id>", methods=["DELETE"])
def delete_employee(emp_id):
    deleted = manager.delete_employee_by_id(emp_id)
    if not deleted:
        return jsonify({"error": "Employee not found."}), 404
    return jsonify({"ok": True})


@app.route("/api/employees/delete-by-age", methods=["POST"])
def delete_by_age():
    data = request.get_json(force=True)
    age_from = int(data.get("age_from"))
    age_to = int(data.get("age_to"))
    deleted = manager.delete_employee_with_age(age_from, age_to)
    return jsonify({"deleted": deleted})


@app.route("/api/employees/update-salary", methods=["POST"])
def update_salary():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    salary = data.get("salary")
    if not name or salary is None:
        return jsonify({"error": "Name and salary are required."}), 400
    updated = manager.update_salary_by_name(name, int(salary))
    if not updated:
        return jsonify({"error": "Employee not found."}), 404
    return jsonify({"ok": True})


@app.route("/api/stats", methods=["GET"])
def stats():
    return jsonify(manager.stats())


if __name__ == "__main__":
    app.run(debug=True, port=5000)
