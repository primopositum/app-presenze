from decimal import Decimal

from django.test import SimpleTestCase
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

from presenze.TrasfertePDF import (
    DOCX_TEMPLATE_PATH,
    ROUND_TRIP_LABEL,
    ROUND_TRIP_LABEL_FONT_SIZE_PT,
    TABLE_FONT_NAME,
    TABLE_FONT_SIZE_PT,
    TrasfertaRow,
    _fill_docx,
    _format_money,
    _is_round_trip_tragitto,
)


class TestTrasfertePdfMoneyCells(SimpleTestCase):
    def test_format_money_uses_a_non_breaking_space_and_euro_symbol(self):
        self.assertEqual(_format_money(Decimal("1234.56")), "1234,56\u00a0\u20ac")


class TestTrasfertePdfLayout(SimpleTestCase):
    def test_round_trip_detection_uses_the_saved_palindromic_route(self):
        self.assertTrue(_is_round_trip_tragitto(["Milano", "Roma", "Roma", "Milano"]))
        self.assertFalse(_is_round_trip_tragitto(["Milano", "Roma"]))
        self.assertFalse(_is_round_trip_tragitto(["Milano", "Roma", "Torino", "Milano"]))

    def test_compilation_adds_round_trip_note_and_prunes_all_empty_columns(self):
        zero = Decimal("0.00")
        row = TrasfertaRow(
            date="23/12/2026",
            tragitto="Milano / Roma",
            azienda="Cliente",
            km=Decimal("100.00"),
            calc=Decimal("50.00"),
            park=zero,
            rist=zero,
            hote=zero,
            other=zero,
            ped=Decimal("12.00"),
            round_trip=True,
        )
        totals = {
            "#1": _format_money(row.calc),
            "#2": "",
            "#3": "",
            "#4": "",
            "#5": _format_money(row.ped),
            "#6": "",
            "#7": _format_money(row.total),
        }

        stream = _fill_docx(
            template_path=DOCX_TEMPLATE_PATH,
            general_data={},
            rows=[row],
            totals_map=totals,
            firma=False,
            firma_path=None,
        )
        document = Document(stream)
        table = document.tables[0]
        headers = [cell.text.strip() for cell in table.rows[0].cells]

        self.assertEqual(
            headers,
            ["Data", "Viaggio (motivazione)", "Km", "Rimborso km", "Pedaggi", "Totale"],
        )

        data_row = next(row for row in table.rows if "23/12/2026" in row.cells[0].text)
        travel_cell = data_row.cells[1]
        self.assertIn(ROUND_TRIP_LABEL, travel_cell.text)
        label_run = next(
            run
            for paragraph in travel_cell.paragraphs
            for run in paragraph.runs
            if ROUND_TRIP_LABEL in run.text
        )
        self.assertTrue(label_run.italic)
        self.assertEqual(label_run.font.size.pt, ROUND_TRIP_LABEL_FONT_SIZE_PT)

    def test_all_table_cells_share_the_same_format(self):
        amounts = [Decimal("12.34"), Decimal("1234.56")]
        rows = [
            TrasfertaRow(
                date=f"2{idx}/12/2026",
                tragitto="Milano / Roma",
                azienda="Cliente",
                km=Decimal("100.00"),
                calc=amount,
                park=amount,
                rist=amount,
                hote=amount,
                other=amount,
                ped=amount,
            )
            for idx, amount in enumerate(amounts)
        ]
        stream = _fill_docx(
            template_path=DOCX_TEMPLATE_PATH,
            general_data={},
            rows=rows,
            totals_map={f"#{n}": _format_money(Decimal("1246.90")) for n in range(1, 8)},
            firma=False,
            firma_path=None,
        )
        table = Document(stream).tables[0]

        self.assertIn("1234,56\u00a0\u20ac", [c.text for r in table.rows for c in r.cells])
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    self.assertEqual(paragraph.alignment, WD_ALIGN_PARAGRAPH.CENTER)
                    for run in paragraph.runs:
                        self.assertEqual(run.font.name, TABLE_FONT_NAME)
                        self.assertEqual(run.font.size.pt, TABLE_FONT_SIZE_PT)
