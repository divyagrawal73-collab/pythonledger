from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QDialog, QFormLayout, QComboBox, QDoubleSpinBox,
    QMessageBox, QLabel, QHeaderView, QDateEdit, QLineEdit, QSpinBox,
    QTextEdit
)
from PyQt6.QtCore import Qt, QDate
from database import get_connection
from utils import today, format_currency


class PurchasesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Top bar with filters and new purchase button
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDate(QDate.currentDate().addMonths(-1))
        top_bar.addWidget(QLabel("From:"))
        top_bar.addWidget(self.from_date)

        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDate(QDate.currentDate())
        top_bar.addWidget(QLabel("To:"))
        top_bar.addWidget(self.to_date)

        self.filter_btn = QPushButton("Filter")
        self.filter_btn.setProperty("class", "secondary")
        self.filter_btn.clicked.connect(self.load_purchases)
        top_bar.addWidget(self.filter_btn)

        top_bar.addStretch()

        new_purchase_btn = QPushButton("New Purchase")
        new_purchase_btn.clicked.connect(self.new_purchase)
        top_bar.addWidget(new_purchase_btn)

        layout.addLayout(top_bar)

        # Purchases table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Date", "Party", "Total", "Notes", "ID"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setColumnHidden(4, True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.load_purchases()

    def load_purchases(self):
        conn = get_connection()
        from_date = self.from_date.date().toString("yyyy-MM-dd")
        to_date = self.to_date.date().toString("yyyy-MM-dd")
        rows = conn.execute(
            """SELECT t.*, p.name as party_name FROM transactions t 
               JOIN parties p ON t.party_id = p.id 
               WHERE t.type='purchase' AND t.date BETWEEN ? AND ? ORDER BY t.date DESC""",
            (from_date, to_date)
        ).fetchall()
        conn.close()

        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(row["date"]))
            self.table.setItem(i, 1, QTableWidgetItem(row["party_name"]))
            self.table.setItem(i, 2, QTableWidgetItem(format_currency(row["total"])))
            self.table.setItem(i, 3, QTableWidgetItem(row["notes"] or ""))
            self.table.setItem(i, 4, QTableWidgetItem(str(row["id"])))

    def new_purchase(self):
        dialog = BillDialog(self)
        if dialog.exec():
            self.load_purchases()


class BillDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Purchase")
        self.setMinimumWidth(700)
        self.setMinimumHeight(500)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Party and date
        form = QFormLayout()
        form.setSpacing(12)
        self.party_combo = QComboBox()
        conn = get_connection()
        parties = conn.execute("SELECT id, name FROM parties ORDER BY name").fetchall()
        conn.close()
        self.party_combo.addItem("-- Select Party --", None)
        for p in parties:
            self.party_combo.addItem(p["name"], p["id"])
        form.addRow("Party:", self.party_combo)

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.fromString(today(), "yyyy-MM-dd"))
        form.addRow("Date:", self.date_edit)

        layout.addLayout(form)

        # Items table
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(4)
        self.items_table.setHorizontalHeaderLabels(["Item Name", "Qty", "Rate", "Amount"])
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.cellChanged.connect(self.on_cell_changed)
        layout.addWidget(self.items_table)

        # Item buttons
        item_btns = QHBoxLayout()
        item_btns.setSpacing(8)
        add_row_btn = QPushButton("Add Row")
        add_row_btn.setProperty("class", "secondary")
        add_row_btn.clicked.connect(self.add_row)
        item_btns.addWidget(add_row_btn)

        remove_row_btn = QPushButton("Remove Row")
        remove_row_btn.setProperty("class", "secondary")
        remove_row_btn.clicked.connect(self.remove_row)
        item_btns.addWidget(remove_row_btn)

        item_btns.addStretch()
        layout.addLayout(item_btns)

        # Total and notes
        bottom = QHBoxLayout()
        self.total_label = QLabel("Total: ₹0.00")
        self.total_label.setObjectName("heading")
        bottom.addWidget(self.total_label)
        bottom.addStretch()
        layout.addLayout(bottom)

        notes_layout = QFormLayout()
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(60)
        self.notes_input.setPlaceholderText("Notes (optional)")
        notes_layout.addRow("Notes:", self.notes_input)
        layout.addLayout(notes_layout)

        # Save button
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_purchase)
        layout.addWidget(save_btn)

        self.add_row()

    def add_row(self):
        self.items_table.blockSignals(True)
        row = self.items_table.rowCount()
        self.items_table.insertRow(row)
        self.items_table.setItem(row, 0, QTableWidgetItem(""))
        qty_item = QSpinBox()
        qty_item.setRange(1, 999999)
        qty_item.setValue(1)
        self.items_table.setCellWidget(row, 1, qty_item)
        rate_item = QDoubleSpinBox()
        rate_item.setRange(0, 999999999)
        rate_item.setDecimals(2)
        self.items_table.setCellWidget(row, 2, rate_item)
        self.items_table.setItem(row, 3, QTableWidgetItem(format_currency(0)))
        qty_item.valueChanged.connect(lambda: self.calc_amount(row))
        rate_item.valueChanged.connect(lambda: self.calc_amount(row))
        self.items_table.blockSignals(False)

    def remove_row(self):
        row = self.items_table.currentRow()
        if row >= 0:
            self.items_table.removeRow(row)
            self.calc_total()

    def calc_amount(self, row):
        qty = self.items_table.cellWidget(row, 1).value()
        rate = self.items_table.cellWidget(row, 2).value()
        amount = qty * rate
        self.items_table.blockSignals(True)
        self.items_table.setItem(row, 3, QTableWidgetItem(format_currency(amount)))
        self.items_table.blockSignals(False)
        self.calc_total()

    def calc_total(self):
        total = 0
        for row in range(self.items_table.rowCount()):
            qty = self.items_table.cellWidget(row, 1)
            rate = self.items_table.cellWidget(row, 2)
            if qty and rate:
                total += qty.value() * rate.value()
        self.total_label.setText(f"Total: {format_currency(total)}")

    def on_cell_changed(self, row, col):
        if col == 0:
            self.calc_total()

    def save_purchase(self):
        party_id = self.party_combo.currentData()
        if not party_id:
            QMessageBox.warning(self, "Error", "Please select a party")
            return

        if self.items_table.rowCount() == 0:
            QMessageBox.warning(self, "Error", "Please add at least one item")
            return

        total = 0
        items = []
        for row in range(self.items_table.rowCount()):
            name = self.items_table.item(row, 0).text().strip()
            if not name:
                QMessageBox.warning(self, "Error", f"Item name required in row {row + 1}")
                return
            qty = self.items_table.cellWidget(row, 1).value()
            rate = self.items_table.cellWidget(row, 2).value()
            amount = qty * rate
            total += amount
            items.append((name, qty, rate, amount))

        conn = get_connection()
        cursor = conn.cursor()
        date_str = self.date_edit.date().toString("yyyy-MM-dd")
        notes = self.notes_input.toPlainText().strip()

        cursor.execute(
            "INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'purchase', ?, ?, ?)",
            (party_id, date_str, total, notes)
        )
        tx_id = cursor.lastrowid

        for name, qty, rate, amount in items:
            cursor.execute(
                "INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                (tx_id, name, qty, rate, amount)
            )

        conn.commit()
        conn.close()
        self.accept()
