#!/usr/bin/env python3
"""
Creates the backend/ and frontend/ project structure.

Usage:
    python create_structure.py              # creates in the current directory
    python create_structure.py my_project   # creates inside ./my_project
"""

import sys
from pathlib import Path

F = None  # marker for "this is a file"

STRUCTURE = {
    "backend": {
        "app": {
            "__init__.py": F,
            "main.py": F,
            "config.py": F,
            "core": {
                "__init__.py": F,
                "security.py": F,
                "permissions.py": F,
                "exceptions.py": F,
                "logging.py": F,
            },
            "database": {
                "__init__.py": F,
                "connection.py": F,
                "base.py": F,
                "session.py": F,
            },
            "models": {
                name: F
                for name in [
                    "user.py", "customer.py", "employee.py", "order.py",
                    "order_item.py", "invoice.py", "payment.py", "menu.py",
                    "table.py", "room.py", "inventory.py", "supplier.py",
                    "complaint.py", "audit_log.py",
                ]
            },
            "schemas": {
                name: F
                for name in [
                    "auth.py", "customer.py", "employee.py", "order.py",
                    "invoice.py", "payment.py", "inventory.py", "table.py",
                    "room.py", "complaint.py",
                ]
            },
            "api": {
                "__init__.py": F,
                "v1": {
                    "router.py": F,
                    "endpoints": {
                        name: F
                        for name in [
                            "auth.py", "dashboard.py", "customers.py",
                            "employees.py", "orders.py", "invoices.py",
                            "payments.py", "menu.py", "tables.py", "rooms.py",
                            "inventory.py", "suppliers.py", "complaints.py",
                            "reports.py",
                        ]
                    },
                },
            },
            "services": {
                name: F
                for name in [
                    "auth_service.py", "customer_service.py",
                    "order_service.py", "billing_service.py",
                    "payment_service.py", "inventory_service.py",
                    "table_service.py", "room_service.py",
                    "complaint_service.py", "report_service.py",
                ]
            },
            "repositories": {
                name: F
                for name in [
                    "customer_repository.py", "order_repository.py",
                    "invoice_repository.py", "payment_repository.py",
                    "inventory_repository.py",
                ]
            },
            "websocket": {"manager.py": F, "events.py": F},
            "utils": {
                "receipt_generator.py": F,
                "invoice_generator.py": F,
                "validators.py": F,
                "date_utils.py": F,
            },
            "tasks": {"stock_alerts.py": F, "expiry_checker.py": F},
        },
        "migrations": {},
        "tests": {},
        "requirements.txt": F,
        "alembic.ini": F,
        ".env": F,
        ".env.example": F,
        "run.py": F,
    },
    "frontend": {
        "index.html": F,
        "pages": {
            "auth": {"login.html": F},
            "dashboard": {"dashboard.html": F},
            "customers": {
                "check-in.html": F,
                "check-out.html": F,
                "customer-list.html": F,
                "customer-history.html": F,
            },
            "orders": {
                "new-order.html": F,
                "live-orders.html": F,
                "kitchen-orders.html": F,
                "bar-orders.html": F,
                "order-history.html": F,
            },
            "billing": {
                "billing.html": F,
                "invoices.html": F,
                "payments.html": F,
                "receipts.html": F,
            },
            "tables": {"table-management.html": F, "table-pricing.html": F},
            "rooms": {
                "room-management.html": F,
                "room-bookings.html": F,
                "room-pricing.html": F,
            },
            "inventory": {
                "stock-dashboard.html": F,
                "stock-in.html": F,
                "stock-out.html": F,
                "stock-levels.html": F,
                "stock-expiry.html": F,
                "suppliers.html": F,
            },
            "menu": {
                "food-menu.html": F,
                "drinks-menu.html": F,
                "menu-management.html": F,
            },
            "staff": {
                "staff-list.html": F,
                "attendance.html": F,
                "staff-performance.html": F,
            },
            "complaints": {
                "complaint-list.html": F,
                "complaint-details.html": F,
            },
            "reports": {
                "sales-reports.html": F,
                "stock-reports.html": F,
                "financial-reports.html": F,
            },
            "settings": {
                "users.html": F,
                "roles.html": F,
                "system-settings.html": F,
            },
        },
        "components": {
            name: F
            for name in [
                "sidebar.html", "navbar.html", "footer.html",
                "modal.html", "notification.html", "loader.html",
            ]
        },
        "css": {"input.css": F, "output.css": F},
        "js": {
            "config": {"api-config.js": F},
            "services": {
                name: F
                for name in [
                    "api.js", "auth.js", "customer.js", "orders.js",
                    "billing.js", "payments.js", "inventory.js",
                ]
            },
            "components": {
                name: F
                for name in [
                    "sidebar.js", "navbar.js", "modal.js", "notifications.js",
                ]
            },
            "pages": {
                name: F
                for name in [
                    "dashboard.js", "check-in.js", "check-out.js",
                    "orders.js", "billing.js", "inventory.js",
                ]
            },
            "websocket": {"connection.js": F},
            "utils": {
                "formatter.js": F,
                "validators.js": F,
                "notifications.js": F,
            },
        },
        "assets": {"images": {}, "icons": {}, "logo": {}},
        "tailwind.config.js": F,
        "package.json": F,
    },
}


def build(base: Path, tree: dict, counts: dict) -> None:
    """Recursively create directories and empty files."""
    for name, content in tree.items():
        path = base / name
        if content is F:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                path.touch()
                counts["files"] += 1
        else:
            path.mkdir(parents=True, exist_ok=True)
            counts["dirs"] += 1
            build(path, content, counts)


def main() -> None:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    root.mkdir(parents=True, exist_ok=True)

    counts = {"dirs": 0, "files": 0}
    build(root, STRUCTURE, counts)

    print(f"Done! Created {counts['dirs']} folders and {counts['files']} files in:")
    print(f"  {root.resolve()}")


if __name__ == "__main__":
    main()