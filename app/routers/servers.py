from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from ..database import get_db
from ..models import Server
from ..schemas import ServerCreate, ServerUpdate, ServerResponse
from ..encryption import encrypt, decrypt
from ..ssh_executor import test_connection

router = APIRouter(tags=["servers"])

@router.get("/servers", response_model=List[ServerResponse])
async def get_servers(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Server))
    return result.scalars().all()

@router.get("/servers/{server_id}", response_model=ServerResponse)
async def get_server(server_id: int, db: AsyncSession = Depends(get_db)):
    server = await db.get(Server, server_id)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    return server

@router.post("/servers", response_model=ServerResponse)
async def create_server(server_in: ServerCreate, db: AsyncSession = Depends(get_db)):
    server = Server(
        name=server_in.name,
        host=server_in.host,
        port=server_in.port,
        username=server_in.username,
        auth_type=server_in.auth_type,
        distro=server_in.distro,
        encrypted_password=encrypt(server_in.password) if server_in.password else None,
        encrypted_private_key=encrypt(server_in.private_key) if server_in.private_key else None
    )
    db.add(server)
    await db.commit()
    await db.refresh(server)
    return server

@router.put("/servers/{server_id}", response_model=ServerResponse)
async def update_server(server_id: int, server_in: ServerUpdate, db: AsyncSession = Depends(get_db)):
    server = await db.get(Server, server_id)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    update_data = server_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "password":
            server.encrypted_password = encrypt(value)
        elif field == "private_key":
            server.encrypted_private_key = encrypt(value)
        else:
            setattr(server, field, value)
    
    await db.commit()
    await db.refresh(server)
    return server

@router.delete("/servers/{server_id}")
async def delete_server(server_id: int, db: AsyncSession = Depends(get_db)):
    server = await db.get(Server, server_id)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    await db.delete(server)
    await db.commit()
    return {"message": "Server deleted"}

@router.post("/servers/{server_id}/test")
async def test_server_connection(server_id: int, db: AsyncSession = Depends(get_db)):
    server = await db.get(Server, server_id)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    test_result = await test_connection(server, decrypt)
    if test_result["success"]:
        server.os_info = test_result["os_info"]
        await db.commit()
        return {"success": True, "os_info": test_result["os_info"]}
    else:
        return {"success": False, "error": test_result["error"]}
