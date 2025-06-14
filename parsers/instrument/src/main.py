import sys


def main() -> None:
    from instrument.src.abstract.manager import DataManager
    from instrument.src.objects.handlers import InstrumentXMLParserHandler, ExcelHandler
    from instrument.src.objects.requests import get_xml

    xml = get_xml()
    manager = DataManager(
        handlers_classes=[
            InstrumentXMLParserHandler,
            ExcelHandler,
        ],
    )
    manager.manage(data=xml)


if __name__ == "__main__":
    # try:
    #     main()
    # except Exception as exc:
    #     print(f"Error: {exc}")
    #     input("Press Enter to close console...")
    #     sys.exit(1)
    main()
