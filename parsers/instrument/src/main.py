import sys


def main() -> None:
    from src.abstract.manager import DataManager
    from src.objects import handlers
    from src.objects.requests import get_xml

    xml = get_xml()
    manager = DataManager(
        handlers_classes=[
            handlers.InstrumentXMLParserHandler,
            handlers.InstrumentXMLFormatHandler,
            handlers.FilterProductsHandler,
            handlers.ExcelHandler,
        ],
    )
    manager.manage(data=xml)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Ошибка: {exc}")
        input("Нажмите Enter чтобы закрыть консоль...")
        sys.exit(1)
