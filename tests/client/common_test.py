import asyncio
from unittest.mock import AsyncMock, Mock, create_autospec, patch

import httpx
import pytest

from src.my_ms_app_handler import utils
from src.my_ms_app_handler.client import _async, sync
from src.my_ms_app_handler.client._async import APPHandlerAsync
from src.my_ms_app_handler.client.sync import APPHandlerSync
from src.my_ms_app_handler.config import Config
from src.my_ms_app_handler.token_store import TokenStore
from src.my_ms_app_handler.webdriver import Firefox


def app_config() -> dict[str, Config]:
    return Config(
        name="AppA",
        client_id="client-a",
        redirect_uri="https://example.com/callback-a",
        scope="scope-a",
        endpoints={
            "ms_login": {"method": "GET", "url": "https://example.com"},
            "authorize": {"method": "GET", "url": "https://example.com/authorize"},
            "token": {"method": "POST", "url": "https://example.com/token"},
        },
    )


def mock_inst(
    my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
    httpx_client: httpx.AsyncClient | httpx.Client,
) -> APPHandlerAsync | APPHandlerSync:
    mock_driver = create_autospec(Firefox, instance=True)
    mock_driver.requests = ["request-1"]
    mock_client = create_autospec(httpx_client, instance=True)
    inst = my_ms_app_handler(
        config=app_config(),
        client=mock_client,
        webdriver=mock_driver,
    )
    print("olha ai", inst.request.__module__)

    return inst


@pytest.mark.parametrize(
    "my_ms_app_handler, httpx_client",
    [
        (APPHandlerAsync, httpx.AsyncClient),
        (APPHandlerSync, httpx.Client),
    ],
)
class TestCommon:
    def test_init(
        self,
        my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
        httpx_client: httpx.AsyncClient | httpx.Client,
    ):
        inst = mock_inst(my_ms_app_handler, httpx_client)
        if isinstance(inst, APPHandlerAsync):
            app_type = APPHandlerAsync
            assert isinstance(inst._lock, asyncio.Lock)
        else:
            app_type = APPHandlerSync
        assert isinstance(inst, app_type)
        assert isinstance(inst.config, Config)
        assert isinstance(inst.client, httpx_client)
        assert isinstance(inst.webdriver, Firefox)

    class TestGetToken:
        def test_calls_valid_token(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            inst = mock_inst(my_ms_app_handler, httpx_client)
            inst.token_store = Mock(spec=TokenStore)
            inst.token_store.is_expired = False
            inst.token_store.access_token = "valid_token"
            if isinstance(inst, APPHandlerAsync):
                inst._retrieve_tokens_first = AsyncMock()
                inst._refresh_access_token = AsyncMock()
                token = asyncio.run(inst._get_token())
                inst._refresh_access_token.assert_not_awaited()
                inst._retrieve_tokens_first.assert_not_awaited()
            else:
                inst._retrieve_tokens_first = Mock()
                inst._refresh_access_token = Mock()
                token = inst._get_token()
                inst._refresh_access_token.assert_not_called()
                inst._retrieve_tokens_first.assert_not_called()
            assert inst.token_store.access_token == token

        def test_calls_retrieve_when_no_token(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            inst = mock_inst(my_ms_app_handler, httpx_client)

            if isinstance(inst, APPHandlerAsync):
                inst._retrieve_tokens_first = AsyncMock(return_value="new_token")
                inst._refresh_access_token = AsyncMock()
                token = asyncio.run(inst._get_token())
                inst._retrieve_tokens_first.assert_awaited_once_with()
                inst._refresh_access_token.assert_not_awaited()
            else:
                inst._retrieve_tokens_first = Mock(return_value="new_token")
                inst._refresh_access_token = Mock()
                token = inst._get_token()
                inst._retrieve_tokens_first.assert_called_once_with()
                inst._refresh_access_token.assert_not_called()
            assert token == "new_token"

        def test_calls_refresh_when_expired(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            inst = mock_inst(my_ms_app_handler, httpx_client)
            inst.token_store = Mock(spec=TokenStore)
            inst.token_store.is_expired = True

            if isinstance(inst, APPHandlerAsync):
                inst._retrieve_tokens_first = AsyncMock()
                inst._refresh_access_token = AsyncMock(return_value="refreshed_token")
                token = asyncio.run(inst._get_token())
                inst._refresh_access_token.assert_awaited_once_with()
                inst._retrieve_tokens_first.assert_not_awaited()
            else:
                inst._retrieve_tokens_first = Mock()
                inst._refresh_access_token = Mock(return_value="refreshed_token")
                token = inst._get_token()
                inst._refresh_access_token.assert_called_once_with()
                inst._retrieve_tokens_first.assert_not_called()
            assert token == "refreshed_token"

    def test_retrieve_tokens_first_calls_dependencies_with_expected_args(
        self,
        my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
        httpx_client: httpx.AsyncClient | httpx.Client,
    ):
        expected_params = {"p": "v"}
        expected_code_verifier = "code-verifier"
        expected_auth_uri = "https://login.example.com/authorize?x=y"
        expected_payload = {"grant_type": "authorization_code"}
        inst = mock_inst(my_ms_app_handler, httpx_client)
        inst.token_store = Mock(spec=TokenStore)

        with (
            patch.object(
                utils,
                "get_params_with_code_challenge",
                return_value=(expected_params, expected_code_verifier),
            ) as mocked_get_params,
            patch.object(
                utils, "get_auth_uri", return_value=expected_auth_uri
            ) as mocked_get_auth_uri,
            patch.object(
                utils,
                "assess_requests_get_payload",
                return_value=expected_payload,
            ) as mocked_assess,
        ):
            if isinstance(inst, APPHandlerAsync):
                inst._request_and_access_tokens = AsyncMock(return_value="new_token")
                token = asyncio.run(inst._retrieve_tokens_first())
                inst._request_and_access_tokens.assert_awaited_once_with(
                    payload=expected_payload,
                    raise_on_error=True,
                )
            else:
                inst._request_and_access_tokens = Mock(return_value="new_token")
                token = inst._retrieve_tokens_first()
                inst._request_and_access_tokens.assert_called_once_with(
                    payload=expected_payload,
                    raise_on_error=True,
                )

        mocked_get_params.assert_called_once_with(
            client_id=inst.config.client_id,
            redirect_uri=inst.config.redirect_uri,
            scope=inst.config.scope,
        )
        mocked_get_auth_uri.assert_called_once_with(
            params=expected_params,
            authorize_url=inst.config.endpoints["authorize"].url,
        )
        inst.webdriver.get.assert_called_once_with(expected_auth_uri)
        mocked_assess.assert_called_once_with(
            requests=inst.webdriver.requests,
            redirect_uri=inst.config.redirect_uri,
            client_id=inst.config.client_id,
            scope=inst.config.scope,
            code_verifier=expected_code_verifier,
            raise_if_no_code=False,
        )
        assert token == "new_token"

    def test_refresh_access_token_calls_dependencies_with_expected_args(
        self,
        my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
        httpx_client: httpx.AsyncClient | httpx.Client,
    ):
        inst = mock_inst(my_ms_app_handler, httpx_client)
        inst.token_store = Mock(spec=TokenStore)
        inst.token_store.refresh_token = "refresh-a"
        expected_payload = {"grant_type": "refresh_token"}

        with patch.object(
            utils, "refresh_token_payload", return_value=expected_payload
        ) as mocked_payload:
            if isinstance(inst, APPHandlerAsync):
                inst._request_and_access_tokens = AsyncMock(
                    return_value="refreshed_token"
                )
                token = asyncio.run(inst._refresh_access_token())
                inst._request_and_access_tokens.assert_awaited_once_with(
                    payload=expected_payload,
                    raise_on_error=False,
                )
            else:
                inst._request_and_access_tokens = Mock(return_value="refreshed_token")
                token = inst._refresh_access_token()
                inst._request_and_access_tokens.assert_called_once_with(
                    payload=expected_payload,
                    raise_on_error=False,
                )

        mocked_payload.assert_called_once_with(
            client_id=inst.config.client_id,
            redirect_uri=inst.config.redirect_uri,
            scope=inst.config.scope,
            refresh_token="refresh-a",
        )
        assert token == "refreshed_token"

    class TestRequestAndAccessTokens:
        def test_success_path_sets_token_and_exp(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            inst = mock_inst(my_ms_app_handler, httpx_client)
            payload = {"p": "v"}
            response = Mock(spec=["json"])
            response.json.return_value = {
                "access_token": "access-ok",
                "refresh_token": "refresh-ok",
                "expires_in": 10,
            }
            token_store_inst = Mock()
            token_store_inst._payload = {}
            token_store_origin = _async if isinstance(inst, APPHandlerAsync) else sync
            with (
                patch.object(utils, "generate_random_uuid", return_value="uuid-123"),
                patch.object(utils, "now", return_value=100.0),
                patch.object(
                    token_store_origin, "TokenStore", return_value=token_store_inst
                ) as mocked_token_store,
            ):
                if isinstance(inst, APPHandlerAsync):
                    inst.client.request = AsyncMock(return_value=response)
                    token = asyncio.run(
                        inst._request_and_access_tokens(payload, raise_on_error=True)
                    )
                    inst.client.request.assert_awaited_once_with(
                        method=inst.config.endpoints["token"].method,
                        url=inst.config.endpoints["token"].url,
                        params={"client-request-id": "uuid-123"},
                        data=payload,
                        headers={"Origin": inst.config.redirect_uri},
                    )
                else:
                    inst.client.request = Mock(return_value=response)
                    token = inst._request_and_access_tokens(
                        payload, raise_on_error=True
                    )
                    inst.client.request.assert_called_once_with(
                        method=inst.config.endpoints["token"].method,
                        url=inst.config.endpoints["token"].url,
                        params={"client-request-id": "uuid-123"},
                        data=payload,
                        headers={"Origin": inst.config.redirect_uri},
                    )

            mocked_token_store.assert_called_once_with(
                access_token="access-ok",
                refresh_token="refresh-ok",
            )
            assert inst.token_store._payload["exp"] == 110.0
            assert token == "access-ok"

        def test_raises_when_access_token_missing_and_raise_on_error_true(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            inst = mock_inst(my_ms_app_handler, httpx_client)
            response = Mock(spec=["json"])
            response.json.return_value = {"refresh_token": "refresh-ok"}

            with pytest.raises(Exception, match="Failed to obtain access token"):
                if isinstance(inst, APPHandlerAsync):
                    inst.client.request = AsyncMock(return_value=response)
                    asyncio.run(inst._request_and_access_tokens({"p": "v"}, True))
                else:
                    inst.client.request = Mock(return_value=response)
                    inst._request_and_access_tokens({"p": "v"}, True)

        def test_retries_when_access_token_missing_and_raise_on_error_false(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            inst = mock_inst(my_ms_app_handler, httpx_client)
            response = Mock(spec=["json"])
            response.json.return_value = {"refresh_token": "refresh-ok"}
            if isinstance(inst, APPHandlerAsync):
                inst.client.request = AsyncMock(return_value=response)
                inst._retrieve_tokens_first = AsyncMock(return_value=None)

                asyncio.run(inst._request_and_access_tokens({"p": "v"}, False))

                inst._retrieve_tokens_first.assert_awaited_once()
            else:
                inst.client.request = Mock(return_value=response)
                inst._retrieve_tokens_first = Mock(return_value=None)

                inst._request_and_access_tokens({"p": "v"}, False)

                inst._retrieve_tokens_first.assert_called_once()

        def test_raises_when_refresh_token_missing_and_raise_on_error_true(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            response = Mock(spec=["json"])
            response.json.return_value = {"access_token": "access-ok"}
            inst = mock_inst(my_ms_app_handler, httpx_client)
            with pytest.raises(Exception, match="Failed to obtain refresh token"):
                if isinstance(inst, APPHandlerAsync):
                    inst.client.request = AsyncMock(return_value=response)
                    asyncio.run(inst._request_and_access_tokens({"p": "v"}, True))
                else:
                    inst.client.request = Mock(return_value=response)
                    inst._request_and_access_tokens({"p": "v"}, True)

        def test_retries_when_refresh_token_missing_and_raise_on_error_false(
            self,
            my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
            httpx_client: httpx.AsyncClient | httpx.Client,
        ):
            inst = mock_inst(my_ms_app_handler, httpx_client)
            response = Mock(spec=["json"])
            response.json.return_value = {"access_token": "access-ok"}
            if isinstance(inst, APPHandlerAsync):
                inst.client.request = AsyncMock(return_value=response)
                inst._retrieve_tokens_first = AsyncMock(return_value=None)

                asyncio.run(inst._request_and_access_tokens({"p": "v"}, False))

                inst._retrieve_tokens_first.assert_awaited_once()
            else:
                inst.client.request = Mock(return_value=response)
                inst._retrieve_tokens_first = Mock(return_value=None)

                inst._request_and_access_tokens({"p": "v"}, False)

                inst._retrieve_tokens_first.assert_called_once()

    def test_request(
        self,
        my_ms_app_handler: APPHandlerAsync | APPHandlerSync,
        httpx_client: httpx.AsyncClient | httpx.Client,
    ):
        inst = mock_inst(my_ms_app_handler, httpx_client)
        if isinstance(inst, APPHandlerAsync):
            inst.client.request = AsyncMock(return_value="fake_response")
            inst._get_token = AsyncMock(return_value="fake_token")
            r = asyncio.run(
                inst.request(
                    method="GET",
                    url="any_url",
                    params={"key1": "value1"},
                    headers={"fake_header": "fake_value"},
                    json={"key": "value"},
                )
            )
            inst.client.request.assert_awaited_once_with(
                method="GET",
                url="any_url",
                params={"key1": "value1"},
                headers={
                    "fake_header": "fake_value",
                    "Authorization": "Bearer fake_token",
                },
                json={"key": "value"},
            )
        else:
            inst.client.request = Mock(return_value="fake_response")
            inst._get_token = Mock(return_value="fake_token")
            r = inst.request(
                method="GET",
                url="any_url",
                params={"key1": "value1"},
                headers={"fake_header": "fake_value"},
                json={"key": "value"},
            )
            inst.client.request.assert_called_once_with(
                method="GET",
                url="any_url",
                params={"key1": "value1"},
                headers={
                    "fake_header": "fake_value",
                    "Authorization": "Bearer fake_token",
                },
                json={"key": "value"},
            )
        assert r == "fake_response"
