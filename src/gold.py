from datetime import date

CONCLUIDOS = {"BAIXADO"}

def chave(card_id: str, venc: str) -> str:
    return f"{card_id}|{venc}"

def montar_fila(silver: list[dict], status: dict, hoje: date, antecedencia: int) -> list[dict]:
    fila = []
    for r in silver:
        try:
            venc = date.fromisoformat(str(r["vencimento"]))
        except ValueError:
            continue
        if not (0 <= (venc - hoje).days <= antecedencia):
            continue
        if status.get(chave(r["card_id"], r["vencimento"]), {}).get("status") in CONCLUIDOS:
            continue
        fila.append(r)
    return fila