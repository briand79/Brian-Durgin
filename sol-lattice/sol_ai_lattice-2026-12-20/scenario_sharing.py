"""Share laptop simulation scenarios through a browser-readable link."""

from urllib.parse import quote, unquote, urlsplit


PAGE_URL = "https://briand79.github.io/Brian-Durgin/laptop-scenario.html"
PREFIX = "scenario="
MAX_SCENARIO_LENGTH = 8192


def create_link(text):
    if not isinstance(text, str) or len(text) > MAX_SCENARIO_LENGTH:
        raise ValueError("Scenario is too long.")
    return PAGE_URL + "#" + PREFIX + quote(text, safe="")


def scenario_text(text):
    text = text.strip()
    if text.startswith(("https://", "http://")):
        if len(text) > MAX_SCENARIO_LENGTH * 12:
            raise ValueError("Scenario link is too long.")
        expected = urlsplit(PAGE_URL)
        url = urlsplit(text)
        if (url.scheme != expected.scheme or url.netloc != expected.netloc
                or url.path != expected.path or url.query
                or not url.fragment.startswith(PREFIX)):
            raise ValueError("Not a supported laptop scenario link.")
        text = unquote(url.fragment[len(PREFIX):], encoding="utf-8", errors="strict")
    if len(text) > MAX_SCENARIO_LENGTH:
        raise ValueError("Scenario is too long.")
    return text
