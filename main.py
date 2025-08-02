import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QComboBox
)

def init_db():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            grade TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

class StudentApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Управление студентами")
        self.resize(700, 500)
        self.init_ui()
        self.show_students()

    def init_ui(self):
        layout = QVBoxLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Имя")

        self.age_input = QLineEdit()
        self.age_input.setPlaceholderText("Возраст")

        self.grade_input = QComboBox()
        self.grade_input.addItems(["A", "B", "C", "D", "F"])

        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("ID для удаления/обновления")

        self.filter_age_input = QLineEdit()
        self.filter_age_input.setPlaceholderText("Возраст для фильтра")

        add_btn = QPushButton("Добавить")
        show_btn = QPushButton("Показать всех")
        delete_btn = QPushButton("Удалить по ID")
        update_btn = QPushButton("Обновить по ID")
        filter_btn = QPushButton("Фильтр по возрасту")

        add_btn.clicked.connect(self.add_student)
        show_btn.clicked.connect(self.show_students)
        delete_btn.clicked.connect(self.delete_student)
        update_btn.clicked.connect(self.update_student)
        filter_btn.clicked.connect(self.filter_by_age)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Имя", "Возраст", "Оценка"])

        input_layout = QHBoxLayout()
        input_layout.addWidget(self.name_input)
        input_layout.addWidget(self.age_input)
        input_layout.addWidget(self.grade_input)

        id_layout = QHBoxLayout()
        id_layout.addWidget(self.id_input)
        id_layout.addWidget(self.filter_age_input)

        button_layout = QHBoxLayout()
        button_layout.addWidget(add_btn)
        button_layout.addWidget(show_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(filter_btn)

        layout.addLayout(input_layout)
        layout.addLayout(id_layout)
        layout.addLayout(button_layout)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def run_query(self, query, params=()):
        conn = sqlite3.connect("students.db")
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        results = cursor.fetchall()
        conn.close()
        return results

    def add_student(self):
        name = self.name_input.text()
        age = self.age_input.text()
        grade = self.grade_input.currentText()
        if name and age.isdigit():
            self.run_query("INSERT INTO students (name, age, grade) VALUES (?, ?, ?)", (name, int(age), grade))
            self.clear_inputs()
            self.show_students()

    def show_students(self):
        data = self.run_query("SELECT * FROM students")
        self.display_data(data)

    def delete_student(self):
        student_id = self.id_input.text()
        if student_id.isdigit():
            self.run_query("DELETE FROM students WHERE id = ?", (int(student_id),))
            self.clear_inputs()
            self.show_students()

    def update_student(self):
        student_id = self.id_input.text()
        name = self.name_input.text()
        age = self.age_input.text()
        grade = self.grade_input.currentText()
        if student_id.isdigit() and name and age.isdigit():
            self.run_query("UPDATE students SET name = ?, age = ?, grade = ? WHERE id = ?", (name, int(age), grade, int(student_id)))
            self.clear_inputs()
            self.show_students()

    def filter_by_age(self):
        age = self.filter_age_input.text()
        if age.isdigit():
            data = self.run_query("SELECT * FROM students WHERE age > ?", (int(age),))
            self.display_data(data)

    def display_data(self, data):
        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(data):
            self.table.insertRow(row_idx)
            for col_idx, item in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(item)))

    def clear_inputs(self):
        self.name_input.clear()
        self.age_input.clear()
        self.id_input.clear()
        self.filter_age_input.clear()

if __name__ == "__main__":
    init_db()
    app = QApplication(sys.argv)
    window = StudentApp()
    window.show()
    sys.exit(app.exec())