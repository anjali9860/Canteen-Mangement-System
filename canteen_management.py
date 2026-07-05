# ============================================================
#         CANTEEN MANAGEMENT SYSTEM — Full Version
# ============================================================

import os
from datetime import datetime

MENU_FILE     = "menu.txt"
ORDERS_FILE   = "orders.txt"
EARNINGS_FILE = "earnings.txt"
LOG_FILE      = "log.txt"

DIVIDER = "=" * 55

# ─────────────────────────────────────────────
#  UTILITIES
# ─────────────────────────────────────────────

def ensure_files():
    """Create data files if they don't already exist."""
    for file in [MENU_FILE, ORDERS_FILE, EARNINGS_FILE, LOG_FILE]:
        if not os.path.exists(file):
            open(file, 'w').close()


def load_menu():
    """Return menu as a list of dicts."""
    items = []
    with open(MENU_FILE, 'r') as f:
        for line in f:
            if line.strip():
                parts = line.strip().split("|")
                if len(parts) == 4:
                    items.append({
                        "name":     parts[0],
                        "price":    int(parts[1]),
                        "available": parts[2],
                        "prep_time": parts[3]
                    })
    return items


def save_menu(items):
    """Persist menu list back to file."""
    with open(MENU_FILE, 'w') as f:
        for item in items:
            f.write(f"{item['name']}|{item['price']}|{item['available']}|{item['prep_time']}\n")


def generate_order_id():
    """Auto-increment order ID."""
    max_id = 100
    with open(ORDERS_FILE, 'r') as f:
        for line in f:
            if line.strip():
                try:
                    oid = int(line.strip().split("|")[0])
                    max_id = max(max_id, oid)
                except ValueError:
                    pass
    return max_id + 1


def get_all_orders():
    """Return all orders as a list of dicts."""
    orders = []
    with open(ORDERS_FILE, 'r') as f:
        for line in f:
            if line.strip():
                p = line.strip().split("|")
                if len(p) == 6:
                    orders.append({
                        "id":     p[0],
                        "items":  p[1],
                        "total":  int(p[2]),
                        "status": p[3],
                        "date":   p[4],
                        "time":   p[5]
                    })
    return orders


def save_all_orders(orders):
    with open(ORDERS_FILE, 'w') as f:
        for o in orders:
            f.write(f"{o['id']}|{o['items']}|{o['total']}|{o['status']}|{o['date']}|{o['time']}\n")


def print_header(title):
    print(f"\n{DIVIDER}")
    print(f"  {title}")
    print(DIVIDER)


def pause():
    input("\nPress Enter to continue...")


# ─────────────────────────────────────────────
#  CUSTOMER FUNCTIONS
# ─────────────────────────────────────────────

def view_menu():
    print_header("MENU")
    menu = load_menu()
    if not menu:
        print("  No items on the menu yet.")
        return

    print(f"  {'#':<4} {'Item':<20} {'Price':>8}  {'Available':<10}  {'Prep Time'}")
    print("  " + "-" * 52)
    for i, item in enumerate(menu, 1):
        avail = "✔ Yes" if item["available"] == "Yes" else "✘ No"
        print(f"  {i:<4} {item['name']:<20} Rs{item['price']:>6}  {avail:<10}  {item['prep_time']} min")
    print()


def place_order():
    view_menu()
    customer = input("  Enter your name: ").strip().title()
    if not customer:
        print("  Name cannot be empty.")
        return

    raw = input("  Enter items to order (comma-separated): ").strip()
    if not raw:
        print("  No items entered.")
        return

    requested = [i.strip().title() for i in raw.split(",") if i.strip()]
    menu      = load_menu()
    menu_map  = {m["name"]: m for m in menu}

    cart       = []
    total_cost = 0

    for item_name in requested:
        if item_name not in menu_map:
            print(f"  ✘ '{item_name}' not found in menu.")
            return
        if menu_map[item_name]["available"] != "Yes":
            print(f"  ✘ '{item_name}' is currently unavailable.")
            return
        cart.append(item_name)
        total_cost += menu_map[item_name]["price"]

    # Confirm order
    print(f"\n  Order Summary for {customer}:")
    for c in cart:
        print(f"    - {c}  Rs{menu_map[c]['price']}")
    print(f"  {'Total':>30}  Rs{total_cost}")
    confirm = input("\n  Confirm order? (y/n): ").strip().lower()
    if confirm != 'y':
        print("  Order cancelled.")
        return

    order_id = generate_order_id()
    now      = datetime.now()
    date     = now.strftime("%Y-%m-%d")
    time_now = now.strftime("%H:%M")

    with open(ORDERS_FILE, 'a') as f:
        f.write(f"{order_id}|{','.join(cart)}|{total_cost}|Pending|{date}|{time_now}\n")

    with open(LOG_FILE, 'a') as f:
        f.write(f"{order_id}|{date}|{time_now}|-\n")

    print(f"\n  ✔ Order placed successfully!")
    print(f"  Order ID : {order_id}")
    print(f"  Items    : {', '.join(cart)}")
    print(f"  Total    : Rs{total_cost}")
    print(f"  Status   : Pending")
    pause()


def track_order():
    print_header("TRACK ORDER")
    oid = input("  Enter Order ID: ").strip()
    orders = get_all_orders()
    for o in orders:
        if o["id"] == oid:
            print(f"\n  Order ID : {o['id']}")
            print(f"  Items    : {o['items']}")
            print(f"  Total    : Rs{o['total']}")
            print(f"  Status   : {o['status']}")
            print(f"  Date     : {o['date']}  {o['time']}")
            pause()
            return
    print("   Order not found.")
    pause()


def cancel_order():
    print_header("CANCEL ORDER")
    oid = input("  Enter Order ID: ").strip()
    orders = get_all_orders()
    found  = False

    for o in orders:
        if o["id"] == oid:
            found = True
            if o["status"] in ("Completed", "Cancelled"):
                print(f"  ✘ Cannot cancel — order is already '{o['status']}'.")
                pause()
                return
            confirm = input(f"  Cancel order #{oid} ({o['items']})? (y/n): ").strip().lower()
            if confirm == 'y':
                o["status"] = "Cancelled"
                save_all_orders(orders)
                print("   Order cancelled successfully.")
            else:
                print("  Cancellation aborted.")
            pause()
            return

    if not found:
        print("   Order ID not found.")
        pause()


def view_my_orders():
    print_header("VIEW MY ORDERS")
    oid = input("  Enter your Order ID to look up (or press Enter to view all): ").strip()
    orders = get_all_orders()
    if not orders:
        print("  No orders found.")
        pause()
        return

    results = [o for o in orders if not oid or o["id"] == oid]
    if not results:
        print("  No matching orders.")
        pause()
        return

    print(f"\n  {'ID':<6} {'Items':<25} {'Total':>7}  {'Status':<12}  {'Date':<12}  {'Time'}")
    print("  " + "-" * 72)
    for o in results:
        items_short = (o["items"][:22] + "...") if len(o["items"]) > 25 else o["items"]
        print(f"  {o['id']:<6} {items_short:<25} Rs{o['total']:>5}  {o['status']:<12}  {o['date']:<12}  {o['time']}")
    pause()


# ─────────────────────────────────────────────
#  ADMIN — MENU MANAGEMENT
# ─────────────────────────────────────────────

def admin_view_menu():
    print_header("MENU MANAGEMENT")
    menu = load_menu()
    if not menu:
        print("  No items in menu.")
        return
    print(f"  {'#':<4} {'Name':<20} {'Price':>8}  {'Available':<10}  {'Prep(min)'}")
    print("  " + "-" * 55)
    for i, item in enumerate(menu, 1):
        print(f"  {i:<4} {item['name']:<20} Rs{item['price']:>6}  {item['available']:<10}  {item['prep_time']}")
    print()


def add_menu_item():
    print_header("ADD MENU ITEM")
    name = input("  Item name     : ").strip().title()
    if not name:
        print("  Name cannot be empty.")
        return

    menu = load_menu()
    if any(m["name"] == name for m in menu):
        print(f"  ✘ '{name}' already exists.")
        return

    try:
        price     = int(input("  Price (Rs)    : ").strip())
        prep_time = int(input("  Prep time (min): ").strip())
    except ValueError:
        print("  ✘ Price and prep time must be numbers.")
        return

    avail_input = input("  Available? (y/n): ").strip().lower()
    available   = "Yes" if avail_input == 'y' else "No"

    menu.append({"name": name, "price": price, "available": available, "prep_time": prep_time})
    save_menu(menu)
    print(f"  ✔ '{name}' added to menu.")
    pause()


def edit_menu_item():
    admin_view_menu()
    name = input("  Enter item name to edit: ").strip().title()
    menu = load_menu()
    found = False

    for item in menu:
        if item["name"] == name:
            found = True
            print(f"\n  Editing: {item['name']} | Rs{item['price']} | Available: {item['available']} | Prep: {item['prep_time']} min")
            print("  (Press Enter to keep current value)")

            new_price = input(f"  New price [{item['price']}]: ").strip()
            new_prep  = input(f"  New prep time [{item['prep_time']}]: ").strip()
            new_avail = input(f"  Available? (y/n) [{item['available']}]: ").strip().lower()

            if new_price:
                item["price"] = int(new_price)
            if new_prep:
                item["prep_time"] = int(new_prep)
            if new_avail in ('y', 'n'):
                item["available"] = "Yes" if new_avail == 'y' else "No"
            break

    if not found:
        print("  ✘ Item not found.")
    else:
        save_menu(menu)
        print("  ✔ Item updated.")
    pause()


def remove_menu_item():
    admin_view_menu()
    name = input("  Enter item name to remove: ").strip().title()
    menu = load_menu()
    new_menu = [m for m in menu if m["name"] != name]

    if len(new_menu) == len(menu):
        print("  ✘ Item not found.")
    else:
        save_menu(new_menu)
        print(f"  ✔ '{name}' removed from menu.")
    pause()


def toggle_availability():
    admin_view_menu()
    name = input("  Enter item name to toggle availability: ").strip().title()
    menu = load_menu()
    for item in menu:
        if item["name"] == name:
            item["available"] = "No" if item["available"] == "Yes" else "Yes"
            save_menu(menu)
            print(f"  ✔ '{name}' availability set to: {item['available']}")
            pause()
            return
    print("  ✘ Item not found.")
    pause()


# ─────────────────────────────────────────────
#  ADMIN — ORDER MANAGEMENT
# ─────────────────────────────────────────────

def view_all_orders():
    print_header("ALL ORDERS")
    orders = get_all_orders()
    if not orders:
        print("  No orders yet.")
        pause()
        return

    status_filter = input("  Filter by status (Pending/Preparing/Ready/Completed/Cancelled/All) [All]: ").strip().title()
    if status_filter and status_filter != "All":
        orders = [o for o in orders if o["status"] == status_filter]

    if not orders:
        print("  No orders match this filter.")
        pause()
        return

    print(f"\n  {'ID':<6} {'Items':<28} {'Total':>7}  {'Status':<12}  {'Date':<12}  {'Time'}")
    print("  " + "-" * 75)
    for o in orders:
        items_short = (o["items"][:25] + "...") if len(o["items"]) > 28 else o["items"]
        print(f"  {o['id']:<6} {items_short:<28} Rs{o['total']:>5}  {o['status']:<12}  {o['date']:<12}  {o['time']}")
    pause()


def update_status():
    print_header("UPDATE ORDER STATUS")
    oid = input("  Enter Order ID: ").strip()
    orders = get_all_orders()

    for o in orders:
        if o["id"] == oid:
            print(f"  Current status: {o['status']}")
            print("  New status options: Preparing / Ready / Completed / Cancelled")
            new_status = input("  Enter new status: ").strip().title()

            if new_status not in ("Preparing", "Ready", "Completed", "Cancelled"):
                print("  ✘ Invalid status.")
                pause()
                return

            o["status"] = new_status
            save_all_orders(orders)

            if new_status == "Completed":
                update_earnings(o["total"])
                update_log_completion(oid)
                print(f"  ✔ Order #{oid} marked Completed. Earnings updated.")
            else:
                print(f"  ✔ Order #{oid} updated to '{new_status}'.")
            pause()
            return

    print("  ✘ Order ID not found.")
    pause()


def update_earnings(amount):
    today   = datetime.now().strftime("%Y-%m-%d")
    updated = False

    with open(EARNINGS_FILE, 'r') as f:
        lines = f.readlines()

    with open(EARNINGS_FILE, 'w') as f:
        for line in lines:
            if line.strip():
                parts = line.strip().split("|")
                if len(parts) == 3 and parts[0] == today:
                    parts[1] = str(int(parts[1]) + amount)
                    parts[2] = str(int(parts[2]) + 1)
                    line = "|".join(parts) + "\n"
                    updated = True
            f.write(line)
        if not updated:
            f.write(f"{today}|{amount}|1\n")


def update_log_completion(oid):
    now = datetime.now().strftime("%H:%M")
    with open(LOG_FILE, 'r') as f:
        lines = f.readlines()
    with open(LOG_FILE, 'w') as f:
        for line in lines:
            if line.strip():
                parts = line.strip().split("|")
                if parts[0] == oid and len(parts) == 4:
                    parts[3] = now
                    line = "|".join(parts) + "\n"
            f.write(line)


# ─────────────────────────────────────────────
#  ADMIN — REPORTS
# ─────────────────────────────────────────────

def daily_report():
    print_header("DAILY REPORT")
    today  = datetime.now().strftime("%Y-%m-%d")
    orders = get_all_orders()

    total_earnings = 0
    completed      = 0
    cancelled      = 0
    pending        = 0
    item_count     = {}

    for o in orders:
        if o["date"] == today:
            if o["status"] == "Completed":
                total_earnings += o["total"]
                completed      += 1
                for item in o["items"].split(","):
                    item = item.strip()
                    item_count[item] = item_count.get(item, 0) + 1
            elif o["status"] == "Cancelled":
                cancelled += 1
            elif o["status"] in ("Pending", "Preparing", "Ready"):
                pending += 1

    print(f"\n  Date             : {today}")
    print(f"  Completed Orders : {completed}")
    print(f"  Cancelled Orders : {cancelled}")
    print(f"  Pending/Active   : {pending}")
    print(f"  Total Earnings   : Rs{total_earnings}")

    if item_count:
        most_popular = max(item_count, key=item_count.get)
        print(f"\n  Most Ordered Item: {most_popular} ({item_count[most_popular]} times)")
        print("\n  Item-wise Sales:")
        for item, cnt in sorted(item_count.items(), key=lambda x: -x[1]):
            print(f"    {item:<22} x{cnt}")
    pause()


def weekly_report():
    print_header("EARNINGS HISTORY")
    with open(EARNINGS_FILE, 'r') as f:
        lines = [l.strip() for l in f if l.strip()]

    if not lines:
        print("  No earnings data found.")
        pause()
        return

    print(f"\n  {'Date':<15} {'Earnings':>12}  {'Orders':>8}")
    print("  " + "-" * 38)
    grand_total  = 0
    total_orders = 0
    for line in lines:
        parts = line.split("|")
        if len(parts) == 3:
            print(f"  {parts[0]:<15} Rs{int(parts[1]):>9}  {parts[2]:>8}")
            grand_total  += int(parts[1])
            total_orders += int(parts[2])
    print("  " + "-" * 38)
    print(f"  {'TOTAL':<15} Rs{grand_total:>9}  {total_orders:>8}")
    pause()


def peak_time_report():
    print_header("PEAK HOUR ANALYSIS")
    hours = {}

    with open(LOG_FILE, 'r') as f:
        for line in f:
            if line.strip():
                parts = line.strip().split("|")
                if len(parts) == 4:
                    try:
                        hour = parts[2].split(":")[0]
                        hours[hour] = hours.get(hour, 0) + 1
                    except IndexError:
                        pass

    if not hours:
        print("  No log data available.")
        pause()
        return

    print(f"\n  {'Hour':<10}  {'Orders':>8}  Bar")
    print("  " + "-" * 35)
    for h in sorted(hours.keys()):
        bar = "█" * hours[h]
        print(f"  {h+':00':<10}  {hours[h]:>8}  {bar}")

    peak = max(hours, key=hours.get)
    print(f"\n  Peak Hour: {peak}:00 — {hours[peak]} orders")
    pause()


def search_orders():
    print_header("SEARCH ORDERS")
    print("  Search by: 1.Date  2.Item  3.Status")
    ch = input("  Choice: ").strip()
    orders = get_all_orders()

    if ch == '1':
        date = input("  Enter date (YYYY-MM-DD): ").strip()
        results = [o for o in orders if o["date"] == date]
    elif ch == '2':
        item = input("  Enter item name: ").strip().title()
        results = [o for o in orders if item in o["items"]]
    elif ch == '3':
        status = input("  Enter status: ").strip().title()
        results = [o for o in orders if o["status"] == status]
    else:
        print("  Invalid choice.")
        pause()
        return

    if not results:
        print("  No matching orders found.")
    else:
        print(f"\n  Found {len(results)} order(s):\n")
        for o in results:
            print(f"  ID:{o['id']}  {o['items']}  Rs{o['total']}  [{o['status']}]  {o['date']} {o['time']}")
    pause()


# ─────────────────────────────────────────────
#  ADMIN LOGIN
# ─────────────────────────────────────────────

ADMIN_PASSWORD = "admin123"

def admin_login():
    pwd = input("  Enter admin password: ").strip()
    return pwd == ADMIN_PASSWORD


# ─────────────────────────────────────────────
#  MENUS
# ─────────────────────────────────────────────

def customer_menu():
    while True:
        print_header("CUSTOMER PORTAL")
        print("  1. View Menu")
        print("  2. Place Order")
        print("  3. Track Order")
        print("  4. Cancel Order")
        print("  5. View My Orders")
        print("  6. Back to Main Menu")
        ch = input("\n  Choice: ").strip()

        if   ch == '1': view_menu(); pause()
        elif ch == '2': place_order()
        elif ch == '3': track_order()
        elif ch == '4': cancel_order()
        elif ch == '5': view_my_orders()
        elif ch == '6': break
        else: print("  Invalid choice.")


def admin_menu():
    while True:
        print_header("ADMIN PANEL")
        print("  ── Menu Management ──")
        print("  1. View Menu")
        print("  2. Add Item")
        print("  3. Edit Item")
        print("  4. Remove Item")
        print("  5. Toggle Availability")
        print("\n  ── Order Management ──")
        print("  6. View All Orders")
        print("  7. Update Order Status")
        print("  8. Search Orders")
        print("\n  ── Reports ──")
        print("  9.  Daily Report")
        print("  10. Earnings History")
        print("  11. Peak Hour Analysis")
        print("\n  0. Back to Main Menu")
        ch = input("\n  Choice: ").strip()

        if   ch == '1': admin_view_menu(); pause()
        elif ch == '2': add_menu_item()
        elif ch == '3': edit_menu_item()
        elif ch == '4': remove_menu_item()
        elif ch == '5': toggle_availability()
        elif ch == '6': view_all_orders()
        elif ch == '7': update_status()
        elif ch == '8': search_orders()
        elif ch == '9': daily_report()
        elif ch == '10': weekly_report()
        elif ch == '11': peak_time_report()
        elif ch == '0': break
        else: print("  Invalid choice.")


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

def main():
    ensure_files()
    print(DIVIDER)
    print("    WELCOME TO THE CANTEEN MANAGEMENT SYSTEM")
    print(DIVIDER)

    while True:
        print("\n  1. Admin Login")
        print("  2. Customer")
        print("  3. Exit")
        ch = input("\n  Choice: ").strip()

        if ch == '1':
            print()
            if admin_login():
                print("  ✔ Login successful!")
                admin_menu()
            else:
                print("  ✘ Incorrect password.")

        elif ch == '2':
            customer_menu()

        elif ch == '3':
            print("\n  Thank you! Goodbye.\n")
            break

        else:
            print("  Invalid choice.")


if __name__ == "__main__":
    main()