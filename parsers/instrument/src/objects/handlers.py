import io
import logging
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import Element

from lxml import etree
from openpyxl.reader.excel import load_workbook
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet
from tqdm import tqdm

from instrument.src import config
from instrument.src.abstract.manager import FormatHandler, Handler
from instrument.src.objects import formatters
from instrument.src.objects.tqdm import (
    SAVING_EXCEL_CONFIG,
    ProductsIterator,
    CREATING_EXCEL_CONFIG,
)
from instrument.src.utils.formatting import clear_html_entity

log = logging.getLogger(__name__)


class InstrumentXMLParserHandler(FormatHandler):
    format_after_handle = True
    format_many = True
    formatters_classes = [
        formatters.ConstantFieldsFormatter,
        formatters.SKUFormatter,
        formatters.CategoryFormatter,
        formatters.ImagesFormatter,
        formatters.NecessaryFieldsFormatter,
        formatters.SizeFormatter,
        formatters.CharacteristicsFormatter,
    ]

    def handle(self, data: bytes) -> list[dict[str, Any]]:
        products_data = []
        categories = []

        products_iter = ProductsIterator(
            etree.iterparse(io.BytesIO(data), events=("end",))
        )
        for event, element in products_iter:
            if event != "end":
                continue

            if element.tag == "category":
                categories.append(element)

            elif element.tag == "offer":
                products_data.append(element)

        self.context["categories"] = categories
        return products_data

    def format(self, data: dict[str, list[list[Element]] | list[Element]]) -> Any:
        # формирование основной структуры данных
        formatted_data = []
        for element in data:
            formatted_product_data = {}
            for product_element in element:
                # формирование обычных полей
                if product_element.tag not in ["picture", "param"]:
                    formatted_product_data[product_element.tag] = clear_html_entity(
                        product_element.text
                    )

                # формирование структуры для нескольких полей с одним именем
                elif product_element.tag == "picture":
                    formatted_product_data["images"] = formatted_product_data.get(
                        "images", []
                    ) + [product_element]
                elif product_element.tag == "param":
                    formatted_product_data["params"] = formatted_product_data.get(
                        "params", []
                    ) + [product_element]

            # добавление vendor_code из атрибута
            formatted_product_data["vendor_code"] = element.get("id", "")

            formatted_data.append(formatted_product_data)

        return super().format(formatted_data)


class ExcelColumn:
    def __init__(self, data: Any, num: int) -> None:
        self.data = data
        self.num = num


class ExcelHandler(Handler):
    COLS = {
        "sku": 2,
        "name": 4,
        "brand": 6,
        "vendor_code": 7,
        "description": 8,
        "url": 10,
        "price": 11,
        "nds": 16,
        "category": 17,
        "images": 19,
        "guarantee": 21,
        "country": 22,
        "characteristics": 23,
        "unit": 24,
        "available": 25,
        "weight": 34,
        "length": 35,
        "width": 36,
        "height": 37,
    }

    def __init__(
        self,
        *args,
        fields_map: dict[str, int] = COLS,
        template_path: Path | str = config.TEMPLATE_PATH,
        sheet_name: str = config.SHEET_NAME,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.fields_map: dict[str, int] = fields_map
        self.template_path: Path | str = template_path
        self.sheet_name: str = sheet_name
        self._workbook: Workbook | None = None
        self._sheet: Worksheet | None = None

    @contextmanager
    def process(self):
        self._workbook = self.get_workbook()
        self._sheet = self.get_sheet()

        yield

        with tqdm(**SAVING_EXCEL_CONFIG):
            self.save_workbook()
            self._workbook.close()

    def get_workbook(self) -> Workbook:
        return load_workbook(self.template_path)

    def get_sheet(self) -> Worksheet:
        try:
            sheet = self._workbook[self.sheet_name]
        except KeyError as exc:
            log.error(
                f"{str(exc)}. Sheet name {config.SHEET_NAME} not found. Set correct in config.ini."
            )
            raise exc

        return sheet

    def save_workbook(self) -> None:
        log.info("Saving file")
        try:
            self._workbook.save(config.RESULT_FILE_DIR)
        except PermissionError as exc:
            log.error(f"{str(exc)}. Close result excel file and try again.")
            raise exc

        log.info("Excel file has been saved")

    def get_cols(self, items: list[dict[str, str]]) -> list[list[ExcelColumn]]:
        return [
            [
                ExcelColumn(data=value, num=self.COLS[name])
                for name, value in item.items()
                if name in self.COLS
            ]
            for item in items
        ]

    def handle(self, data: list[dict[str, Any]]) -> None:
        log.info("Starting to prepare excel file")
        rows = self.get_cols(items=data)

        with self.process():
            for row_num, row in enumerate(
                tqdm(rows, **CREATING_EXCEL_CONFIG), start=config.START_ROW
            ):
                for col in row:
                    self._sheet.cell(row=row_num, column=col.num, value=col.data)

        log.info("Excel file has been created")
