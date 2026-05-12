from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Optional
from ..database import get_db
from ..models import AuditLog
from ..schemas import AuditLogResponse

router = APIRouter(tags=["logs"])

@router.get("/logs", response_model=List[AuditLogResponse])
async def get_logs(
    server_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(50),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db)
):
    query = select(AuditLog)
    if server_id:
        query = query.where(AuditLog.server_id == server_id)
    if status:
        query = query.where(AuditLog.status == status)
    
    query = query.order_by(desc(AuditLog.created_at)).limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/logs/{log_id}", response_model=AuditLogResponse)
async def get_log(log_id: int, db: AsyncSession = Depends(get_db)):
    log = await db.get(AuditLog, log_id)
    return log
