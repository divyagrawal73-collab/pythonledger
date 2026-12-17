from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QStackedWidget, QLabel, QFrame, QPushButton
)
from PyQt6.QtCore import Qt
from database import get_connection
from ui.parties import PartiesWidget
from ui.sales import SalesWidget
from ui.purchases import PurchasesWidget
from ui.payments import PaymentsWidget
from ui.dashboard import DashboardWidget
from ui.reports import ReportsWidget
from ui.settings import SettingsWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Business Ledger")
        self.setMinimumSize(1000, 600)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        self.business_label = QLabel()
        self.business_label.setObjectName("businessLabel")
        self.business_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.business_label)

        self.menu_list = QListWidget()
        self.menu_list.addItems(["Dashboard", "Parties", "Sales", "Purchases", "Payments", "Reports"])
        self.menu_list.currentRowChanged.connect(self.switch_screen)
        sidebar_layout.addWidget(self.menu_list)

        sidebar_layout.addStretch()

        settings_btn = QPushButton("Settings")
        settings_btn.setObjectName("settingsBtn")
        settings_btn.clicked.connect(self.switch_to_settings)
        sidebar_layout.addWidget(settings_btn)

        layout.addWidget(sidebar)

        # Content area
        self.stack = QStackedWidget()
        layout.addWidget(self.stack)

        self.dashboard_widget = DashboardWidget()
        self.stack.addWidget(self.dashboard_widget)  # 0: Dashboard
        self.stack.addWidget(PartiesWidget())        # 1: Parties
        self.stack.addWidget(SalesWidget())          # 2: Sales
        self.stack.addWidget(PurchasesWidget())      # 3: Purchases
        self.stack.addWidget(PaymentsWidget())       # 4: Payments
        self.stack.addWidget(ReportsWidget())        # 5: Reports
        self.settings_widget = SettingsWidget(main_window=self)
        self.stack.addWidget(self.settings_widget)   # 6: Settings

        self.load_business_name()
        self.menu_list.setCurrentRow(0)

    def load_business_name(self):
        conn = get_connection()
        row = conn.execute("SELECT business_name FROM settings WHERE id=1").fetchone()
        conn.close()
        if row:
            self.business_label.setText(row["business_name"])

    def switch_screen(self, index):
        self.stack.setCurrentIndex(index)

    def switch_to_settings(self):
        self.stack.setCurrentIndex(6)
