"""Garde les démos Streamlit Community Cloud éveillées.

Ouvre chaque app dans un vrai navigateur headless (un simple curl ne compte pas
comme une visite pour Streamlit) et clique sur « Yes, get this app back up! »
si l'app est en veille.
"""
import sys
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

APPS = [
    "https://maintenance-predictive-medico.streamlit.app/",
    "https://energy-data-scientist-mdz2vr9ozqxhey3t5nprkh.streamlit.app/",
    "https://energy-data-scientist-kbqch4dr9lgc3aypv3kmgx.streamlit.app/",
]

WAKE_BUTTON = "button:has-text('get this app back up')"


def wake(page, url: str) -> str:
    page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    try:
        page.locator(WAKE_BUTTON).click(timeout=15_000)
    except PWTimeout:
        # Pas de bouton : l'app est déjà éveillée. On reste un peu connecté
        # pour que la session websocket compte comme du trafic.
        page.wait_for_timeout(20_000)
        return "awake"
    # Laisser le temps au conteneur de redémarrer.
    page.wait_for_timeout(90_000)
    return "woken up"


def main() -> int:
    failures = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for url in APPS:
            page = browser.new_page()
            try:
                print(f"{wake(page, url):9} {url}")
            except Exception as exc:  # noqa: BLE001
                failures += 1
                print(f"FAILED    {url}: {exc}")
            finally:
                page.close()
        browser.close()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
