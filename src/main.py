import argparse
import logging
from datetime import date
from pathlib import Path

from .config import settings
from .sheets import Planilha
from .gold import montar_fila
from . import trello, amil_bot

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("robo")

def processar(plan: Planilha, cli: dict, visivel: bool):
    plan.set_status(cli, "EM_ANDAMENTO")
    login, senha = trello.credenciais(cli["card_id"])
    destino = Path("downloads") / cli["card_id"] / f"boleto_{cli['vencimento']}.pdf"
    amil_bot.baixar_boleto(login, senha, destino, visivel)
    plan.set_status(cli, "BAIXADO", detalhe=str(destino))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0, help="processa só N clientes (teste)")
    ap.add_argument("--visivel", action="store_true", help="abre o navegador")
    args = ap.parse_args()

    plan = Planilha()
    status = plan.ler_status()
    fila = montar_fila(plan.ler_silver(), status, date.today(), settings.dias_antecedencia)
    if args.limite:
        fila = fila[: args.limite]
    log.info("Fila do dia: %d", len(fila))

    ok = erro = 0
    for cli in fila:
        try:
            processar(plan, cli, args.visivel)
            ok += 1
        except Exception as e:
            erro += 1
            plan.set_status(cli, "ERRO", detalhe=type(e).__name__)
            log.error("Falha no card %s: %s", cli["card_id"], type(e).__name__)
    log.info("Fim: %d BAIXADO, %d ERRO", ok, erro)

if __name__ == "__main__":
    main()