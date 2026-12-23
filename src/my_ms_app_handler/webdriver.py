import warnings
from enum import Enum

from pyparsing import PyparsingDeprecationWarning

warnings.filterwarnings(
    "ignore",
    message="pkg_resources is deprecated as an API.*",
    category=UserWarning,
)

warnings.filterwarnings(
    "ignore",
    message="'leaveWhitespace' deprecated - use 'leave_whitespace'",
    category=PyparsingDeprecationWarning,
)

from selenium.webdriver.chrome.options import Options as ChromeOptions  # noqa: E402
from selenium.webdriver.edge.options import Options as EdgeOptions  # noqa: E402
from selenium.webdriver.firefox.options import Options as FirefoxOptions  # noqa: E402
from selenium.webdriver.safari.options import Options as SafariOptions  # noqa: E402
from seleniumwire2.request import Request  # noqa: F401, E402
from seleniumwire2.webdriver import Chrome, Edge, Firefox, Safari  # noqa: E402


class BrowserType(Enum):
    FIREFOX = "firefox"
    CHROME = "chrome"
    EDGE = "edge"
    SAFARI = "safari"


def get_webdriver(
    browser_type: BrowserType, headless: bool = True
) -> Firefox | Chrome | Edge | Safari:
    """
    Creates and returns a SeleniumWire WebDriver instance for the specified browser
    type. The driver will be configured to run in headless mode.

    Args:
        browser_type (BrowserType): The type of browser for which to create the
            WebDriver instance. Supported values are BrowserType.FIREFOX,
            BrowserType.CHROME, BrowserType.EDGE, and BrowserType.SAFARI.
        headless (bool, optional): Whether to run the browser in headless mode. Defaults
            to True.

    Raises:
        Exception: If browser_type is not supported.

    Returns:
        Firefox | Chrome | Edge | Safari: A SeleniumWire WebDriver instance for the
            first successfully initialized browser.
    """
    assert isinstance(browser_type, BrowserType), (
        "Invalid browser type provided. Must be an instance of BrowserType Enum."
    )
    browser_classes = {
        BrowserType.FIREFOX: (FirefoxOptions, Firefox),
        BrowserType.CHROME: (ChromeOptions, Chrome),
        BrowserType.EDGE: (EdgeOptions, Edge),
        BrowserType.SAFARI: (SafariOptions, Safari),
    }

    options_class, driver_class = browser_classes[browser_type]

    options = options_class()

    if headless:
        options.add_argument("-headless")

    return driver_class(options=options)
