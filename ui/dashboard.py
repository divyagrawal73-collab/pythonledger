from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt
from database import get_connection
from utils import today, format_currency, get_party_balance


class DashboardWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)

        # Top section - Today's Summary
        summary_frame = QFrame()
        summary_frame.setStyleSheet("QFrame { background-color: #f0f0f0; border-radius: 8px; padding: 10px; }")
        summary_layout = QHBoxLayout(summary_frame)

        self.cards = {}
        card_configs = [
            ("Today's Sales", "#2196F3"),
            ("Today's Purchases", "#FF9800"),
            ("Payments Received", "#4CAF50"),
            ("Payments Made", "#F44336"),
        ]
        for title, color in card_configs:
            card = QFrame()
            card.setStyleSheet(f"""
                QFrame {{
                    background-color: {color};
                    border-radius: 6px;
                    padding: 15px;
                }}
                QLabel {{
                    color: white;
                }}
            """)
            card_layout = QVBoxLayout(card)
            title_label = QLabel(title)
            title_label.setStyleSheet("font-size: 12px; font-weight: bold; background: transparent;")
            amount_label = QLabel("₹0.00")
            amount_label.setStyleSheet("font-size: 20px; font-weight: bold; background: transparent;")
            amount_label.setAlignment(Qt.AlignmentFlag.AlignRight)
            card_layout.addWidget(title_label)
            card_layout.addWidget(amount_label)
            self.cards[title] = amount_label
            summary_layout.addWidget(card)

        layout.addWidget(summary_frame)

        # Middle section - Last 10 Transactions
        tx_label = QLabel("Last 10 Transactions")
        tx_label.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 10px;")
        layout.addWidget(tx_label)

        self.tx_table = QTableWidget()
        self.tx_table.setColumnCount(4)
        self.tx_table.setHorizontalHeaderLabels(["Date", "Party", "Type", "Amount"])
        self.tx_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tx_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tx_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tx_table.verticalHeader().setVisible(False)
        layout.addWidget(self.tx_table)

        # Bottom section - Top 5 Outstanding Parties
        out_label = QLabel("Top 5 Outstanding Parties")
        out_label.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 10px;")
        layout.addWidget(out_label)

        self.out_table = QTableWidget()
        self.out_table.setColumnCount(2)
        self.out_table.setHorizontalHeaderLabels(["Party Name", "Balance"])
        self.out_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.out_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.out_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.out_table.verticalHeader().setVisible(False)
        layout.addWidget(self.out_table)

        self.load_data()

    def showEvent(self, event):
        super().showEvent(event)
        self.load_data()

    def load_data(self):
        conn = get_connection()
        today_str = today()

        # Today's Sales
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='sale' AND date=?",
            (today_str,)
        ).fetchone()
        self.cards["Today's Sales"].setText(format_currency(row[0]))

        # Today's Purchases
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='purchase' AND date=?",
            (today_str,)
        ).fetchone()
        self.cards["Today's Purchases"].setText(format_currency(row[0]))

        # Payments Received Today (from transactions)
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='payment_received' AND date=?",
            (today_str,)
        ).fetchone()
        self.cards["Payments Received"].setText(format_currency(row[0]))

        # Payments Made Today (from transactions)
        row = conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='payment_made' AND date=?",
            (today_str,)
        ).fetchone()
        self.cards["Payments Made"].setText(format_currency(row[0]))

        # Last 10 Transactions
        rows = conn.execute(
            """SELECT t.date, p.name, t.type, t.total
               FROM transactions t
               JOIN parties p ON t.party_id = p.id
               ORDER BY t.date DESC, t.id DESC LIMIT 10"""
        ).fetchall()

        self.tx_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.tx_table.setItem(i, 0, QTableWidgetItem(row["date"]))
            self.tx_table.setItem(i, 1, QTableWidgetItem(row["name"]))
            self.tx_table.setItem(i, 2, QTableWidgetItem(row["type"].replace("_", " ").title()))
            item = QTableWidgetItem(format_currency(row["total"]))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.tx_table.setItem(i, 3, item)

        conn.close()

        # Top 5 Outstanding Parties
        conn2 = get_connection()
        parties = conn2.execute("SELECT id, name FROM parties").fetchall()
        conn2.close()

        balances = []
        for p in parties:
            bal = get_party_balance(p["id"])
            balances.append((p["name"], bal))

        balances.sort(key=lambda x: abs(x[1]), reverse=True)
        top5 = balances[:5]

        self.out_table.setRowCount(len(top5))
        for i, (name, bal) in enumerate(top5):
            self.out_table.setItem(i, 0, QTableWidgetItem(name))
            item = QTableWidgetItem(format_currency(bal))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.out_table.setItem(i, 1, item)
