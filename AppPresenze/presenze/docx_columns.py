"""
Potatura delle colonne vuote nella tabella spese del documento trasferte.

Usato da tutte le generazioni PDF delle trasferte: dopo che il template è
stato compilato, le colonne che non hanno alcun valore vengono rimosse e la
larghezza liberata è ridistribuita sulle colonne rimaste, così la tabella
conserva l'ingombro originale.

Va eseguito **dopo** il riempimento, perché decide in base al contenuto
effettivo delle celle.
"""

from decimal import Decimal, InvalidOperation
from typing import Dict, List, Sequence

from docx.oxml.ns import qn

__all__ = ["prune_empty_expense_columns"]


# Colonne che non vengono mai rimosse, anche se vuote.
ALWAYS_KEEP_HEADERS = ("data", "viaggio (motivazione)", "totale")

# Colonne che stanno in piedi solo in coppia: i km senza il loro rimborso
# (o viceversa) non avrebbero senso, quindi si tengono o si eliminano insieme.
PAIRED_HEADERS = (("km", "rimborso km"),)

# Testi che valgono "cella senza contenuto".
_EMPTY_TOKENS = {"", "-", "–", "—", "n/a", "na", "nd", "n.d."}


def _normalize(text: str) -> str:
    """Testo di cella ripulito: spazi insecabili, newline e simbolo euro via."""
    cleaned = (text or "").replace(" ", " ").replace("\n", " ")
    cleaned = cleaned.replace("€", "")
    return " ".join(cleaned.split()).strip()


def _header_key(text: str) -> str:
    """Chiave di confronto per le intestazioni (nel template hanno spazi in coda)."""
    return _normalize(text).lower()


def _cell_is_empty(text: str) -> bool:
    """
    True se la cella non porta informazione: vuota, un placeholder tipo '-',
    oppure un importo numericamente nullo ('0', '0,00', '0.0000').
    """
    value = _normalize(text)
    if value.lower() in _EMPTY_TOKENS:
        return True
    # Formato italiano: '.' separatore migliaia, ',' separatore decimale.
    candidate = value.replace(".", "").replace(",", ".")
    try:
        return Decimal(candidate) == 0
    except (InvalidOperation, ValueError, ArithmeticError):
        return False


def _find_expense_table(doc):
    """
    Individua la tabella spese dalle sue intestazioni, senza assumere che sia
    la prima del documento. Ritorna ``None`` se non la riconosce.
    """
    for table in doc.tables:
        if not table.rows:
            continue
        headers = {_header_key(c.text) for c in table.rows[0].cells}
        if "data" in headers and "totale" in headers:
            return table
    return None


def _totals_row_index(table) -> int:
    """
    Indice della riga dei totali: la prima la cui cella iniziale è 'Totale'.
    Fallback all'ultima riga, che è dove sta nel template corrente.
    """
    for idx in range(1, len(table.rows)):
        if _header_key(table.rows[idx].cells[0].text) == "totale":
            return idx
    return len(table.rows) - 1


def _table_is_prunable(table) -> bool:
    """
    Verifica che la tabella sia una griglia rettangolare semplice: tante celle
    per riga quante le colonne dichiarate, nessuna cella unita. In caso
    contrario si rinuncia a potare, per non produrre un documento corrotto.
    """
    tbl = table._tbl
    grid = tbl.tblGrid
    if grid is None:
        return False
    n_cols = len(grid.findall(qn("w:gridCol")))
    if n_cols == 0 or len(table.rows) < 3:
        return False
    for tr in tbl.tr_lst:
        if len(tr.tc_lst) != n_cols:
            return False
        for tc in tr.tc_lst:
            tcPr = tc.tcPr
            if tcPr is None:
                continue
            # gridSpan/vMerge = celle unite: struttura non gestita.
            if tcPr.find(qn("w:gridSpan")) is not None:
                return False
            if tcPr.find(qn("w:vMerge")) is not None:
                return False
    return True


def _column_is_empty(table, col: int, data_rows: Sequence[int]) -> bool:
    return all(_cell_is_empty(table.rows[r].cells[col].text) for r in data_rows)


def _int_or_zero(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _drop_columns(table, indices: Sequence[int], redistribute: bool = True) -> None:
    """
    Rimuove le colonne indicate (indici 0-based) da una tabella senza celle
    unite: va eliminata sia la ``w:tc`` in ogni riga sia la ``w:gridCol``
    corrispondente nella griglia.
    """
    if not indices:
        return

    tbl = table._tbl
    grid = tbl.tblGrid
    grid_cols = grid.findall(qn("w:gridCol"))
    removed_width = sum(_int_or_zero(grid_cols[i].get(qn("w:w"))) for i in indices)

    # Da destra verso sinistra, così gli indici restano validi durante la rimozione.
    for i in sorted(indices, reverse=True):
        for tr in tbl.tr_lst:
            tr.remove(tr.tc_lst[i])
        grid.remove(grid_cols[i])

    if not redistribute or removed_width <= 0:
        return

    remaining = grid.findall(qn("w:gridCol"))
    current_total = sum(_int_or_zero(g.get(qn("w:w"))) for g in remaining)
    if current_total <= 0:
        return

    target_total = current_total + removed_width
    new_widths: List[int] = [
        _int_or_zero(g.get(qn("w:w"))) * target_total // current_total for g in remaining
    ]
    # L'arrotondamento intero può perdere qualche twip: il resto va all'ultima colonna.
    drift = target_total - sum(new_widths)
    if new_widths and drift:
        new_widths[-1] += drift

    for grid_col, width in zip(remaining, new_widths):
        grid_col.set(qn("w:w"), str(width))

    for tr in tbl.tr_lst:
        for tc, width in zip(tr.tc_lst, new_widths):
            tcW = tc.get_or_add_tcPr().get_or_add_tcW()
            tcW.set(qn("w:w"), str(width))
            tcW.set(qn("w:type"), "dxa")


def prune_empty_expense_columns(doc) -> List[str]:
    """
    Rimuove dalla tabella spese le colonne prive di valori e ritorna le
    intestazioni eliminate (lista vuota se non si tocca nulla).

    Non solleva mai: se la tabella non è riconosciuta o ha una struttura non
    gestita, il documento resta invariato. Meglio un PDF con qualche colonna
    vuota che un documento illeggibile.
    """
    table = _find_expense_table(doc)
    if table is None or not _table_is_prunable(table):
        return []

    headers = [_header_key(c.text) for c in table.rows[0].cells]
    totals_idx = _totals_row_index(table)
    data_rows = [r for r in range(1, totals_idx)]
    if not data_rows:
        return []

    to_drop = {
        idx
        for idx, header in enumerate(headers)
        if header not in ALWAYS_KEEP_HEADERS and _column_is_empty(table, idx, data_rows)
    }

    # Le coppie si muovono insieme: se una delle due porta dati, si tengono entrambe.
    by_header: Dict[str, int] = {}
    for idx, header in enumerate(headers):
        by_header.setdefault(header, idx)
    for left, right in PAIRED_HEADERS:
        if left in by_header and right in by_header:
            li, ri = by_header[left], by_header[right]
            if (li in to_drop) != (ri in to_drop):
                to_drop.discard(li)
                to_drop.discard(ri)

    # Non svuotare mai del tutto la tabella.
    if not to_drop or len(to_drop) >= len(headers):
        return []

    dropped = [table.rows[0].cells[i].text.strip() for i in sorted(to_drop)]
    _drop_columns(table, sorted(to_drop))
    return dropped
