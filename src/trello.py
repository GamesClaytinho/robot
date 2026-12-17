import re
import httpx
from .config import settings

def credenciais(card_id: str) -> tuple[str, str]:
    r = httpx.get(
        f"https://api.trello.com/1/cards/{card_id}",
        params={"fields": "desc", "key": settings.trello_key,
                "token": settings.trello_token},
        timeout=30,
    )
    r.raise_for_status()
    desc = r.json().get("desc", "")
    user = re.search(r"^\s*(?:usu[aá]rio|login)\s*[:=]\s*(.+?)\s*$", desc, re.I | re.M)
    senha = re.search(r"^\s*senha\s*[:=]\s*(.+?)\s*$", desc, re.I | re.M)
    if not user or not senha:
        raise ValueError("credenciais_nao_encontradas")
    return user.group(1), senha.group(1)