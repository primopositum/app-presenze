from decimal import Decimal

from django.test import SimpleTestCase
from docx import Document
from docx.shared import Pt

from presenze.TrasfertePDF import (
    DOCX_TEMPLATE_PATH,
    MONEY_CELL_FONT_SIZE_PT,
    ROUND_TRIP_LABEL,
    ROUND_TRIP_LABEL_FONT_SIZE_PT,
    TrasfertaRow,
    _fill_docx,
    _format_money,
    _is_round_trip_tragitto,
    _shrink_long_money_cell_text,
)


class TestTrasfertePdfMoneyCells(SimpleTestCase):
    def test_format_money_uses_a_non_breaking_space_and_euro_symbol(self):
        self.assertEqual(_format_money(Decimal("1234.56")), "1234,56\u00a0\u20ac")

    def test_long_money_value_uses_a_smaller_font(self):
        document = Document()
        cell = document.add_table(rows=1, cols=1).cell(0, 0)
        run = cell.paragraphs[0].add_run("1.234,56\u00a0\u20ac")
        run.font.size = Pt(11)

        _shrink_long_money_cell_text(cell)

        self.assertEqual(run.font.size.pt, MONEY_CELL_FONT_SIZE_PT)

    def test_short_money_value_keeps_the_template_font_size(self):
        document = Document()
        cell = document.add_table(rows=1, cols=1).cell(0, 0)
        run = cell.paragraphs[0].add_run("12,34\u00a0\u20ac")
        run.font.size = Pt(11)

        _shrink_long_money_cell_text(cell)

        self.assertEqual(run.font.size.pt, 11)

    def test_exactly_one_hundred_keeps_the_template_font_size(self):
        document = Document()
        cell = document.add_table(rows=1, cols=1).cell(0, 0)
        run = cell.paragraphs[0].add_run("100,00\u00a0\u20ac")
        run.font.size = Pt(11)

        _shrink_long_money_cell_text(cell)

        self.assertEqual(run.font.size.pt, 11)

    def test_value_over_one_hundred_uses_a_smaller_font(self):
        document = Document()
        cell = document.add_table(rows=1, cols=1).cell(0, 0)
        run = cell.paragraphs[0].add_run("100,01\u00a0\u20ac")
        run.font.size = Pt(11)

        _shrink_long_money_cell_text(cell)

        self.assertEqual(run.font.size.pt, MONEY_CELL_FONT_SIZE_PT)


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
