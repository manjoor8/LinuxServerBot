from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..models import Server, AuditLog
from ..schemas import AgentRequest, AgentResponse
from ..llm_agent import process_request
from ..ssh_executor import execute_command
from ..security import validate_command
from ..encryption import decrypt

router = APIRouter(tags=["agent"])

@router.post("/agent/execute", response_model=AgentResponse)
async def execute_agent_request(req: AgentRequest, db: AsyncSession = Depends(get_db)):
    server = await db.get(Server, req.server_id)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    # Get OS info if missing
    os_info = server.os_info or "Unknown Linux"
    
    # Process with LLM
    llm_result = await process_request(req.prompt, os_info, server.distro)
    
    commands = llm_result.get("commands", [])
    if not commands and "command" in llm_result:
        commands = [llm_result["command"]] if isinstance(llm_result["command"], str) else llm_result["command"]
    
    explanation = llm_result.get("explanation", "Processing...")
    tokens = llm_result.get("tokens_used", 0)
    
    if not commands and llm_result.get("commands") is None:
        explanation = f"Agent failed to generate commands. LLM response: {json.dumps(llm_result)}"
    
    executed_commands = []
    blocked_commands = []
    all_output = []
    final_status = "success"
    
    for cmd in commands:
        is_safe, reason = validate_command(cmd)
        if not is_safe:
            blocked_commands.append(cmd)
            final_status = "blocked"
            all_output.append(f"BLOCKED: {reason}")
            continue
        
        executed_commands.append(cmd)
        ssh_result = await execute_command(server, cmd, decrypt)
        
        cmd_out = f"$ {cmd}\n{ssh_result['stdout']}"
        if ssh_result['stderr']:
            cmd_out += f"\nSTDERR: {ssh_result['stderr']}"
        
        all_output.append(cmd_out)
        
        if ssh_result['exit_code'] != 0:
            final_status = "error"
    
    # Create Audit Log
    log = AuditLog(
        server_id=server.id,
        server_name=server.name,
        user_prompt=req.prompt,
        generated_command="\n".join(commands),
        command_output="\n---\n".join(all_output),
        status=final_status,
        llm_tokens_used=tokens
    )
    db.add(log)
    await db.commit()
    
    return AgentResponse(
        commands=commands,
        explanation=explanation,
        output="\n---\n".join(all_output),
        status=final_status,
        blocked_commands=blocked_commands
    )
