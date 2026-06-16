from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.schemas import DashboardStats, RiskAnalysis
from app.services.ai_analysis import get_dashboard_stats, get_risk_analysis

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.get("/dashboard", response_model=DashboardStats)
async def dashboard(hours: int = 24, db: AsyncSession = Depends(get_db)) -> DashboardStats:
    return await get_dashboard_stats(db, hours=hours)


@router.get("/risk", response_model=RiskAnalysis)
async def risk(db: AsyncSession = Depends(get_db)) -> RiskAnalysis:
    return await get_risk_analysis(db)
