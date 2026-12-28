from pydantic import BaseModel, ConfigDict, field_validator
from write_config_path_to_project_root import handler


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


def get_config(
    app_name: str, config_handler_folder: str = None, return_file_path: bool = False
) -> Config | str:
    """Retrieve the app configuration saved in a json file in home directory.

    Args:
        app_name (str): The name of the app for which to retrieve the configuration.
        config_handler_folder (str, optional): The folder containing where to save the
            paths for the configuration files. Defaults to None, which means the paths
            will be saved in the user's home directory.
        return_file_path (bool, optional): Whether to return the file path of the
            configuration JSON file instead of the configuration itself. Defaults to
            False.

    Returns:
        Config | str: The app configuration as an Config instance, or the file
            path to the configuration JSON file if `return_file_path` is True.
    """
    if return_file_path:
        return handler.get_config_path(
            config_name=app_name, config_handler_folder=config_handler_folder
        )
    return handler.get_config(
        config_name=app_name,
        config_handler_folder=config_handler_folder,
        config_class=Config,
    )
