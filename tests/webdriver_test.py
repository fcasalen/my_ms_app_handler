from unittest.mock import Mock, patch

import pytest
from seleniumwire2.webdriver import Chrome, Edge, Firefox, Safari

from src.my_ms_app_handler.webdriver import BrowserType, get_webdriver


def test_get_webdriver_returns_firefox_driver():
    firefox_options = Mock(spec=["add_argument"])
    firefox_driver = Mock(spec=Firefox)

    with (
        patch(
            "src.my_ms_app_handler.webdriver.FirefoxOptions",
            return_value=firefox_options,
        ) as mocked_firefox_options,
        patch(
            "src.my_ms_app_handler.webdriver.Firefox", return_value=firefox_driver
        ) as mocked_firefox,
    ):
        result = get_webdriver(BrowserType.FIREFOX)

    assert result is firefox_driver
    mocked_firefox_options.assert_called_once_with()
    firefox_options.add_argument.assert_called_once_with("-headless")
    mocked_firefox.assert_called_once_with(options=firefox_options)


def test_get_webdriver_returns_chrome_driver_after_firefox_failure():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    chrome_driver = Mock(spec=Chrome)

    with (
        patch(
            "src.my_ms_app_handler.webdriver.FirefoxOptions",
            return_value=firefox_options,
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch(
            "src.my_ms_app_handler.webdriver.ChromeOptions", return_value=chrome_options
        ) as mocked_chrome_options,
        patch(
            "src.my_ms_app_handler.webdriver.Chrome", return_value=chrome_driver
        ) as mocked_chrome,
    ):
        result = get_webdriver(BrowserType.CHROME)

    assert result is chrome_driver
    mocked_chrome_options.assert_called_once_with()
    chrome_options.add_argument.assert_called_once_with("-headless")
    mocked_chrome.assert_called_once_with(options=chrome_options)


def test_get_webdriver_returns_edge_driver_after_firefox_and_chrome_failures():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    edge_options = Mock(spec=["add_argument"])
    edge_driver = Mock(spec=Edge)

    with (
        patch(
            "src.my_ms_app_handler.webdriver.FirefoxOptions",
            return_value=firefox_options,
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch(
            "src.my_ms_app_handler.webdriver.ChromeOptions", return_value=chrome_options
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Chrome",
            side_effect=Exception("chrome failed"),
        ),
        patch(
            "src.my_ms_app_handler.webdriver.EdgeOptions", return_value=edge_options
        ) as mocked_edge_options,
        patch(
            "src.my_ms_app_handler.webdriver.Edge", return_value=edge_driver
        ) as mocked_edge,
    ):
        result = get_webdriver(BrowserType.EDGE)

    assert result is edge_driver
    mocked_edge_options.assert_called_once_with()
    edge_options.add_argument.assert_called_once_with("-headless")
    mocked_edge.assert_called_once_with(options=edge_options)


def test_get_webdriver_returns_safari_driver_after_previous_failures():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    edge_options = Mock(spec=["add_argument"])
    safari_options = Mock(spec=["add_argument"])
    safari_driver = Mock(spec=Safari)

    with (
        patch(
            "src.my_ms_app_handler.webdriver.FirefoxOptions",
            return_value=firefox_options,
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch(
            "src.my_ms_app_handler.webdriver.ChromeOptions", return_value=chrome_options
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Chrome",
            side_effect=Exception("chrome failed"),
        ),
        patch("src.my_ms_app_handler.webdriver.EdgeOptions", return_value=edge_options),
        patch(
            "src.my_ms_app_handler.webdriver.Edge", side_effect=Exception("edge failed")
        ),
        patch(
            "src.my_ms_app_handler.webdriver.SafariOptions", return_value=safari_options
        ) as mocked_safari_options,
        patch(
            "src.my_ms_app_handler.webdriver.Safari", return_value=safari_driver
        ) as mocked_safari,
    ):
        result = get_webdriver(BrowserType.SAFARI)

    assert result is safari_driver
    mocked_safari_options.assert_called_once_with()
    safari_options.add_argument.assert_called_once_with("-headless")
    mocked_safari.assert_called_once_with(options=safari_options)


def test_get_webdriver_raises_final_error_when_all_drivers_fail():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    edge_options = Mock(spec=["add_argument"])
    safari_options = Mock(spec=["add_argument"])

    with (
        patch(
            "src.my_ms_app_handler.webdriver.FirefoxOptions",
            return_value=firefox_options,
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch(
            "src.my_ms_app_handler.webdriver.ChromeOptions", return_value=chrome_options
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Chrome",
            side_effect=Exception("chrome failed"),
        ),
        patch("src.my_ms_app_handler.webdriver.EdgeOptions", return_value=edge_options),
        patch(
            "src.my_ms_app_handler.webdriver.Edge", side_effect=Exception("edge failed")
        ),
        patch(
            "src.my_ms_app_handler.webdriver.SafariOptions", return_value=safari_options
        ),
        patch(
            "src.my_ms_app_handler.webdriver.Safari",
            side_effect=Exception("safari failed"),
        ),
    ):
        with pytest.raises(
            Exception,
            match="Invalid browser type provided. "
            "Must be an instance of BrowserType Enum.",
        ):
            get_webdriver("unsupported_browser")
