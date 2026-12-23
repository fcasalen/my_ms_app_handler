import jwt
from pydantic import BaseModel, PrivateAttr

from .utils import now


class TokenStore(BaseModel):
    """Represents the access token.

    Args:
        access_token (str): The JWT access token.
        refresh_token (str): The refresh token.
    """

    access_token: str
    refresh_token: str
    _payload: dict = PrivateAttr()

    def model_post_init(self, __context):
        self._payload = jwt.decode(
            self.access_token,
            options={
                "verify_signature": False,
                "verify_exp": False,
            },
        )
        expected_keys = ["exp", "name", "given_name", "unique_name", "tid", "oid"]
        assert all(k in self._payload for k in expected_keys), (
            f"Missing expected keys in "
            f"token payload: {set(expected_keys) - set(self._payload.keys())}"
        )

    @property
    def is_expired(self) -> bool:
        return now() > self._payload["exp"]

    @property
    def user_id(self) -> str:
        return self._payload["oid"]

    @property
    def tenant_id(self) -> str:
        return self._payload["tid"]

    @property
    def name(self) -> str:
        return self._payload["name"]

    @property
    def given_name(self) -> str:
        return self._payload["given_name"]

    @property
    def email(self) -> str:
        return self._payload["unique_name"]
