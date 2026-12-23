import asyncio

import httpx

from .. import utils
from ..token_store import TokenStore
from .base import APPHandlerBase


class APPHandlerAsync(APPHandlerBase):
    """
    Async class that handles app automation.

    Args:
        config (APPConfig): The configuration object for the application.
        token_store (TokenStore, optional): An instance of a TokenStore to manage
            access tokens. Defaults to None.
        webdriver (Firefox | Chrome | Edge | Safari): An instance of a Selenium
            WebDriver for the specified browser type, which is used to automate
            the browser interactions required for the OAuth 2.0 authorization
            code flow.
        client (httpx.AsyncClient): An instance of an asynchronous HTTP client
            from the httpx library, which is used to make HTTP requests to the
            Microsoft token endpoint.
    """

    client: httpx.AsyncClient

    def model_post_init(self, context):
        super().model_post_init(context)
        self._lock = asyncio.Lock()

    async def request(
        self,
        method: str,
        url: str,
        params: dict = None,
        **kwargs,
    ) -> httpx.Response:
        """
        Makes a custom HTTP request to Microsoft Graph API using the provided method,
        URL, headers, and additional parameters.

        Args:
            client (httpx.AsyncClient): An instance of AsyncClient to be used for making
                HTTP requests.
            method (str): The HTTP method to use (e.g., 'GET', 'POST').
            url (str): The URL to send the request to.
            params (dict, optional): Query parameters to include in the request.
            **kwargs: Additional keyword arguments used by httpx to pass to the request
                function.

        Returns:
            httpx.Response: The response from the HTTP request.
        """
        token = await self._get_token()
        auth_header = utils.get_header_with_authorization(token=token)
        kwargs = utils.adjust_kwargs_dicts(
            kwargs=kwargs, key="headers", value=auth_header
        )
        return await self.client.request(
            method=method, url=url, params=params, **kwargs
        )

    async def _get_token(self) -> str:
        """
        Get a valid token, refreshing it if necessary.

        Returns:
            str: The valid access token.
        """
        print(f"Checking token validity for {self.config.name}...")
        if self.token_store is not None and not self.token_store.is_expired:
            return self.token_store.access_token

        async with self._lock:  # prevents multiple concurrent token refreshes
            if self.token_store is not None and not self.token_store.is_expired:
                return self.token_store.access_token

            if self.token_store is None:
                return await self._retrieve_tokens_first()
            return await self._refresh_access_token()

    async def _retrieve_tokens_first(self) -> str:
        """
        Retrieves the access token and refresh token for the first time by
        performing the authorization code flow with PKCE.

        Returns:
            str: The obtained access token.
        """
        payload = utils.generate_payload_for_first_token(
            client_id=self.config.client_id,
            redirect_uri=self.config.redirect_uri,
            scope=self.config.scope,
            authorize_endpoint=self.config.authorize_endpoint,
            webdriver=self.webdriver,
        )
        return await self._request_and_access_tokens(
            payload=payload, raise_on_error=True
        )

    async def _refresh_access_token(self) -> str:
        """Refreshes the access token using the refresh token.

        Returns:
            str: The refreshed access token.
        """
        payload = utils.refresh_token_payload(
            client_id=self.config.client_id,
            redirect_uri=self.config.redirect_uri,
            scope=self.config.scope,
            refresh_token=self.token_store.refresh_token,
        )
        return await self._request_and_access_tokens(
            payload=payload, raise_on_error=False
        )

    async def _request_and_access_tokens(
        self, payload: dict[str, str], raise_on_error: bool
    ) -> str:
        """
        Requests and assesses access and refresh tokens from the Microsoft token
        endpoint using the provided payload.

        Args:
            payload (dict[str, str]): The payload to be sent in the POST request to
                the token endpoint.
            raise_on_error (bool): Whether to raise an exception if the token
                request fails.

        Raises:
            Exception: If the access token or refresh token cannot be obtained and
                raise_on_error is True.

        Returns:
            str: The obtained access token.
        """
        r = await self.client.post(
            url=self.config.token_endpoint,
            params={"client-request-id": utils.generate_random_uuid()},
            data=payload,
            headers={"Origin": self.config.redirect_uri},
        )
        access_token = r.json().get("access_token")
        if not access_token:
            if raise_on_error:
                raise Exception("Failed to obtain access token.")
            return await self._retrieve_tokens_first()
        r_json = r.json()
        refresh_token = r_json.get("refresh_token")
        if not refresh_token:
            if raise_on_error:
                raise Exception("Failed to obtain refresh token.")
            return await self._retrieve_tokens_first()
        self.token_store = TokenStore(
            access_token=access_token, refresh_token=refresh_token
        )
        access_token_expires_in = r_json.get("expires_in")
        if access_token_expires_in is not None:
            self.token_store._payload["exp"] = utils.now() + access_token_expires_in
        return access_token
