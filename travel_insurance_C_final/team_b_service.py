# team_b_service.py
# B Module: Insurance product catalog + order interface
# Insurance type vocabulary is the alignment axis with A's engine — must match exactly.

from __future__ import annotations
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime


# The 9 insurance types defined by A's engine (must match exactly)
ALL_TYPES = [
    "Flight Delay Insurance",
    "Flight Cancellation Insurance",
    "Aviation Accident Insurance",
    "Baggage Delay Insurance",
    "General Accident Insurance",
    "Travel Medical Insurance",
    "Ski Insurance",
    "Water Sports Insurance",
    "Outdoor Sports Insurance",
]


PRODUCTS: List[Dict[str, Any]] = [
    # ---------- 1. Flight Delay Insurance ----------
    {
        "id": "FLY-DELAY-01",
        "company": "PICC",
        "name": "Flight Delay Basic",
        "type": "Flight Delay Insurance",
        "price": 12.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "Pays from 2-hour delay",
        "coverage": ["Flight delay allowance"],
        "exclusions": ["Delays caused by the passenger's own reasons"],
        "claim_conditions": ["Boarding pass or e-itinerary", "Airline delay certificate"],
        "effective_time": "Effective 24 hours before departure",
        "scenarios": ["Flight"],
        "amount": 300,
        "coverage_options": [
            {"label": "CNY 300 allowance", "price": 12, "amount": 300},
            {"label": "CNY 500 allowance", "price": 20, "amount": 500},
        ],
    },
    {
        "id": "FLY-DELAY-02",
        "company": "Ping An",
        "name": "Flight Delay Plus",
        "type": "Flight Delay Insurance",
        "price": 25.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "Pays from 2-hour delay",
        "coverage": ["Flight delay allowance", "Cancelled flight compensation"],
        "exclusions": ["Flight changes known to the passenger in advance"],
        "claim_conditions": ["Boarding pass", "Airline certificate"],
        "effective_time": "Effective 24 hours before departure",
        "scenarios": ["Flight"],
        "amount": 500,
        "coverage_options": [
            {"label": "CNY 500 allowance", "price": 25, "amount": 500},
            {"label": "CNY 1,000 allowance", "price": 42, "amount": 1000},
        ],
    },

    # ---------- 2. Flight Cancellation Insurance ----------
    {
        "id": "FLY-CANCEL-01",
        "company": "Huatai Insurance",
        "name": "Flight Cancellation Cover",
        "type": "Flight Cancellation Insurance",
        "price": 18.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "None",
        "coverage": ["Rebooking and accommodation losses from flight cancellation"],
        "exclusions": ["Cancellation initiated by the passenger"],
        "claim_conditions": ["Airline cancellation certificate", "Proof of expenses paid"],
        "effective_time": "Effective immediately after purchase",
        "scenarios": ["Flight"],
        "amount": 1000,
        "coverage_options": [
            {"label": "Up to CNY 1,000", "price": 18, "amount": 1000},
            {"label": "Up to CNY 3,000", "price": 35, "amount": 3000},
        ],
    },

    # ---------- 3. Aviation Accident Insurance ----------
    {
        "id": "FLY-ACC-01",
        "company": "PICC",
        "name": "Aviation Accident Basic",
        "type": "Aviation Accident Insurance",
        "price": 15.0,
        "medical_coverage": 0,
        "death_coverage": 500000,
        "deductible": "None",
        "coverage": ["Aviation accident death", "Aviation accident disability"],
        "exclusions": ["War and terrorist acts"],
        "claim_conditions": ["Death certificate or disability assessment"],
        "effective_time": "Effective upon boarding",
        "scenarios": ["Flight"],
    },
    {
        "id": "FLY-ACC-02",
        "company": "Ping An",
        "name": "Aviation Accident Plus",
        "type": "Aviation Accident Insurance",
        "price": 28.0,
        "medical_coverage": 0,
        "death_coverage": 1000000,
        "deductible": "None",
        "coverage": ["Aviation accident death", "Aviation accident disability"],
        "exclusions": ["War and terrorist acts"],
        "claim_conditions": ["Death certificate or disability assessment"],
        "effective_time": "Effective upon boarding",
        "scenarios": ["Flight"],
    },

    # ---------- 4. Baggage Delay Insurance ----------
    {
        "id": "BAG-01",
        "company": "China Continent",
        "name": "Baggage Delay Basic",
        "type": "Baggage Delay Insurance",
        "price": 15.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "CNY 200",
        "coverage": ["Checked baggage delay", "Checked baggage loss"],
        "exclusions": ["Cash, documents and valuables excluded"],
        "claim_conditions": ["Airline baggage incident report"],
        "effective_time": "Effective on travel day",
        "scenarios": ["Flight"],
        "coverage_options": [
            {"label": "CNY 3,000 coverage", "price": 15},
            {"label": "CNY 5,000 coverage", "price": 25},
        ],
    },
    {
        "id": "BAG-02",
        "company": "Huatai Insurance",
        "name": "Baggage Delay Plus",
        "type": "Baggage Delay Insurance",
        "price": 28.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "CNY 100",
        "coverage": ["Checked baggage delay", "Checked baggage loss", "Theft of carry-on items"],
        "exclusions": ["Valuables must be declared separately"],
        "claim_conditions": ["Baggage incident report", "Police receipt"],
        "effective_time": "Effective on travel day",
        "scenarios": ["Flight"],
    },

    # ---------- 5. General Accident Insurance ----------
    {
        "id": "GEN-ACC-01",
        "company": "Sunshine Insurance",
        "name": "General Accident Basic",
        "type": "General Accident Insurance",
        "price": 18.0,
        "medical_coverage": 20000,
        "death_coverage": 200000,
        "deductible": "CNY 100",
        "coverage": ["Accidental death", "Accidental disability", "Accidental medical care"],
        "exclusions": ["High-risk sports excluded", "Pre-existing conditions excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Disability assessment if applicable"],
        "effective_time": "Effective from midnight next day",
        "scenarios": ["General travel", "Flight", "High-Speed Rail", "Self-Drive"],
    },
    {
        "id": "GEN-ACC-02",
        "company": "Ping An",
        "name": "General Accident Plus",
        "type": "General Accident Insurance",
        "price": 32.0,
        "medical_coverage": 50000,
        "death_coverage": 500000,
        "deductible": "None",
        "coverage": ["Accidental death", "Accidental disability", "Accidental medical care", "Burns"],
        "exclusions": ["High-risk sports excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Disability assessment"],
        "effective_time": "Effective from midnight next day",
        "scenarios": ["General travel", "Flight", "Self-Drive"],
    },

    # ---------- 6. Travel Medical Insurance ----------
    {
        "id": "MED-01",
        "company": "Taikang Online",
        "name": "Travel Medical Basic",
        "type": "Travel Medical Insurance",
        "price": 20.0,
        "medical_coverage": 50000,
        "death_coverage": 100000,
        "deductible": "CNY 100",
        "coverage": ["Accidental medical care", "Acute illness care", "Outpatient and inpatient"],
        "exclusions": ["Pre-existing conditions excluded", "High-risk sports excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Itemized bill"],
        "effective_time": "Effective from midnight next day",
        "scenarios": ["General travel", "City Sightseeing"],
        "coverage_options": [
            {"label": "CNY 50,000 medical", "medical_coverage": 50000, "price": 20},
            {"label": "CNY 100,000 medical", "medical_coverage": 100000, "price": 32},
        ],
    },
    {
        "id": "MED-02",
        "company": "ZhongAn",
        "name": "Travel Medical Plus",
        "type": "Travel Medical Insurance",
        "price": 35.0,
        "medical_coverage": 200000,
        "death_coverage": 300000,
        "deductible": "None",
        "coverage": ["Accidental medical care", "Acute illness care", "Hospitalization allowance"],
        "exclusions": ["Pre-existing conditions excluded", "Pregnancy-related excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Medical invoice"],
        "effective_time": "Effective from midnight next day",
        "scenarios": ["General travel", "Hiking"],
        "coverage_options": [
            {"label": "CNY 200,000 medical", "medical_coverage": 200000, "price": 35},
            {"label": "CNY 500,000 medical", "medical_coverage": 500000, "price": 58},
        ],
    },

    # ---------- 7. Ski Insurance ----------
    {
        "id": "SKI-01",
        "company": "Sunshine Insurance",
        "name": "Ski Accident Basic",
        "type": "Ski Insurance",
        "price": 22.0,
        "medical_coverage": 50000,
        "death_coverage": 200000,
        "deductible": "CNY 100",
        "coverage": ["Ski accident medical care", "Fracture allowance"],
        "exclusions": ["Professional competitions excluded", "Skiing under influence excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Incident report"],
        "effective_time": "Effective from midnight next day",
        "scenarios": ["Skiing", "Ice Skating", "Snowmobiling"],
        "coverage_options": [
            {"label": "CNY 50,000 medical", "medical_coverage": 50000, "price": 22},
            {"label": "CNY 100,000 medical", "medical_coverage": 100000, "price": 38},
        ],
    },
    {
        "id": "SKI-02",
        "company": "Ping An",
        "name": "Premium Ski Protection",
        "type": "Ski Insurance",
        "price": 48.0,
        "medical_coverage": 100000,
        "death_coverage": 500000,
        "deductible": "None",
        "coverage": ["Ski accident medical care", "Accidental death/disability", "Emergency medical transfer", "Ski equipment damage"],
        "exclusions": ["Professional competitions excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Ski equipment purchase receipt"],
        "effective_time": "Effective immediately after purchase",
        "scenarios": ["Skiing", "Ski resort activities"],
        "coverage_options": [
            {"label": "CNY 100,000 medical", "medical_coverage": 100000, "price": 48},
            {"label": "CNY 300,000 medical", "medical_coverage": 300000, "price": 88},
        ],
    },

    # ---------- 8. Water Sports Insurance ----------
    {
        "id": "WATER-01",
        "company": "ZhongAn",
        "name": "Water Sports Accident Cover",
        "type": "Water Sports Insurance",
        "price": 28.0,
        "medical_coverage": 80000,
        "death_coverage": 300000,
        "deductible": "CNY 100",
        "coverage": ["Water sports accident medical care", "Accidental death/disability"],
        "exclusions": ["Professional competitions excluded", "Unsupervised activities without certified instructors excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Activity proof"],
        "effective_time": "Effective from midnight next day",
        "scenarios": ["Diving", "Surfing", "Swimming", "River Rafting"],
    },

    # ---------- 9. Outdoor Sports Insurance ----------
    {
        "id": "OUTDOOR-01",
        "company": "Allianz",
        "name": "Outdoor Sports Accident Cover",
        "type": "Outdoor Sports Insurance",
        "price": 25.0,
        "medical_coverage": 50000,
        "death_coverage": 300000,
        "deductible": "CNY 100",
        "coverage": ["Outdoor sports accident medical care", "Accidental death/disability", "Emergency rescue"],
        "exclusions": ["Professional competitions excluded", "Unsupervised activities without certified instructors excluded"],
        "claim_conditions": ["Hospital diagnosis certificate", "Activity proof"],
        "effective_time": "Effective from midnight next day",
        "scenarios": ["Mountain Climbing", "Hiking", "Rock Climbing", "Bungee Jumping", "Cycling", "Camping"],
    },
]


def get_products(required_types: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    Product query interface.
    - required_types: optional, filter by insurance type (must use exactly the same names as A's needs)
    """
    if not required_types:
        return [p.copy() for p in PRODUCTS]
    return [p.copy() for p in PRODUCTS if p.get("type") in required_types]


def create_order(selected_products: List[Dict[str, Any]], trip_info: Dict[str, Any]) -> Dict[str, Any]:
    """
    Order creation interface (checkout for the demo).
    Returns: order_id, policy_id, status, total_price, start_date, end_date, products
    """
    if not selected_products:
        raise ValueError("selected_products cannot be empty")

    total = 0.0
    for p in selected_products:
        try:
            total += float(p.get("price", 0))
        except (TypeError, ValueError):
            pass

    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    order_id = f"ORD-{ts}-{uuid.uuid4().hex[:6].upper()}"
    policy_id = f"POL-{ts}-{uuid.uuid4().hex[:6].upper()}"

    return {
        "order_id": order_id,
        "policy_id": policy_id,
        "status": "Active",
        "total_price": round(total, 2),
        "start_date": trip_info.get("start_date"),
        "end_date": trip_info.get("end_date"),
        "products": selected_products,
    }


# ====================== Local quick self-test ======================
if __name__ == "__main__":
    print(f"Total products: {len(PRODUCTS)}")
    types = sorted({p["type"] for p in PRODUCTS})
    print(f"Types covered ({len(types)}): {types}")
    print("All 9 types covered:", set(types) == set(ALL_TYPES))

    print("\n=== Flight-related 4 types ===")
    plane = get_products(["Flight Delay Insurance", "Flight Cancellation Insurance",
                          "Aviation Accident Insurance", "Baggage Delay Insurance"])
    print(f"Filtered {len(plane)} products")

    print("\n=== Sample checkout (budget ~CNY 100) ===")
    demo_trip = {"start_date": "2027-01-01", "end_date": "2027-01-05",
                 "transport": ["Flight"], "activities": ["Skiing"]}
    selected = [PRODUCTS[0], PRODUCTS[2], PRODUCTS[3], PRODUCTS[5],
                PRODUCTS[7], PRODUCTS[9], PRODUCTS[11]]
    order = create_order(selected, demo_trip)
    print(f"Total: {order['total_price']} CNY")
    print(order)
