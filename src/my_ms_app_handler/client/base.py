from pydantic import BaseModel, ConfigDict

from ..config import APPConfig
from ..token_store import TokenStore
from ..webdriver import Chrome, Edge, Firefox, Safari


class APPHandlerBase(BaseModel):
    """
    Base class that handles app automation.

    Args:
        config (APPConfig): The configuration object for the application.
        token_store (TokenStore, optional): An instance of a TokenStore to manage
            access tokens. Defaults to None.
        webdriver (Firefox | Chrome | Edge | Safari): An instance of a Selenium
            WebDriver for the specified browser type, which is used to automate
            the browser interactions required for the OAuth 2.0 authorization
            code flow.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)
    config: APPConfig
    token_store: TokenStore = None
    webdriver: Firefox | Chrome | Edge | Safari
