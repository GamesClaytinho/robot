import gspread
from datetime import datetime
from .config import settings
from .gold import chave

CAB = ["chave", "card_id", "nome_cliente", "vencimento",
       "status", "detalhe", "atualizado_em"]

class Planilha:
    def __init__(self):
        gc = gspread.service_account(filename=settings.google_sa_file)
        self.ss = gc.open_by_key(settings.planilha_id)
        try:
            self.ws = self.ss.worksheet("status_boletos")
        except gspread.WorksheetNotFound:
            self.ws = self.ss.add_worksheet("status_boletos", rows=1000, cols=len(CAB))
        self._linhas: dict[str, int] = {}
        self._proxima = 2

    def ler_silver(self) -> list[dict]:
        return self.ss.worksheet("silver_atual").get_all_records()

    def ler_status(self) -> dict:
        valores = self.ws.get_all_values()
        if not valores:
            self.ws.append_row(CAB)
            return {}
        regs = self.ws.get_all_records()
        out = {}
        for i, r in enumerate(regs, start=2):
            out[r["chave"]] = r
            self._linhas[r["chave"]] = i
        self._proxima = len(valores) + 1
        return out

    def set_status(self, cli: dict, status: str, detalhe: str = ""):
        k = chave(cli["card_id"], cli["vencimento"])
        linha = [k, cli["card_id"], cli["nome_cliente"], str(cli["vencimento"]),
                 status, detalhe[:200], datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        if k in self._linhas:
            n = self._linhas[k]
            self.ws.update(range_name=f"A{n}:G{n}", values=[linha],
                           value_input_option="RAW")
        else:
            n = self._proxima
            self.ws.update(range_name=f"A{n}:G{n}", values=[linha],
                           value_input_option="RAW")
            self._linhas[k] = n
            self._proxima += 1