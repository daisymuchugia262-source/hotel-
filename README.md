# Hotel Billing System

Multi-item orders, multi-payment support, balance + change, receipts.

## Quick start

    cd backend
    pip install -r requirements.txt
    python scripts/seed_menu.py
    python run.py

Open http://localhost:5000

## Requirements

- Python 3.10+
- Flask, flask-cors, pytest

## Room bookings

Customers can book an available room by choosing a check-in date, number of nights, and check-in time. A booked room is marked unavailable; the guest can change the check-out date and planned time during the stay. On or after the scheduled check-out date, the guest enters the actual check-out time to complete the stay and release the room. Room, menu, table, and inventory lists can be scrolled independently.

## End-to-end example

1. Menu page → add items → cart
2. New Order → place order
3. Billing → pay partial → see balance → pay again → see change
4. Receipts → print view

## Tests

    cd backend
    python -m pytest tests\ -v
