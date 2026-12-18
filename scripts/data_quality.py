"""Regenerate real stored-data quality reports; does not acquire data."""
from pathlib import Path
import sys,json,runpy
from sqlalchemy import select,func
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.repositories.database import engine
from app.repositories import tables as t
from app.schemas.contracts import WeatherResponse
with engine().connect() as c:
    snapshots=[WeatherResponse.model_validate(r) for r in c.execute(select(t.weather.c.payload)).scalars()]
    price_count=c.scalar(select(func.count()).select_from(t.prices))
text='# Stored weather quality\n\nMeasured from existing PostgreSQL snapshots. No acquisition performed.\n\n'
text+='| Snapshot | Points | Valid start | Valid end |\n|---|---|---|---|\n'
for s in snapshots:text+=f'| {s.snapshot_id} | {len(s.points)} | {s.points[0].valid_at} | {s.points[-1].valid_at} |\n'
text+='\nAll persisted points pass the response schema. Weather values are forecast/reanalysis model outputs; snapshot validity periods can overlap. Provider issue time is not asserted.\n'
(ROOT/'docs/DATA_QUALITY_WEATHER_STAGE3.md').write_text(text,encoding='utf-8')
if price_count:
    from mandi_readiness import run
    run()
    runpy.run_path(str(ROOT/'scripts/historical_report.py'),run_name='__main__')
else:(ROOT/'docs/DATA_QUALITY_REPORT.md').write_text(text+'\nNo mandi records acquired. Forecasting is not ready.\n',encoding='utf-8')
