from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QMessageBox, QLabel
)
from database import get_connection


class SettingsWidget(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QLabel("Business Settings")
        header.setObjectName("heading")
        layout.addWidget(header)

        form = QFormLayout()
        form.setSpacing(12)

        self.business_name_input = QLineEdit()
        self.business_name_input.setPlaceholderText("Your business name")
        form.addRow("Business Name:", self.business_name_input)

        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Business address")
        form.addRow("Address:", self.address_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Contact phone number")
        form.addRow("Phone:", self.phone_input)

        self.gst_number_input = QLineEdit()
        self.gst_number_input.setPlaceholderText("GST number (optional)")
        form.addRow("GST Number:", self.gst_number_input)

        layout.addLayout(form)

        save_btn = QPushButton("Save Settings")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        layout.addStretch()

        self.load_settings()

    def load_settings(self):
        conn = get_connection()
        row = conn.execute("SELECT * FROM settings WHERE id=1").fetchone()
        conn.close()
        if row:
            self.business_name_input.setText(row["business_name"] or "")
            self.address_input.setText(row["address"] or "")
            self.phone_input.setText(row["phone"] or "")
            self.gst_number_input.setText(row["gst_number"] or "")

    def save_settings(self):
        business_name = self.business_name_input.text().strip()
        address = self.address_input.text().strip()
        phone = self.phone_input.text().strip()
        gst_number = self.gst_number_input.text().strip()

        conn = get_connection()
        conn.execute(
            "UPDATE settings SET business_name=?, address=?, phone=?, gst_number=? WHERE id=1",
            (business_name, address, phone, gst_number)
        )
        conn.commit()
        conn.close()

        QMessageBox.information(self, "Success", "Settings saved successfully")

        if self.main_window:
            self.main_window.load_business_name()
