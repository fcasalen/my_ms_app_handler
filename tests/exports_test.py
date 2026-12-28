from src import my_ms_app_handler


def test_package_exports():
    """Ensure all expected classes are exposed in __all__ and are accessible."""
    expected_exports = [
        "APPHandlerAsync",
        "APPHandlerSync",
        "Endpoint",
        "Config",
        "BrowserType",
        "get_config",
        "get_webdriver",
    ]
    assert my_ms_app_handler.__all__ == expected_exports
    for export in my_ms_app_handler.__all__:
        assert hasattr(my_ms_app_handler, export), (
            f"'{export}' is listed in __all__, but it was not imported "
            f"or defined in my_ms_app_handler/__init__.py!"
        )
