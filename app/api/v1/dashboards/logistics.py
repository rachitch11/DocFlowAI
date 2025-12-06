from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class ShipmentInput(BaseModel):
    bill_of_lading_number: str
    origin: str
    destination: str
    carrier: Optional[str] = None
    estimated_departure: Optional[datetime] = None


class ContainerTracking(BaseModel):
    bill_of_lading_number: str
    status: str  # "in_transit" | "delivered" | "delayed"
    eta: datetime
    hs_code: str
    customs_checklist: List[str]


class LogisticsRequest(BaseModel):
    shipments: List[ShipmentInput]


@router.post("/track-shipments", response_model=List[ContainerTracking])
async def track_shipments(payload: LogisticsRequest) -> List[ContainerTracking]:
    """
    Bill of lading → container tracking + customs checklist.
    CURRENT VERSION: simple deterministic ETA + HS code.
    LATER: integrate with carriers / tracking APIs and HS lookup.
    """
    now = datetime.utcnow()
    results: List[ContainerTracking] = []

    for shipment in payload.shipments:
        base_eta = shipment.estimated_departure or now
        eta = base_eta + timedelta(days=7 + len(shipment.destination) % 5)

        status = "in_transit"
        if eta < now:
            status = "delivered"

        hs_code = f"HS{len(shipment.origin) % 5}{len(shipment.destination) % 7}{len(shipment.bill_of_lading_number) % 9}"

        checklist = [
            "Commercial invoice",
            "Packing list",
            "Bill of lading",
            "Certificate of origin (if required)",
        ]

        results.append(
            ContainerTracking(
                bill_of_lading_number=shipment.bill_of_lading_number,
                status=status,
                eta=eta,
                hs_code=hs_code,
                customs_checklist=checklist,
            )
        )

    return results
