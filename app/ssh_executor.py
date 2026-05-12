import paramiko
import asyncio
from io import StringIO
from .models import Server

async def execute_command(server: Server, command: str, decrypt_fn) -> dict:
    """
    Executes a command via SSH on the given server.
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_execute, server, command, decrypt_fn)

def _sync_execute(server: Server, command: str, decrypt_fn) -> dict:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        password = None
        if server.auth_type == 'password':
            password = decrypt_fn(server.encrypted_password)
            client.connect(server.host, port=server.port, username=server.username, password=password, timeout=10)
        else:
            private_key_str = decrypt_fn(server.encrypted_private_key)
            password = decrypt_fn(server.encrypted_password) if server.encrypted_password else None
            key_file = StringIO(private_key_str)
            
            # Try RSA first, then Ed25519
            try:
                pkey = paramiko.RSAKey.from_private_key(key_file, password=password)
            except paramiko.ssh_exception.SSHException:
                key_file.seek(0)
                try:
                    pkey = paramiko.Ed25519Key.from_private_key(key_file, password=password)
                except Exception as e:
                    # Fallback to a generic loader if possible, or re-raise
                    raise Exception(f"Could not load private key: {str(e)}")

            client.connect(server.host, port=server.port, username=server.username, pkey=pkey, timeout=10)
        
        # Handle sudo: if command uses sudo, ensure it uses -S for stdin password
        exec_cmd = command
        is_sudo = "sudo " in command
        if is_sudo and password:
            # Prepend sudo -S and a blank prompt to the command
            # We replace 'sudo ' with 'sudo -S -p "" ' to handle the password prompt
            exec_cmd = command.replace("sudo ", "sudo -S -p '' ", 1)

        stdin, stdout, stderr = client.exec_command(exec_cmd, timeout=30)
        
        if is_sudo and password:
            stdin.write(password + '\n')
            stdin.flush()

        out = stdout.read().decode('utf-8')
        err = stderr.read().decode('utf-8')
        exit_code = stdout.channel.recv_exit_status()
        
        # Clean up sudo password prompt from output if it leaked (rare with -p '')
        return {"stdout": out, "stderr": err, "exit_code": exit_code}
    except Exception as e:
        return {"stdout": "", "stderr": str(e), "exit_code": -1}
    finally:
        client.close()

async def test_connection(server: Server, decrypt_fn) -> dict:
    """Test SSH connectivity, cache OS info."""
    cmd = "uname -a && cat /etc/os-release 2>/dev/null"
    result = await execute_command(server, cmd, decrypt_fn)
    if result["exit_code"] == 0:
        return {"success": True, "os_info": result["stdout"], "error": ""}
    else:
        return {"success": False, "os_info": "", "error": result["stderr"]}
