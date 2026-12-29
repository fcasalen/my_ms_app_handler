from pydantic import BaseModel, ConfigDict, field_validator


class Endpoint(BaseModel):
    """Represents an API endpoint. Besides the arguments listed below, additional
    keyword arguments can also be provided and will be accepted.

    Args:
        method (str): The HTTP method for the endpoint (e.g., 'GET', 'POST').
        url (str): The URL of the endpoint.
        desc (str): A brief description of the endpoint.
    """

    model_config = ConfigDict(extra="allow")
    method: str
    url: str
    desc: str = ""


class Config(BaseModel):
    """Configuration for a Microsoft App. Besides the arguments listed below, additional
    keyword arguments can also be provided and will be accepted.

    Args:
        name (str): The name of the application.
        client_id (str): The client ID of the app.
        redirect_uri (str): The redirect URI for the app.
        scope (str): The scope of the app.
        endpoints (dict[str, Endpoint]): A dictionary of endpoints where keys are
            endpoint names and values are Endpoint instances. Must include at least
            'ms_login', 'authorize', and 'token'.
    """

    model_config = ConfigDict(extra="allow")
    name: str
    client_id: str
    redirect_uri: str
    scope: str
    endpoints: dict[str, Endpoint]

    @field_validator("endpoints")
    @classmethod
    def validate_required_endpoints(cls, endpoints):
        required_endpoints = {"ms_login", "authorize", "token"}
        missing = required_endpoints - set(endpoints.keys())
        if missing:
            raise ValueError(
                f"Missing required endpoints: {', '.join(sorted(missing))}. "
                f"Required endpoints are: {', '.join(sorted(required_endpoints))}"
            )
        return endpoints

    def model_post_init(self, context):
        ms_login = self.endpoints["ms_login"].url
        for endpoint_name in ["authorize", "token"]:
            endpoint = self.endpoints[endpoint_name]
            if "://" not in endpoint.url:
                endpoint.url = f"{ms_login}/{endpoint.url}"
