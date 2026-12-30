"""
Convenzione unica per i nomi dei file generati/salvati dall'applicazione.

Formato: ``<cognome>_<nome>_<ID>_<descrizione>.<estensione>``

Vale per tutti i file PDF, ZIP e PNG prodotti o archiviati dall'app
(download, allegati, upload su filesystem).
"""

import re
import unicodedata

__all__ = ["safe_filename_part", "build_filename", "build_user_filename"]


def safe_filename_part(value, fallback: str = "") -> str:
    """
    Normalizza un frammento di nome file: accenti traslitterati in ASCII
    (``Angelò`` -> ``Angelo``), spazi in ``_``, caratteri non sicuri rimossi.
    """
    text = str(value if value is not None else "").strip()
    # Traslitterazione accenti: NFKD separa il diacritico, che viene scartato.
    text = "".join(
        ch for ch in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(ch)
    )
    text = re.sub(r"\s+", "_", text)
    text = re.sub(r"[^A-Za-z0-9_.-]", "", text)
    text = re.sub(r"_{2,}", "_", text).strip("_")
    return text or fallback


def build_filename(cognome, nome, identifier, descrizione: str, estensione: str) -> str:
    """Compone ``<cognome>_<nome>_<ID>_<descrizione>.<estensione>``."""
    parts = [
        safe_filename_part(cognome, "cognome"),
        safe_filename_part(nome, "nome"),
        safe_filename_part(identifier, "0"),
        safe_filename_part(descrizione, "file"),
    ]
    ext = safe_filename_part(estensione, "bin").lstrip(".").lower()
    return f"{'_'.join(parts)}.{ext}"


def build_user_filename(user, descrizione: str, estensione: str, identifier=None) -> str:
    """
    Nome file secondo convenzione a partire da un ``Utente``.

    ``identifier`` di default è l'id dell'utente; va passato esplicitamente
    quando l'ID che identifica il documento è un altro (es. id automobile).
    """
    return build_filename(
        getattr(user, "cognome", None),
        getattr(user, "nome", None),
        getattr(user, "id", None) if identifier is None else identifier,
        descrizione,
        estensione,
    )


# --- PDF automobile ------------------------------------------------------
# Il PDF auto è un documento per-automobile/per-mese: l'ID usato nel nome è
# quello dell'automobile, così il file resta risolvibile a partire da essa.
AUTO_PDF_DESCRIZIONE = "pdfauto"

__all__ += [
    "AUTO_PDF_DESCRIZIONE",
    "build_auto_pdf_filename",
    "auto_pdf_glob",
    "auto_id_from_filename",
    "find_auto_pdf",
]


def build_auto_pdf_filename(user, auto_id) -> str:
    """``<cognome>_<nome>_<auto_id>_pdfauto.pdf`` per l'utente che carica il file."""
    return build_user_filename(user, AUTO_PDF_DESCRIZIONE, "pdf", identifier=auto_id)


def auto_pdf_glob(auto_id) -> str:
    """Glob per individuare il PDF di un'automobile indipendentemente da chi l'ha caricato."""
    return f"*_{safe_filename_part(auto_id, '0')}_{AUTO_PDF_DESCRIZIONE}.pdf"


def auto_id_from_filename(name: str):
    """
    Estrae l'id automobile da un nome file PDF auto.

    Riconosce sia la convenzione ``<cognome>_<nome>_<ID>_pdfauto.pdf`` sia i
    file storici ``<ID>.pdf``. Ritorna ``None`` se il nome non è riconosciuto.
    """
    stem = str(name or "").rsplit(".", 1)[0]
    if not stem:
        return None
    if stem.isdigit():  # formato storico
        return int(stem)
    parts = stem.split("_")
    if len(parts) >= 2 and parts[-1] == AUTO_PDF_DESCRIZIONE and parts[-2].isdigit():
        return int(parts[-2])
    return None


def find_auto_pdf(month_dir, auto_id):
    """
    Ritorna il path del PDF dell'automobile nella cartella del mese, oppure
    ``None``. Cerca prima la convenzione corrente, poi il formato storico.
    """
    from pathlib import Path

    month_dir = Path(month_dir)
    if not month_dir.is_dir():
        return None
    matches = sorted(p for p in month_dir.glob(auto_pdf_glob(auto_id)) if p.is_file())
    if matches:
        return matches[0]
    legacy = month_dir / f"{safe_filename_part(auto_id, '0')}.pdf"
    return legacy if legacy.is_file() else None
