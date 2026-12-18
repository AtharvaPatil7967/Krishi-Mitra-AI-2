from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, SecretStr, model_validator

from app.schemas.contracts import Contract

Name = Annotated[str, Field(min_length=1, max_length=100)]
Region = Annotated[str, Field(min_length=1, max_length=80)]
DisplayName = Annotated[str, Field(min_length=1, max_length=80)]
Area = Annotated[Decimal, Field(gt=0, le=1_000_000_000, max_digits=16, decimal_places=6)]
SquareMetres = Annotated[Decimal, Field(gt=0, le=10_000_000_000_000, max_digits=20, decimal_places=6)]
Language = Literal['en', 'hi', 'mr']
Unit = Literal['ha', 'acre', 'm2']
Crop = Literal['tomato', 'potato', 'onion', 'cabbage', 'brinjal']
Stage = Literal['unknown', 'sown', 'seedling', 'vegetative', 'flowering', 'fruiting', 'harvest']
Status = Literal['planned', 'active', 'completed', 'archived']
Notes = Annotated[str, Field(max_length=500)]


class Credentials(Contract):
    username: str = Field(pattern=r'^[A-Za-z0-9][A-Za-z0-9._-]{2,39}$')
    password: SecretStr = Field(min_length=12, max_length=128)


class Registration(Credentials):
    display_name: DisplayName
    language: Language = 'en'


class Acknowledgement(Contract):
    message: str


class ProfileFields(Contract):
    display_name: DisplayName
    language: Language = 'en'
    state: Region | None = None
    district: Region | None = None


class Revision(Contract):
    revision: int = Field(ge=1, le=2_147_483_646, strict=True)


class ProfileEdit(ProfileFields, Revision):
    pass


class Stamp(Contract):
    id: UUID
    revision: int
    created_at: datetime
    updated_at: datetime


class Account(ProfileFields, Stamp):
    username: str


class FarmFields(Contract):
    name: Name
    state: Region | None = None
    district: Region | None = None
    locality: Region | None = None
    area: Area
    area_unit: Unit


class FarmEdit(FarmFields, Revision):
    pass


class Farm(FarmFields, Stamp):
    area_m2: Decimal
    archived: bool


class PlotFields(Contract):
    name: Name
    area: Area
    area_unit: Unit
    soil: str | None = Field(default=None, max_length=120)
    irrigation: Region | None = None
    notes: Notes | None = None


class PlotEdit(PlotFields, Revision):
    pass


class Plot(PlotFields, Stamp):
    farm_id: UUID
    area_m2: Decimal
    archived: bool


class CycleFields(Contract):
    crop: Crop
    variety: Region | None = None
    sowing_date: date = Field(ge=date(1900,1,1), le=date(2100,12,31))
    expected_harvest_date: date | None = Field(default=None, le=date(2100,12,31))
    stage: Stage = 'unknown'
    cultivated_area_m2: SquareMetres | None = None
    notes: Notes | None = None

    @model_validator(mode='after')
    def chronology(self):
        if self.expected_harvest_date and self.expected_harvest_date < self.sowing_date:
            raise ValueError('Expected harvest must be on or after sowing.')
        return self


class CycleCreate(CycleFields):
    status: Literal['planned', 'active'] = 'planned'


class CycleEdit(CycleFields, Revision):
    status: Status


class Cycle(CycleFields, Stamp):
    plot_id: UUID
    status: Status
    completed_on: date | None
    age_days: int | None
    age_as_of: date


class Overview(Contract):
    profile: Account
    farms: list[Farm]
    recorded_area_m2: Decimal
    plot_count: int
    current_cycle_count: int
    current_cycles: list[Cycle]
    completed_cycle_count: int
    recent_completed_cycles: list[Cycle]


class ContextProvenance(Contract):
    profile: Literal['farmer_reported'] = 'farmer_reported'
    geography: Literal['farmer_reported'] = 'farmer_reported'
    area_m2: Literal['derived_from_farmer_reported_area'] = 'derived_from_farmer_reported_area'
    crop_and_stage: Literal['farmer_reported'] = 'farmer_reported'
    age_days: Literal['derived_from_recorded_sowing_date'] = 'derived_from_recorded_sowing_date'
    null_fields: Literal['missing_or_not_applicable'] = 'missing_or_not_applicable'


class OwnedFarmContext(Contract):
    profile: ProfileFields
    farm: Farm
    plot: Plot | None = None
    cycle: Cycle | None = None
    provenance: ContextProvenance = Field(default_factory=ContextProvenance)
