from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthContact(BaseModel):
    name: str = ""
    relation: str = ""
    phone: str = ""


class HealthCard(BaseModel):
    name: str = ""
    age: str = ""
    sex: str = ""
    blood: str = Field(default="", description="Blood group")
    bloodGroup: str | None = None
    dateOfBirth: str | None = None
    height: str = ""
    weight: str = ""
    allergies: str = ""
    conditions: str = ""
    meds: str = ""
    medicines: str | None = None
    surgeries: str = ""
    organDonor: bool = False
    insurerId: str = ""
    policy: str = ""
    policyNumber: str | None = None
    coverageAmount: str | None = None
    abha: str = ""
    doctor: str = ""
    doctorPhone: str = ""
    contacts: list[HealthContact] = Field(default_factory=list)
    created: bool = True

    def normalised(self) -> dict[str, Any]:
        data = self.model_dump()
        data["blood"] = data.get("blood") or data.get("bloodGroup") or ""
        data["bloodGroup"] = data["blood"]
        data["meds"] = data.get("meds") or data.get("medicines") or ""
        data["medicines"] = data["meds"]
        data["policy"] = data.get("policy") or data.get("policyNumber") or ""
        data["policyNumber"] = data["policy"]
        data["created"] = True
        return data


class RankRequest(BaseModel):
    lat: float
    lng: float
    emergency_id: str | None = None
    insurer_id: str | None = None
    require_insurance: bool = False
    require_24x7: bool = False
    required_facility: str | None = None
    max_distance_km: float | None = None
    travel_mode: str | None = "DRIVE"
    enrich_places: bool = True
    city_id: str | None = None
    area_id: str | None = None


class AddressValidateRequest(BaseModel):
    address: str
    region_code: str = "IN"
