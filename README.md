# Canteen Management System

A role-based, command-line canteen ordering system written in **Python**, covering the full order lifecycle — from menu browsing and order placement to admin fulfillment and business analytics — with persistent file-based storage across menu, orders, earnings, and activity logs.

## Why this project

Most "ordering system" demos stop at add-to-cart and checkout. This one goes further by modeling the *entire operational loop* a real canteen needs: order status tracking through multiple stages, an admin panel for day-to-day management, and reporting that turns raw order data into actionable insight (peak hours, popular items, daily earnings) — not just a list of transactions.

## Roles & Features

### Customer Portal
- View live menu with pricing, availability, and prep time
- Place multi-item orders with cart confirmation before submission
- Track an order's current status by ID
- Cancel an order (blocked once it's `Completed` or already `Cancelled`)
- View personal order history

### Admin Panel (password-protected)
**Menu management**
- Add, edit, remove menu items
- Toggle item availability without deleting it

**Order management**
- View all orders with status filtering
- Progress orders through `Pending → Preparing → Ready → Completed` (or `Cancelled`)
- Search orders by date, item, or status

**Analytics & Reporting**
- **Daily report** — completed/cancelled/pending counts, total earnings, most-ordered item, full item-wise sales breakdown
- **Earnings history** — running log of daily totals and order counts across all days
- **Peak-hour analysis** — hourly order-volume histogram (ASCII bar chart) derived from the activity log, plus automatic peak-hour detection

## Data Model

Four flat files act as lightweight persistent storage, each representing a different concern:

| File | Purpose |
|---|---|
| `menu.txt` | Item name, price, availability, prep time |
| `orders.txt` | Order ID, items, total, status, date, time |
| `earnings.txt` | Daily aggregated earnings + order count |
| `log.txt` | Order placement/completion timestamps (drives peak-hour analysis) |

Order completion triggers a cascade: status update → earnings file updated → completion timestamp logged — keeping all four stores in sync without a database.

## Run

```bash
python canteen_management.py
```

Default admin password: `admin123` (see Design Notes below).

## Design Notes

- **Why flat files instead of a database?** Keeps the project dependency-free and easy to run anywhere with just a Python interpreter — a deliberate scope choice for a CLI tool of this size, not an oversight.
- **Known limitations (by design, not by accident):**
  - Admin password is hardcoded for simplicity; a production version would hash it and load it from an environment variable
  - No input sanitization against negative prices/quantities — acceptable for a single-user CLI tool, would need hardening for multi-user deployment
- **Peak-hour analysis** parses raw log timestamps rather than storing pre-aggregated hourly buckets, so the report always reflects the current state of the log with no separate sync step.

## Tech Stack

Python 3 · File I/O · `datetime` · No external dependencies

## Possible Future Improvements

- Replace flat-file storage with SQLite for concurrent access safety
- Hash the admin password and move it to a config/env file
- Add input validation (e.g., reject negative prices)
- Export daily/weekly reports to CSV