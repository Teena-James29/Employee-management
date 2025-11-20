import sqlite3
conn = sqlite3.connect("empnew.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS department (
    dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name TEXT NOT NULL
)
""")


c.execute("""
CREATE TABLE IF NOT EXISTS employee (
    emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_name TEXT NOT NULL,
    age INTEGER,
    salary REAL,
    dept_id INTEGER,
    username TEXT UNIQUE,
    FOREIGN KEY (dept_id) REFERENCES department(dept_id),
    FOREIGN KEY (username) REFERENCES users(username)
)
""")


c.execute("""
CREATE TABLE IF NOT EXISTS leave_applications (
    leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    reason TEXT,
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY (username) REFERENCES users(username)
)
""")


c.execute("SELECT * FROM users WHERE username='admin'")
if not c.fetchone():
    c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ('admin', '1234', 'admin'))
    conn.commit()



def login():
    print("Login Page")
    user = input("Username: ")
    pwd = input("Password: ")
    c.execute("SELECT username, role FROM users WHERE username=? AND password=?", (user, pwd))
    data = c.fetchone()
    if data:
        print(f"\nWelcome, {user}!\n")
        return data
    else:
        print("Invalid username or password!\n")
        return None


def add_department():
    name = input("Enter Department Name: ")
    c.execute("INSERT INTO department (dept_name) VALUES (?)", (name,))
    conn.commit()
    print("Department Added!\n")

def view_departments():
    c.execute("SELECT * FROM department")
    data = c.fetchall()
    if data:
        print("\nDepartments:")
        for d in data:
            print(d)
    else:
        print("No departments found.")
    print()

def add_employee():
    name = input("Enter Employee Name: ")
    age = int(input("Enter Age: "))
    salary = float(input("Enter Salary: "))
    dept_id = input("Enter Department ID (press Enter if none): ")

    username = name.lower()
    password = "emp123"

    c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, password, 'employee'))

    if dept_id == "":
        c.execute("INSERT INTO employee (emp_name, age, salary, username) VALUES (?, ?, ?, ?)",
                  (name, age, salary, username))
    else:
        c.execute("INSERT INTO employee (emp_name, age, salary, dept_id, username) VALUES (?, ?, ?, ?, ?)",
                  (name, age, salary, int(dept_id), username))
    conn.commit()
    print(f"Employee '{name}' added successfully! Default username: {username}, password: {password}\n")

def view_employees():
    c.execute("SELECT emp_id, emp_name, age, salary, dept_id, username FROM employee")
    data = c.fetchall()
    if data:
        print("\nEmployees:")
        for e in data:
            print(e)
    else:
        print("No employees found.")
    print()

def update_salary():
    emp_id = int(input("Enter Employee ID to update salary: "))
    new_salary = float(input("Enter new salary: "))
    c.execute("UPDATE employee SET salary=? WHERE emp_id=?", (new_salary, emp_id))
    conn.commit()
    print("Salary updated successfully!\n")

def delete_employee():
    emp_id = int(input("Enter Employee ID to delete: "))
    c.execute("SELECT username FROM employee WHERE emp_id=?", (emp_id,))
    data = c.fetchone()
    if data:
        username = data[0]
        c.execute("DELETE FROM employee WHERE emp_id=?", (emp_id,))
        c.execute("DELETE FROM users WHERE username=?", (username,))
        conn.commit()
        print(f"Employee '{username}' deleted successfully!\n")
    else:
        print("Employee not found.\n")

def view_leave_applications():
    c.execute("SELECT * FROM leave_applications")
    data = c.fetchall()
    if data:
        print("\nLeave Applications:")
        for l in data:
            print(l)
    else:
        print("No leave applications found.")
    print()



def view_my_data(username):
    c.execute("SELECT * FROM employee WHERE username=?", (username,))
    data = c.fetchone()
    if data:
        print("\nMy Details:")
        print(f"ID: {data[0]}")
        print(f"Name: {data[1]}")
        print(f"Age: {data[2]}")
        print(f"Salary: {data[3]}")
        print(f"Department ID: {data[4]}")
    else:
        print("No data found for your account.")
    print()

def apply_leave(username):
    reason = input("Enter reason for leave: ")
    c.execute("INSERT INTO leave_applications (username, reason) VALUES (?, ?)", (username, reason))
    conn.commit()
    print("Leave application submitted!\n")

def view_my_leaves(username):
    c.execute("SELECT leave_id, reason, status FROM leave_applications WHERE username=?", (username,))
    data = c.fetchall()
    if data:
        print("\nMy Leave Applications:")
        for l in data:
            print(l)
    else:
        print("No leave applications found.\n")


user_data = login()
if user_data:
    username, role = user_data

    if role == "admin":
        while True:
            print("""
Admin Menu 
1. Add Department
2. View Departments
3. Add Employee
4. View Employees
5. Update Employee Salary
6. Delete Employee
7. View Leave Applications
8. Exit
""")
            ch = input("Enter choice: ")

            if ch == '1':
                add_department()
            elif ch == '2':
                view_departments()
            elif ch == '3':
                add_employee()
            elif ch == '4':
                view_employees()
            elif ch == '5':
                update_salary()
            elif ch == '6':
                delete_employee()
            elif ch == '7':
                view_leave_applications()
            elif ch == '8':
                print("Exiting Admin Menu...")
                break
            else:
                print("Invalid choice!\n")

    elif role == "employee":
        while True:
            print("""
Employee Menu 
1. View My Details
2. Apply for Leave
3. View My Leave Applications
4. Exit
""")
            ch = input("Enter choice: ")

            if ch == '1':
                view_my_data(username)
            elif ch == '2':
                apply_leave(username)
            elif ch == '3':
                view_my_leaves(username)
            elif ch == '4':
                print("Exiting Employee Menu...")
                break
            else:
                print("Invalid choice!\n")
else:
    print("Access Denied.")

conn.close()
