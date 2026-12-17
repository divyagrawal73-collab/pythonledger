from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QLineEdit, QPushButton, QDialog, QFormLayout, QComboBox,
    QDoubleSpinBox, QMessageBox, QLabel, QHeaderView
)
from PyQt6.QtCore import Qt
from database import get_connection
from utils import get_party_balance, format_currency


class PartiesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Search and buttons
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search parties...")
        self.search_input.textChanged.connect(self.filter_parties)
        self.search_input.setFixedWidth(300)
        top_bar.addWidget(self.search_input)

        add_btn = QPushButton("Add Party")
        add_btn.clicked.connect(self.add_party)
        top_bar.addWidget(add_btn)

        top_bar.addStretch()
        layout.addLayout(top_bar)

        # Party table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Type", "Phone", "Balance", "ID"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setColumnHidden(4, True)  # Hide ID column
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.view_ledger)
        layout.addWidget(self.table)

        self.load_parties()

    def load_parties(self, search=""):
        conn = get_connection()
        if search:
            rows = conn.execute(
                "SELECT * FROM parties WHERE name LIKE ? ORDER BY name",
                (f"%{search}%",)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM parties ORDER BY name").fetchall()
        conn.close()

        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            balance = get_party_balance(row["id"])
            self.table.setItem(i, 0, QTableWidgetItem(row["name"]))
            self.table.setItem(i, 1, QTableWidgetItem(row["type"]))
            self.table.setItem(i, 2, QTableWidgetItem(row["phone"]))
            self.table.setItem(i, 3, QTableWidgetItem(format_currency(balance)))
            self.table.setItem(i, 4, QTableWidgetItem(str(row["id"])))

    def filter_parties(self, text):
        self.load_parties(text)

    def add_party(self):
        dialog = PartyDialog(self)
        if dialog.exec():
            self.load_parties(self.search_input.text())

    def view_ledger(self, index):
        party_id = int(self.table.item(index.row(), 4).text())
        self.ledger = PartyLedgerWidget(party_id)
        self.ledger.show()
        self.hide()


class PartyDialog(QDialog):
    def __init__(self, parent=None, party_id=None):
        super().__init__(parent)
        self.party_id = party_id
        self.setWindowTitle("Edit Party" if party_id else "Add Party")
        self.setMinimumWidth(400)

        layout = QFormLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter party name")
        layout.addRow("Name:", self.name_input)

        self.type_combo = QComboBox()
        self.type_combo.addItems(["customer", "supplier", "both"])
        layout.addRow("Type:", self.type_combo)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Phone number")
        layout.addRow("Phone:", self.phone_input)

        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Address")
        layout.addRow("Address:", self.address_input)

        self.balance_input = QDoubleSpinBox()
        self.balance_input.setRange(-999999999, 999999999)
        self.balance_input.setPrefix("₹ ")
        layout.addRow("Opening Balance:", self.balance_input)

        if party_id:
            conn = get_connection()
            row = conn.execute("SELECT * FROM parties WHERE id=?", (party_id,)).fetchone()
            conn.close()
            if row:
                self.name_input.setText(row["name"])
                self.type_combo.setCurrentText(row["type"])
                self.phone_input.setText(row["phone"])
                self.address_input.setText(row["address"])
                self.balance_input.setValue(row["opening_balance"])

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_party)
        layout.addRow(save_btn)

    def save_party(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Name is required")
            return

        conn = get_connection()
        if self.party_id:
            conn.execute(
                "UPDATE parties SET name=?, type=?, phone=?, address=?, opening_balance=? WHERE id=?",
                (name, self.type_combo.currentText(), self.phone_input.text(),
                 self.address_input.text(), self.balance_input.value(), self.party_id)
            )
        else:
            conn.execute(
                "INSERT INTO parties (name, type, phone, address, opening_balance) VALUES (?, ?, ?, ?, ?)",
                (name, self.type_combo.currentText(), self.phone_input.text(),
                 self.address_input.text(), self.balance_input.value())
            )
        conn.commit()
        conn.close()
        self.accept()


class PartyLedgerWidget(QWidget):
    def __init__(self, party_id):
        super().__init__()
        self.party_id = party_id
        self.setWindowTitle("Party Ledger")
        self.setMinimumSize(800, 500)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header
        conn = get_connection()
        party = conn.execute("SELECT * FROM parties WHERE id=?", (self.party_id,)).fetchone()
        conn.close()

        header = QHBoxLayout()
        name_label = QLabel(f"<b>{party['name']}</b>")
        name_label.setObjectName("heading")
        header.addWidget(name_label)

        balance = get_party_balance(self.party_id)
        balance_label = QLabel(f"Balance: {format_currency(balance)}")
        balance_label.setObjectName("subheading")
        header.addWidget(balance_label)
        header.addStretch()

        back_btn = QPushButton("Back")
        back_btn.setProperty("class", "secondary")
        back_btn.clicked.connect(self.go_back)
        header.addWidget(back_btn)
        layout.addLayout(header)

        # Ledger table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Date", "Type", "Description", "Debit", "Credit", "Balance"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.load_ledger()

    def load_ledger(self):
        conn = get_connection()
        transactions = conn.execute(
            "SELECT * FROM transactions WHERE party_id=? ORDER BY date",
            (self.party_id,)
        ).fetchall()
        conn.close()

        self.table.setRowCount(len(transactions))
        running_balance = 0
        for i, tx in enumerate(transactions):
            if tx["type"] == "sale":
                debit = tx["total"]
                credit = 0
                running_balance += debit
            elif tx["type"] == "purchase":
                debit = 0
                credit = tx["total"]
                running_balance -= credit
            elif tx["type"] == "payment_received":
                debit = 0
                credit = tx["total"]
                running_balance -= credit
            elif tx["type"] == "payment_made":
                debit = tx["total"]
                credit = 0
                running_balance += debit
            else:
                debit = 0
                credit = 0

            self.table.setItem(i, 0, QTableWidgetItem(tx["date"]))
            self.table.setItem(i, 1, QTableWidgetItem(tx["type"]))
            self.table.setItem(i, 2, QTableWidgetItem(tx["notes"] or ""))
            self.table.setItem(i, 3, QTableWidgetItem(format_currency(debit) if debit else ""))
            self.table.setItem(i, 4, QTableWidgetItem(format_currency(credit) if credit else ""))
            self.table.setItem(i, 5, QTableWidgetItem(format_currency(running_balance)))

    def go_back(self):
        parent = self.parent()
        if parent:
            # Find the PartiesWidget in the stack and show it
            for i in range(parent.stack.count()):
                if isinstance(parent.stack.widget(i), PartiesWidget):
                    parent.stack.setCurrentIndex(i)
                    break
        self.close()
