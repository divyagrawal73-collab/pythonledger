from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox,
    QDateEdit, QGridLayout
)
from PyQt6.QtCore import Qt, QDate
from database import get_connection
from utils import today, format_currency, get_party_balance


class ReportsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Report type selector
        selector_layout = QHBoxLayout()
        selector_layout.setSpacing(12)
        selector_layout.addWidget(QLabel("Report Type:"))
        self.report_combo = QComboBox()
        self.report_combo.addItems([
            "Daily Summary",
            "Outstanding Balances",
            "Party Ledger",
            "Monthly Summary"
        ])
        self.report_combo.currentIndexChanged.connect(self.show_report)
        selector_layout.addWidget(self.report_combo)
        selector_layout.addStretch()
        layout.addLayout(selector_layout)

        # Report content area
        self.content_stack = QStackedWidget()
        layout.addWidget(self.content_stack)

        # Create all report pages
        self.daily_summary = DailySummaryWidget()
        self.outstanding_balances = OutstandingBalancesWidget()
        self.party_ledger = PartyLedgerReportWidget()
        self.monthly_summary = MonthlySummaryWidget()

        self.content_stack.addWidget(self.daily_summary)
        self.content_stack.addWidget(self.outstanding_balances)
        self.content_stack.addWidget(self.party_ledger)
        self.content_stack.addWidget(self.monthly_summary)

        self.show_report(0)

    def show_report(self, index):
        self.content_stack.setCurrentIndex(index)
        # Refresh data when switching reports
        if index == 0:
            self.daily_summary.load_data()
        elif index == 1:
            self.outstanding_balances.load_data()
        elif index == 2:
            self.party_ledger.load_parties()
        elif index == 3:
            self.monthly_summary.load_data()


class QStackedWidget(QWidget):
    """Simple stacked widget implementation"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.widgets = []
        self.current_index = -1

    def addWidget(self, widget):
        self.widgets.append(widget)
        self.layout.addWidget(widget)
        widget.hide()
        if self.current_index == -1:
            self.setCurrentIndex(0)

    def setCurrentIndex(self, index):
        if 0 <= index < len(self.widgets):
            if self.current_index >= 0:
                self.widgets[self.current_index].hide()
            self.current_index = index
            self.widgets[self.current_index].show()

    def count(self):
        return len(self.widgets)

    def widget(self, index):
        if 0 <= index < len(self.widgets):
            return self.widgets[index]
        return None


class DailySummaryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Date picker
        date_layout = QHBoxLayout()
        date_layout.setSpacing(12)
        date_layout.addWidget(QLabel("Select Date:"))
        self.date_picker = QDateEdit()
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.setCalendarPopup(True)
        self.date_picker.dateChanged.connect(self.load_data)
        date_layout.addWidget(self.date_picker)
        date_layout.addStretch()
        layout.addLayout(date_layout)

        # Summary cards
        summary_layout = QGridLayout()
        summary_layout.setSpacing(16)

        self.cards = {}
        card_configs = [
            ("Total Sales", "summary-card-blue", 0, 0),
            ("Total Purchases", "summary-card-orange", 0, 1),
            ("Payments Received", "summary-card-green", 1, 0),
            ("Payments Made", "summary-card-red", 1, 1),
        ]
        for title, color_class, row, col in card_configs:
            card = QFrame()
            card.setProperty("class", f"summary-card {color_class}")
            card.setMinimumHeight(100)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 16, 20, 16)
            card_layout.setSpacing(8)

            title_label = QLabel(title)
            title_label.setProperty("class", "card-title")
            amount_label = QLabel("₹0.00")
            amount_label.setProperty("class", "card-amount")
            amount_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            card_layout.addWidget(title_label)
            card_layout.addWidget(amount_label)
            self.cards[title] = amount_label
            summary_layout.addWidget(card, row, col)

        layout.addLayout(summary_layout)
        layout.addStretch()

    def load_data(self):
        conn = get_connection()
        selected_date = self.date_picker.date().toString("yyyy-MM-dd")

        # Total Sales
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='sale' AND date=?",
            (selected_date,)
        ).fetchone()
        self.cards["Total Sales"].setText(format_currency(row[0]))

        # Total Purchases
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='purchase' AND date=?",
            (selected_date,)
        ).fetchone()
        self.cards["Total Purchases"].setText(format_currency(row[0]))

        # Payments Received
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='payment_received' AND date=?",
            (selected_date,)
        ).fetchone()
        self.cards["Payments Received"].setText(format_currency(row[0]))

        # Payments Made
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='payment_made' AND date=?",
            (selected_date,)
        ).fetchone()
        self.cards["Payments Made"].setText(format_currency(row[0]))

        conn.close()


class OutstandingBalancesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        header = QLabel("Parties with Outstanding Balances")
        header.setObjectName("heading")
        layout.addWidget(header)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Party Name", "Type", "Phone", "Balance"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.load_data()

    def load_data(self):
        conn = get_connection()
        parties = conn.execute("SELECT * FROM parties").fetchall()
        conn.close()

        balances = []
        for p in parties:
            bal = get_party_balance(p["id"])
            if bal != 0:
                balances.append((p["name"], p["type"], p["phone"], bal))

        # Sort by absolute balance descending
        balances.sort(key=lambda x: abs(x[3]), reverse=True)

        self.table.setRowCount(len(balances))
        for i, (name, ptype, phone, bal) in enumerate(balances):
            self.table.setItem(i, 0, QTableWidgetItem(name))
            self.table.setItem(i, 1, QTableWidgetItem(ptype))
            self.table.setItem(i, 2, QTableWidgetItem(phone))
            item = QTableWidgetItem(format_currency(bal))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 3, item)


class PartyLedgerReportWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Party selector
        selector_layout = QHBoxLayout()
        selector_layout.setSpacing(12)
        selector_layout.addWidget(QLabel("Select Party:"))
        self.party_combo = QComboBox()
        self.party_combo.currentIndexChanged.connect(self.load_ledger)
        selector_layout.addWidget(self.party_combo)
        selector_layout.addStretch()
        layout.addLayout(selector_layout)

        # Party info
        info_layout = QHBoxLayout()
        self.name_label = QLabel()
        self.name_label.setObjectName("heading")
        info_layout.addWidget(self.name_label)

        self.balance_label = QLabel()
        self.balance_label.setObjectName("subheading")
        info_layout.addWidget(self.balance_label)
        info_layout.addStretch()
        layout.addLayout(info_layout)

        # Ledger table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Date", "Type", "Description", "Debit", "Credit", "Balance"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.load_parties()

    def load_parties(self):
        conn = get_connection()
        parties = conn.execute("SELECT id, name FROM parties ORDER BY name").fetchall()
        conn.close()

        self.party_combo.clear()
        for p in parties:
            self.party_combo.addItem(p["name"], p["id"])

    def load_ledger(self):
        party_id = self.party_combo.currentData()
        if not party_id:
            return

        conn = get_connection()
        party = conn.execute("SELECT * FROM parties WHERE id=?", (party_id,)).fetchone()

        self.name_label.setText(party["name"])
        balance = get_party_balance(party_id)
        self.balance_label.setText(f"Balance: {format_currency(balance)}")

        transactions = conn.execute(
            "SELECT * FROM transactions WHERE party_id=? ORDER BY date",
            (party_id,)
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
            self.table.setItem(i, 1, QTableWidgetItem(tx["type"].replace("_", " ").title()))
            self.table.setItem(i, 2, QTableWidgetItem(tx["notes"] or ""))
            self.table.setItem(i, 3, QTableWidgetItem(format_currency(debit) if debit else ""))
            self.table.setItem(i, 4, QTableWidgetItem(format_currency(credit) if credit else ""))
            self.table.setItem(i, 5, QTableWidgetItem(format_currency(running_balance)))


class MonthlySummaryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        header = QLabel("Monthly Summary")
        header.setObjectName("heading")
        layout.addWidget(header)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Month", "Sales", "Purchases", "Net"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.load_data()

    def load_data(self):
        conn = get_connection()

        # Get monthly sales totals
        sales_rows = conn.execute(
            """SELECT strftime('%Y-%m', date) as month, SUM(total) as total
               FROM transactions WHERE type='sale' GROUP BY month ORDER BY month DESC"""
        ).fetchall()

        # Get monthly purchases totals
        purchase_rows = conn.execute(
            """SELECT strftime('%Y-%m', date) as month, SUM(total) as total
               FROM transactions WHERE type='purchase' GROUP BY month ORDER BY month DESC"""
        ).fetchall()

        conn.close()

        # Combine data
        months_data = {}
        for row in sales_rows:
            month = row["month"]
            months_data[month] = {"sales": row["total"], "purchases": 0}

        for row in purchase_rows:
            month = row["month"]
            if month not in months_data:
                months_data[month] = {"sales": 0, "purchases": 0}
            months_data[month]["purchases"] = row["total"]

        # Sort by month descending
        sorted_months = sorted(months_data.keys(), reverse=True)

        self.table.setRowCount(len(sorted_months))
        for i, month in enumerate(sorted_months):
            data = months_data[month]
            net = data["sales"] - data["purchases"]

            self.table.setItem(i, 0, QTableWidgetItem(month))
            self.table.setItem(i, 1, QTableWidgetItem(format_currency(data["sales"])))
            self.table.setItem(i, 2, QTableWidgetItem(format_currency(data["purchases"])))
            self.table.setItem(i, 3, QTableWidgetItem(format_currency(net)))
