import base64
import hashlib
import re
import secrets
from datetime import datetime, timezone
from urllib.parse import urlencode, urlparse
from uuid import uuid4

from .webdriver import Chrome, Edge, Firefox, Request, Safari


def is_valid_https_url(url: str) -> bool:
    try:
        result = urlparse(url)
        return result.scheme == "https" and bool(result.netloc)
    except Exception:
        return False


def get_auth_uri(params: dict[str, str], authorize_url: str) -> str:
    """
    Generates the authorization URI for Microsoft login.

    Args:
        params (dict[str, str]): A dictionary containing the query parameters for
            the authorization request.
        authorize_url (str): The base URL for Microsoft login.

    Returns:
        str: The complete authorization URI that can be used to initiate the OAuth2
            flow with Microsoft.
    """
    query = urlencode(params)
    auth_uri = f"{authorize_url}?{query}"
    return auth_uri


def generate_random_uuid() -> str:
    """Generates a random UUID string.

    Returns:
        str: A randomly generated UUID string.
    """
    return str(uuid4())


def now() -> float:
    """Returns the current UTC timestamp.

    Returns:
        float: The current UTC timestamp.
    """
    return datetime.now(timezone.utc).timestamp()


def get_params_with_code_challenge(
    client_id: str, redirect_uri: str, scope: str
) -> tuple[dict[str, str], str]:
    """
    Generates a code challenge and code verifier for PKCE and also generates state
    and nonce values.

    Returns:
        tuple[dict[str, str], str]: A tuple containing the authorization parameters
            dictionary and the code verifier.
    """
    code_verifier = secrets.token_urlsafe(43)

    code_challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode("ascii")).digest())
        .rstrip(b"=")
        .decode("ascii")
    )
    state = secrets.token_urlsafe(16)
    nonce = secrets.token_urlsafe(64)
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "scope": scope,
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "nonce": nonce,
        "client_info": "1",
    }
    return params, code_verifier


def assess_requests_get_payload(
    requests: list[Request],
    redirect_uri: str,
    client_id: str,
    scope: str,
    code_verifier: str,
    raise_if_no_code: bool = True,
) -> dict[str, str]:
    """
    Assesses the list of requests to find the authorization code and constructs the
    payload for token exchange.

    Args:
        requests (list[Request]): A list of HTTP requests to assess.
        redirect_uri (str): The redirect URI used in the authorization request.
        client_id (str): The client ID of the application.
        scope (str): The scope of the access request.
        code_verifier (str): The code verifier used in the PKCE flow.
        raise_if_no_code (bool, optional): Whether to raise an exception if no
            authorization code is found. Defaults to True.

    Raises:
        Exception: If no authorization code is found in the requests.

    Returns:
        dict[str, str]: The payload dictionary for the token exchange request.
    """
    code = None
    for request in requests:
        if "code=" in request.url and redirect_uri in request.url:
            code = re.search(r"code=([^&]+)", request.url).group(1)
            break
    if not code:
        if raise_if_no_code:
            raise Exception("No code found in the requests.")
        else:
            return {}
    payload = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,
        "grant_type": "authorization_code",
        "code": code,
        "code_verifier": code_verifier,
    }
    return payload


def refresh_token_payload(
    client_id: str, redirect_uri: str, scope: str, refresh_token: str
) -> dict[str, str]:
    return {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }


def adjust_kwargs_dicts(kwargs: dict, key: str, value: dict) -> dict:
    """
    Adjusts the keyword arguments for an HTTP request, merging the provided
    dictionary with the one in kwargs under the specified key.

    Args:
        kwargs (dict): The keyword arguments used by httpx to pass to the request
            function.
        key (str): The key in kwargs whose value is a dictionary to be updated.
        value (dict): The dictionary to merge into the kwargs[key] dictionary.

    Returns:
        tuple: A tuple containing the adjusted dictionary under the specified key
            and keyword arguments.
    """
    if key not in kwargs:
        kwargs[key] = {}
    kwargs[key] |= value
    return kwargs


def get_header_with_authorization(token: str) -> dict:
    """Generates headers with the Authorization token.

    Args:
        token (str): The JWT access token.

    Returns:
        dict: Headers including the Authorization token.
    """
    return {"Authorization": f"Bearer {token}"}


def generate_payload_for_first_token(
    client_id: str,
    redirect_uri: str,
    scope: str,
    authorize_endpoint: str,
    webdriver: Firefox | Chrome | Edge | Safari,
) -> dict[str, str]:
    """
    Generates the payload for obtaining the first access token using the
    authorization code flow with PKCE.

    Args:
        client_id (str): The client ID of the application.
        redirect_uri (str): The redirect URI registered for the application.
        scope (str): The scope of the access request.
        authorize_endpoint (str): The authorization endpoint URL.
        webdriver (Firefox | Chrome | Edge | Safari): The Selenium WebDriver
            instance used to automate the browser for the authorization flow.

    Returns:
        dict[str, str]: The payload containing the authorization code and PKCE code
            verifier.
    """
    params, code_verifier = get_params_with_code_challenge(
        client_id=client_id,
        redirect_uri=redirect_uri,
        scope=scope,
    )
    webdriver.get(get_auth_uri(params=params, authorize_url=authorize_endpoint))
    payload = assess_requests_get_payload(
        requests=webdriver.requests,
        redirect_uri=redirect_uri,
        client_id=client_id,
        scope=scope,
        code_verifier=code_verifier,
        raise_if_no_code=False,
    )
    if not payload:
        input(
            "No authorization code found.\n\nIf you haven't started the webdriver in"
            "headless mode, please check the browser window for the authorization "
            "prompt. After completing the authorization, press Enter to continue."
            "\n\nAlso make it sure your configuration is correct (client_id,"
            "redirect_uri, scope, base_url)."
            "\n\nIf you have started the webdriver in headless mode, please start "
            "againwithout headless mode."
        )
        payload = assess_requests_get_payload(
            requests=webdriver.requests,
            redirect_uri=redirect_uri,
            client_id=client_id,
            scope=scope,
            code_verifier=code_verifier,
        )
    return payload
