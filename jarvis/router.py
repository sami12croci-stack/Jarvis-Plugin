"""Transparent automatic model routing for common request classes."""
from dataclasses import dataclass
from .config import settings


@dataclass(frozen=True)
class Route:
    task: str
    model: str
    reasoning: bool


def choose_route(message: str, requested_model: str | None = None) -> Route:
    """Choose a configured model by request intent; a manual model overrides routing."""
    if requested_model and requested_model.strip():
        model_id = requested_model.strip()
        if len(model_id) > 160 or any(ch.isspace() for ch in model_id):
            raise ValueError("L'ID del modello deve essere una stringa senza spazi e non superare 160 caratteri.")
        return Route("manual", model_id, False)

    text = f" {message.casefold()} "
    coding_terms = (
        " python ", " javascript ", " typescript ", " codice ", " programmazione ",
        " debug ", " bug ", " programma ", " programming ", " compile ",
        " stack trace ", " api ", " sql ", " html ", " css ", " powershell ",
    )
    reasoning_terms = (
        " dimostra ", " dimostrazione ", " analizza in profondità ", " confronta ",
        " pianifica ", " ragiona ", " step by step ", " matematica ", " calcola ",
        " perché ", " dimmi le cause ", " valuta le alternative ", " in dettaglio ",
    )

    if any(term in text for term in coding_terms):
        return Route("coding", settings.coding_model or settings.default_model, False)
    if any(term in text for term in reasoning_terms):
        return Route("reasoning", settings.reasoning_model or settings.default_model, True)
    return Route("fast", settings.fast_model or settings.default_model, False)
