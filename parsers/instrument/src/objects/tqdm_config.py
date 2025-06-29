from lxml.etree import iterparse as ip, Element
from tqdm import tqdm


GETTING_PRODUCT_CONFIG = dict(
    bar_format="{desc}",
    desc="Получение xml файла...",
    leave=False,
)


PRODUCTS_PARSING_CONFIG = dict(
    bar_format="{postfix[0]}: {postfix[value]}",
    postfix={0: "Продуктов получено", "value": 0},
    leave=False,
)

PREPARING_FORMATTING_PRODUCTS_CONFIG = dict(
    bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}",
    ncols=100,
    desc="Подготовка данных для форматирования",
    leave=False,
)

FORMATTING_PRODUCTS_CONFIG = dict(
    bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}",
    ncols=100,
    desc="Форматирование продуктов",
    leave=False,
)

SORTING_PRODUCTS_CONFIG = dict(
    bar_format="{desc}",
    desc="Фильтрация новых продуктов...",
    leave=False,
)

CREATING_EXCEL_CONFIG = dict(
    bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}",
    ncols=100,
    desc="Вставка продуктов в Excel файл",
    leave=False,
)

SAVING_EXCEL_CONFIG = dict(
    bar_format="{desc}",
    desc="Сохранение Excel файла...",
    leave=False,
)


class ProductsIterator:
    def __init__(self, iterparse: ip):
        self.iterparse: ip = iterparse
        self.t = tqdm(**PRODUCTS_PARSING_CONFIG)

    def __iter__(self) -> "XMLTreeProductsIterator":
        return self

    def __next__(self) -> tuple[str, Element]:
        event, element = next(self.iterparse)
        if event == "end" and element.tag == "offer":
            self.t.postfix["value"] += 1
            self.t.update()

        return event, element
