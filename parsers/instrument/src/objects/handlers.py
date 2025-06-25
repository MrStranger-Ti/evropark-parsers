import io
import logging
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import Element

from lxml import etree
from openpyxl.reader.excel import load_workbook
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet
from tqdm import tqdm

from src import config
from src.abstract.manager import FormatHandler, Handler
from src.objects import formatters
from src.objects.tqdm_config import (
    SAVING_EXCEL_CONFIG,
    ProductsIterator,
    CREATING_EXCEL_CONFIG,
    PREPARING_FORMATTING_PRODUCTS_CONFIG,
    SORTING_PRODUCTS_CONFIG,
    FORMATTING_PRODUCTS_CONFIG,
)
from src.utils.formatting import clear_html_entity
from src.utils.system import save_json, get_json

log = logging.getLogger(__name__)


class InstrumentXMLParserHandler(Handler):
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

        self.context["categories"] = {
            element.get("id"): {
                "id": element.get("id"),
                "name": element.text,
                "parent_id": element.get("parentId"),
            }
            for element in categories
        }
        return products_data


class InstrumentXMLFormatHandler(FormatHandler):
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

    def format(
        self,
        data: dict[str, list[list[Element]] | list[Element]],
    ) -> list[dict[str, Any]]:
        formatted_data = []
        for element in tqdm(data, **PREPARING_FORMATTING_PRODUCTS_CONFIG):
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

        formatting_iter = tqdm(formatted_data, **FORMATTING_PRODUCTS_CONFIG)
        return super().format(formatting_iter)


class SortProductsHandler(Handler):
    products_ids_path = config.PREV_DATA_PATH / "products_ids.json"

    def save_products(self, products: list[dict[str, Any]]) -> None:
        products_ids = [item.get("sku") for item in products if item.get("sku")]
        save_json(path=self.products_ids_path, data=products_ids)

    def get_saved_ids(self) -> set[int]:
        saving_products_ids = get_json(self.products_ids_path)
        return set(saving_products_ids) if saving_products_ids else {}

    def sort_products_by_oldest(
        self,
        products: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        products_with_sku_mapping = {
            product.get("sku"): product for product in products
        }
        saved_products_ids = self.get_saved_ids()

        old_products = [
            products_with_sku_mapping.pop(old_product_id)
            for old_product_id in saved_products_ids
            if old_product_id in products_with_sku_mapping
        ]

        new_products = [
            product for product_id, product in products_with_sku_mapping.items()
        ]
        return old_products + new_products

    def handle(self, data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        with tqdm(**SORTING_PRODUCTS_CONFIG):
            sorted_products = self.sort_products_by_oldest(products=data)
            self.save_products(products=sorted_products)
            time.sleep(1)

        return sorted_products


class ExcelHandler(Handler):
    COLS = {
        "sku": 2,
        "name": 4,
        "vendor": 6,
        "vendor_code": 7,
        "description": 8,
        "url": 10,
        "price": 11,
        "nds": 16,
        "category": 17,
        "images": 19,
        "barcode": 20,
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
                (
                    f"{str(exc)}. Название листа {config.SHEET_NAME!r} не найдено. "
                    f"Установите корректное значение для параметра SHEET_NAME в config.ini."
                )
            )
            raise exc

        return sheet

    def save_workbook(self) -> None:
        try:
            self._workbook.save(config.RESULT_FILE_DIR)
        except PermissionError as exc:
            log.error(f"{str(exc)}. Закройте итоговый файл и попробуйте заново.")
            raise exc

    def get_cols(self, items: list[dict[str, str]]) -> list[list[dict[str, Any]]]:
        return [
            [
                {"data": value, "num": self.COLS[name]}
                for name, value in item.items()
                if name in self.COLS
            ]
            for item in items
        ]

    def handle(self, data: list[dict[str, Any]]) -> None:
        log.info("Подготовка Excel файла")
        rows = self.get_cols(items=data)

        with self.process():
            for row_num, row in enumerate(
                tqdm(rows, **CREATING_EXCEL_CONFIG),
                start=config.START_ROW,
            ):
                for col in row:
                    self._sheet.cell(
                        row=row_num,
                        column=col.get("num"),
                        value=col.get("data"),
                    )

        log.info("Excel файл создан")
