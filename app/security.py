import re

BLOCKED_PATTERNS = [
    r'\brm\s+(-[a-zA-Z]*f[a-zA-Z]*\s+)?/',       # rm -rf /
    r'\bmkfs\b',                                    # format disk
    r'\bdd\b\s+.*of=/',                             # dd overwrite disk
    r':\(\)\s*\{.*\|.*&\s*\}\s*;',                  # fork bomb
    r'\bshutdown\b',
    r'\breboot\b',
    r'\bhalt\b',
    r'\bpoweroff\b',
    r'\binit\s+0\b',
    r'\bsystemctl\s+(stop|disable)\s+(sshd|ssh|networking|network|firewalld)',
    r'\biptables\s+-F\b',                           # flush firewall
    r'\bchmod\s+000\s+/',                            # remove all perms on /
    r'\bchown\s+-R\s+.*\s+/\s*$',                   # recursive chown /
    r'\b>\s*/dev/sd',                                # overwrite disk device
    r'\bwget\b.*\|\s*(ba)?sh',                       # pipe url to shell
    r'\bcurl\b.*\|\s*(ba)?sh',
    r'\buserdel\b',
    r'\bpasswd\b',
    r'\bvisudo\b',
    r'\b/etc/shadow\b',                              # access shadow file
    r'\b/etc/passwd\b.*>',                           # overwrite passwd
]

def validate_command(command: str) -> tuple[bool, str]:
    """Check command against all blocked patterns.
    Returns (True, "") if safe, (False, "reason") if blocked."""
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, command, re.IGNORECASE):
            return False, f"Command contains blocked pattern: {pattern}"
    return True, ""

def sanitize_for_llm(data: dict) -> dict:
    """Remove keys containing: password, key, secret, token, credential."""
    sensitive_keywords = ['password', 'key', 'secret', 'token', 'credential']
    sanitized = {}
    for k, v in data.items():
        if any(keyword in k.lower() for keyword in sensitive_keywords):
            continue
        sanitized[k] = v
    return sanitized
