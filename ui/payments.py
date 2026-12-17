from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QDialog, QFormLayout, QComboBox, QDoubleSpinBox,
    QMessageBox, QLabel, QHeaderView, QDateEdit, QLineEdit, QRadioButton
)
from PyQt6.QtCore import Qt, QDate
from database import get_connection
from utils import today, format_currency, get_party_balance


class PaymentsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        top_bar = QHBoxLayout()
        top_bar.addStretch()
        record_btn = QPushButton("Record Payment")
        record_btn.clicked.connect(self.new_payment)
        top_bar.addWidget(record_btn)
        layout.addLayout(top_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Date", "Party", "Type", "Amount", "Mode", "Reference", "ID"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setColumnHidden(6, True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.load_payments()

    def load_payments(self):
        conn = get_connection()
        rows = conn.execute(
            """SELECT py.*, p.name as party_name, t.type as tx_type FROM payments py
               JOIN parties p ON py.party_id = p.id
               LEFT JOIN transactions t ON py.transaction_id = t.id
               ORDER BY py.date DESC"""
        ).fetchall()
        conn.close()

        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(row["date"]))
            self.table.setItem(i, 1, QTableWidgetItem(row["party_name"]))
            tx_type = row["tx_type"] if row["tx_type"] else ""
            display_type = tx_type.replace("_", " ").title() if tx_type else ""
            self.table.setItem(i, 2, QTableWidgetItem(display_type))
            self.table.setItem(i, 3, QTableWidgetItem(format_currency(row["amount"])))
            self.table.setItem(i, 4, QTableWidgetItem(row["mode"] or ""))
            self.table.setItem(i, 5, QTableWidgetItem(row["reference"] or ""))
            self.table.setItem(i, 6, QTableWidgetItem(str(row["id"])))

    def new_payment(self):
        dialog = PaymentDialog(self)
        if dialog.exec():
            self.load_payments()


class PaymentDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Payment")
        self.setMinimumWidth(450)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        form = QFormLayout()
        form.setSpacing(12)

        self.party_combo = QComboBox()
        conn = get_connection()
        parties = conn.execute("SELECT id, name FROM parties ORDER BY name").fetchall()
        conn.close()
        self.party_combo.addItem("-- Select Party --", None)
        for p in parties:
            self.party_combo.addItem(p["name"], p["id"])
        self.party_combo.currentIndexChanged.connect(self.update_balance)
        form.addRow("Party:", self.party_combo)

        self.balance_label = QLabel("Balance: ₹0.00")
        self.balance_label.setObjectName("subheading")
        form.addRow("Balance:", self.balance_label)

        self.type_received = QRadioButton("Payment Received (from customer)")
        self.type_made = QRadioButton("Payment Made (to supplier)")
        self.type_received.setChecked(True)
        form.addRow("Type:", self.type_received)
        form.addRow("", self.type_made)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 999999999)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("₹ ")
        form.addRow("Amount:", self.amount_spin)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Cash", "Bank", "UPI", "Other"])
        form.addRow("Mode:", self.mode_combo)

        self.reference_input = QLineEdit()
        self.reference_input.setPlaceholderText("Cheque no / UPI ref (optional)")
        form.addRow("Reference:", self.reference_input)

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.fromString(today(), "yyyy-MM-dd"))
        form.addRow("Date:", self.date_edit)

        layout.addLayout(form)

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_payment)
        layout.addWidget(save_btn)

    def update_balance(self):
        party_id = self.party_combo.currentData()
        if party_id:
            balance = get_party_balance(party_id)
            self.balance_label.setText(f"Balance: {format_currency(balance)}")
        else:
            self.balance_label.setText("Balance: ₹0.00")

    def save_payment(self):
        party_id = self.party_combo.currentData()
        if not party_id:
            QMessageBox.warning(self, "Error", "Please select a party")
            return

        amount = self.amount_spin.value()
        if amount <= 0:
            QMessageBox.warning(self, "Error", "Amount must be greater than 0")
            return

        payment_type = "payment_received" if self.type_received.isChecked() else "payment_made"
        mode = self.mode_combo.currentText()
        reference = self.reference_input.text().strip()
        date_str = self.date_edit.date().toString("yyyy-MM-dd")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, ?, ?, ?, ?)",
            (party_id, payment_type, date_str, amount, reference)
        )
        tx_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO payments (transaction_id, party_id, amount, date, mode, reference) VALUES (?, ?, ?, ?, ?, ?)",
            (tx_id, party_id, amount, date_str, mode, reference)
        )

        conn.commit()
        conn.close()
        self.accept()
