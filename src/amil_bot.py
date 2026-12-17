from pathlib import Path
from playwright.sync_api import sync_playwright
from .config import settings

class PortalBloqueado(Exception):
    """Login recusado, captcha ou 2FA: precisa de ação humana."""

def _logar(page, login: str, senha: str):
    page.goto(settings.amil_url_login)
    campo_user = page.locator("input[name='username']")
    campo_user.wait_for(state="visible")
    campo_user.fill(login)
    page.locator("input[name='password']").fill(senha)

    if page.locator("iframe[src*='recaptcha'], iframe[title*='captcha' i]").count():
        raise PortalBloqueado("captcha")

    page.get_by_role("button", name="Entrar").click()

    # Login OK = o formulário sai da tela. Se continuar lá, falhou.
    try:
        campo_user.wait_for(state="detached", timeout=20_000)
    except PWTimeout:
        raise PortalBloqueado("login_recusado_ou_2fa")

def baixar_boleto(login: str, senha: str, destino: Path, visivel: bool = False) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not visivel, slow_mo=300 if visivel else 0)
        ctx = browser.new_context(accept_downloads=True)
        page = ctx.new_page()
        page.set_default_timeout(30_000)
        try:
            page.goto(settings.amil_url_login)
            page.fill("SELETOR_USUARIO", login)       # TODO: capturar com codegen
            page.fill("SELETOR_SENHA", senha)         # TODO
            page.click("SELETOR_ENTRAR")              # TODO
            page.wait_for_load_state("networkidle")
            # TODO: navegar até financeiro / 2ª via
            with page.expect_download() as dl:
                page.click("SELETOR_BAIXAR_BOLETO")   # TODO
            dl.value.save_as(destino)
            return destino
        finally:
            ctx.close()
            browser.close()