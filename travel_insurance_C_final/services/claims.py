"""Claim records for the demo flow: stores material filenames only, never file contents."""

from datetime import datetime
from uuid import uuid4


def create_claim(policy_id, claim_type, description, event_date, location,
                 materials, mode="Assisted claim"):
    # Demo claim reference; real adjudication belongs to the insurer's system.
    return {
        "claim_id": f"CLM-{datetime.now():%Y%m%d}-{uuid4().hex[:6].upper()}",
        "policy_id": policy_id,
        "claim_type": claim_type,
        "description": description,
        "event_date": str(event_date),
        "location": location,
        "materials": materials,
        "mode": mode,
        "status": "Under review by the insurer",
        "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
