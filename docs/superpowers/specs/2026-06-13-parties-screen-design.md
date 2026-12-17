# Parties Screen Design

## Overview
Implement the Parties screen for the Business Ledger application, providing CRUD operations for managing parties (customers/suppliers) and viewing their transaction history.

## Requirements

### 1. Party List View
- QTableWidget displaying all parties with columns: Name, Type, Phone, Balance
- Search bar (QLineEdit) that filters parties by name in real-time
- "Add Party" button to open the add/edit dialog
- Double-click a party row to view their ledger

### 2. Add/Edit Party Dialog
- QDialog with form fields:
  - Name (QLineEdit) - required field
  - Type (QComboBox): Customer, Supplier, Both
  - Phone (QLineEdit)
  - Address (QLineEdit)
  - Opening Balance (QDoubleSpinBox)
- Save button that inserts new party or updates existing party
- Validation: name field must not be empty

### 3. Party Ledger View
- Header showing party name and current balance
- QTableWidget with columns: Date, Type, Description, Debit, Credit, Balance
- Running balance calculated per row
- "Back" button to return to party list
- "New Sale" and "New Payment" buttons (placeholder functionality)

## Architecture

### Component Structure
```
ui/parties.py
├── PartiesWidget (QWidget)
│   ├── Party List View (default)
│   │   ├── Search bar
│   │   ├── Add Party button
│   │   └── QTableWidget for parties
│   ├── Add/Edit Party Dialog (QDialog)
│   └── Party Ledger View (QWidget)
│       ├── Header (name, balance)
│       ├── Transaction table
│       └── Navigation buttons
```

### Data Flow
- Parties are loaded from SQLite database via `get_connection()`
- Balance is calculated using `get_party_balance()` from utils
- Transactions are queried from transactions table filtered by party_id
- All operations use parameterized queries for security

### Database Queries
- List all parties: `SELECT * FROM parties ORDER BY name`
- Search parties: `SELECT * FROM parties WHERE name LIKE ? ORDER BY name` with f"%{search}%"
- Get single party: `SELECT * FROM parties WHERE id=?`
- Insert party: `INSERT INTO parties (name, type, phone, address, opening_balance) VALUES (?, ?, ?, ?, ?)`
- Update party: `UPDATE parties SET name=?, type=?, phone=?, address=?, opening_balance=? WHERE id=?`
- Delete party: `DELETE FROM parties WHERE id=?`
- Party transactions: `SELECT * FROM transactions WHERE party_id=? ORDER BY date`

## Integration Points

### Main Window Integration
- Import `PartiesWidget` from `ui.parties`
- Add widget to `QStackedWidget` at index 1 (Parties menu item)
- Update `switch_screen()` method to handle index-based navigation

### Existing Utilities
- `from database import get_connection` for database access
- `from utils import get_party_balance, format_currency, today` for helpers

## UI/UX Considerations

### Layout
- Responsive table that fills available space
- Search bar at top of party list
- Form fields use consistent spacing and labels
- Ledger view shows running balance for each transaction

### Validation
- Name field is required and validated before save
- Opening balance accepts decimal values
- Phone field is optional but validated if provided

### Error Handling
- Database errors are caught and displayed to user
- Empty search results show appropriate message
- Cannot delete party with existing transactions (foreign key constraint)

## Files to Modify/Create

### Create: `ui/parties.py`
Complete implementation of PartiesWidget with all sub-components

### Modify: `ui/main_window.py`
1. Import PartiesWidget
2. Add widget to stack at index 1
3. Update switch_screen() method

## Success Criteria
- User can view all parties in a searchable list
- User can add new parties with validation
- User can edit existing parties
- User can view party ledger with transaction history
- Navigation between list and ledger views works correctly
- Screen integrates properly with main window navigation

## Design Decision
This design follows the existing pattern of using PyQt6 widgets with SQLite database backend. The component is self-contained within `ui/parties.py` and integrates with the main window via the stacked widget pattern already established.