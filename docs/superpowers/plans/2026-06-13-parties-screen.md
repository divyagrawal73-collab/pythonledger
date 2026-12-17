# Parties Screen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the Parties screen with searchable list, add/edit dialog, and party ledger view.

**Architecture:** Create a new PartiesWidget in `ui/parties.py` that manages three views: party list, add/edit dialog, and party ledger. Integrate with main window via QStackedWidget.

**Tech Stack:** PyQt6, SQLite, Python 3.x

---

## File Structure

- **Create:** `ui/parties.py` - Main PartiesWidget component
- **Modify:** `ui/main_window.py` - Add PartiesWidget to stack and update navigation

## Task Decomposition

### Task 1: Create PartiesWidget with Party List View

**Files:**
- Create: `ui/parties.py`
- Modify: `ui/main_window.py`

- [ ] **Step 1: Create basic PartiesWidget class structure**

```python
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QLineEdit, QPushButton, QLabel,
    QHeaderView, QMessageBox, QDialog, QFormLayout,
    QComboBox, QDoubleSpinBox, QAbstractItemView
)
from PyQt6.QtCore import Qt
from database import get_connection
from utils import get_party_balance, format_currency, today


class PartiesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.current_party_id = None
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Party list view (default)
        self.list_view = QWidget()
        self.list_layout = QVBoxLayout(self.list_view)
        self.setup_party_list()
        layout.addWidget(self.list_view)
        
        # Party ledger view (hidden initially)
        self.ledger_view = QWidget()
        self.ledger_layout = QVBoxLayout(self.ledger_view)
        self.setup_party_ledger()
        self.ledger_view.hide()
        layout.addWidget(self.ledger_view)
        
        # Load initial data
        self.load_parties()
        
    def setup_party_list(self):
        # Search and controls
        controls_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search parties by name...")
        self.search_input.textChanged.connect(self.search_parties)
        controls_layout.addWidget(self.search_input)
        
        self.add_button = QPushButton("Add Party")
        self.add_button.clicked.connect(self.show_add_dialog)
        controls_layout.addWidget(self.add_button)
        
        self.list_layout.addLayout(controls_layout)
        
        # Party table
        self.party_table = QTableWidget()
        self.party_table.setColumnCount(4)
        self.party_table.setHorizontalHeaderLabels(["Name", "Type", "Phone", "Balance"])
        self.party_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.party_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.party_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.party_table.doubleClicked.connect(self.show_party_ledger)
        self.list_layout.addWidget(self.party_table)
        
    def setup_party_ledger(self):
        # Header with back button
        header_layout = QHBoxLayout()
        
        self.back_button = QPushButton("← Back to Parties")
        self.back_button.clicked.connect(self.show_party_list)
        header_layout.addWidget(self.back_button)
        
        self.party_name_label = QLabel()
        self.party_name_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(self.party_name_label)
        
        self.balance_label = QLabel()
        self.balance_label.setStyleSheet("font-size: 16px; color: #333;")
        header_layout.addWidget(self.balance_label)
        
        header_layout.addStretch()
        
        self.ledger_layout.addLayout(header_layout)
        
        # Action buttons
        buttons_layout = QHBoxLayout()
        
        self.new_sale_button = QPushButton("New Sale")
        self.new_sale_button.clicked.connect(self.new_sale_placeholder)
        buttons_layout.addWidget(self.new_sale_button)
        
        self.new_payment_button = QPushButton("New Payment")
        self.new_payment_button.clicked.connect(self.new_payment_placeholder)
        buttons_layout.addWidget(self.new_payment_button)
        
        buttons_layout.addStretch()
        self.ledger_layout.addLayout(buttons_layout)
        
        # Transaction table
        self.transaction_table = QTableWidget()
        self.transaction_table.setColumnCount(6)
        self.transaction_table.setHorizontalHeaderLabels([
            "Date", "Type", "Description", "Debit", "Credit", "Balance"
        ])
        self.transaction_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.transaction_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.transaction_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.ledger_layout.addWidget(self.transaction_table)
        
    def load_parties(self):
        conn = get_connection()
        rows = conn.execute("SELECT * FROM parties ORDER BY name").fetchall()
        conn.close()
        
        self.party_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            balance = get_party_balance(row["id"])
            
            self.party_table.setItem(i, 0, QTableWidgetItem(row["name"]))
            self.party_table.setItem(i, 1, QTableWidgetItem(row["type"]))
            self.party_table.setItem(i, 2, QTableWidgetItem(row["phone"]))
            self.party_table.setItem(i, 3, QTableWidgetItem(format_currency(balance)))
            
            # Store party_id in first column for reference
            self.party_table.item(i, 0).setData(Qt.ItemDataRole.UserRole, row["id"])
            
    def search_parties(self):
        search_text = self.search_input.text()
        conn = get_connection()
        
        if search_text:
            rows = conn.execute(
                "SELECT * FROM parties WHERE name LIKE ? ORDER BY name",
                (f"%{search_text}%",)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM parties ORDER BY name").fetchall()
            
        conn.close()
        
        self.party_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            balance = get_party_balance(row["id"])
            
            self.party_table.setItem(i, 0, QTableWidgetItem(row["name"]))
            self.party_table.setItem(i, 1, QTableWidgetItem(row["type"]))
            self.party_table.setItem(i, 2, QTableWidgetItem(row["phone"]))
            self.party_table.setItem(i, 3, QTableWidgetItem(format_currency(balance)))
            
            self.party_table.item(i, 0).setData(Qt.ItemDataRole.UserRole, row["id"])
            
    def show_add_dialog(self):
        dialog = AddEditPartyDialog(self)
        if dialog.exec():
            self.load_parties()
            
    def show_party_ledger(self, index):
        party_id = self.party_table.item(index.row(), 0).data(Qt.ItemDataRole.UserRole)
        self.current_party_id = party_id
        
        # Get party info
        conn = get_connection()
        party = conn.execute("SELECT * FROM parties WHERE id=?", (party_id,)).fetchone()
        conn.close()
        
        if party:
            self.party_name_label.setText(party["name"])
            balance = get_party_balance(party_id)
            self.balance_label.setText(f"Balance: {format_currency(balance)}")
            
            self.load_transactions(party_id)
            
            self.list_view.hide()
            self.ledger_view.show()
            
    def load_transactions(self, party_id):
        conn = get_connection()
        transactions = conn.execute(
            "SELECT * FROM transactions WHERE party_id=? ORDER BY date",
            (party_id,)
        ).fetchall()
        conn.close()
        
        self.transaction_table.setRowCount(len(transactions))
        running_balance = 0.0
        
        for i, trans in enumerate(transactions):
            self.transaction_table.setItem(i, 0, QTableWidgetItem(trans["date"]))
            self.transaction_table.setItem(i, 1, QTableWidgetItem(trans["type"]))
            self.transaction_table.setItem(i, 2, QTableWidgetItem(trans["notes"]))
            
            debit = 0.0
            credit = 0.0
            
            if trans["type"] == "sale":
                debit = trans["total"]
                running_balance += debit
            elif trans["type"] == "purchase":
                credit = trans["total"]
                running_balance -= credit
            elif trans["type"] == "payment_received":
                credit = trans["total"]
                running_balance -= credit
            elif trans["type"] == "payment_made":
                debit = trans["total"]
                running_balance += debit
                
            self.transaction_table.setItem(i, 3, QTableWidgetItem(format_currency(debit)))
            self.transaction_table.setItem(i, 4, QTableWidgetItem(format_currency(credit)))
            self.transaction_table.setItem(i, 5, QTableWidgetItem(format_currency(running_balance)))
            
    def show_party_list(self):
        self.ledger_view.hide()
        self.list_view.show()
        self.load_parties()
        
    def new_sale_placeholder(self):
        QMessageBox.information(self, "Coming Soon", "New Sale functionality will be added in a future task.")
        
    def new_payment_placeholder(self):
        QMessageBox.information(self, "Coming Soon", "New Payment functionality will be added in a future task.")
```

- [ ] **Step 2: Test basic compilation**

Run: `python -c "from ui.parties import PartiesWidget; print('Import successful')"`
Expected: Import successful

- [ ] **Step 3: Update main_window.py to import and use PartiesWidget**

```python
from ui.parties import PartiesWidget
```

- [ ] **Step 4: Update main_window.py __init__ to add PartiesWidget**

In `__init__` method, after creating the stack, add:
```python
# Add Parties widget to stack
self.parties_widget = PartiesWidget()
self.stack.addWidget(self.parties_widget)  # Index 1
```

- [ ] **Step 5: Update switch_screen method**

```python
def switch_screen(self, index):
    self.stack.setCurrentIndex(index)
```

- [ ] **Step 6: Test main window compilation**

Run: `python -c "from ui.main_window import MainWindow; print('MainWindow import successful')"`
Expected: MainWindow import successful

- [ ] **Step 7: Commit changes**

```bash
git add ui/parties.py ui/main_window.py
git commit -m "feat: parties screen with list, search, add/edit, and ledger view"
```

## Testing Plan

After implementation, verify:
1. PartiesWidget imports correctly
2. MainWindow imports and creates PartiesWidget
3. Search functionality filters parties
4. Double-click opens ledger view
5. Back button returns to party list
6. Add button opens dialog (placeholder)

## Success Criteria

- [ ] Parties list displays with Name, Type, Phone, Balance columns
- [ ] Search bar filters parties by name in real-time
- [ ] Double-click party shows ledger view
- [ ] Ledger shows transaction history with running balance
- [ ] Back button returns to party list
- [ ] Add Party button opens add/edit dialog
- [ ] Main window navigation switches to parties screen correctly