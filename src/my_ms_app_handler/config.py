from pydantic import BaseModel, ConfigDict
from write_config_path_to_project_root import handler


class APPConfig(BaseModel):
    """Configuration for a Microsoft App.

    Args:
        name (str): The name of the application.
        client_id (str): The client ID of the app.
        redirect_uri (str): The redirect URI for the app.
        scope (str): The scope of the app.
        base_url (str): The base URL for the Microsoft token endpoint, which is
            used to exchange the authorization code for an access token and
            refresh token. If you have a tenant-specific endpoint, you can provide it
            here.
        authorize_endpoint (str): The URL for the Microsoft authorization endpoint,
            which is used to initiate the authorization flow. If passed in full URL
            form, it will be used as is, otherwise it will be appended to the base URL.
        token_endpoint (str): The URL for the Microsoft token endpoint, which is
            used to exchange the authorization code for an access token and
            refresh token. If passed in full URL form, it will be used as is,
            otherwise it will be appended to the base URL.
        __pydantic_extra__ (dict[str, str], optional): Additional keyword arguments for
                    the app.
    """

    model_config = ConfigDict(extra="allow")
    name: str
    client_id: str
    redirect_uri: str
    scope: str
    base_url: str = "https://login.microsoftonline.com/common/oauth2/v2.0"
    authorize_endpoint: str = "authorize"
    token_endpoint: str = "token"

    __pydantic_extra__: dict[str, str] = None

    def model_post_init(self, context):
        if "://" not in self.authorize_endpoint:
            self.authorize_endpoint = f"{self.base_url}/{self.authorize_endpoint}"
        if "://" not in self.token_endpoint:
            self.token_endpoint = f"{self.base_url}/{self.token_endpoint}"


def get_app_config(
    app_name: str, config_handler_folder: str = None, return_file_path: bool = False
) -> APPConfig | str:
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
        APPConfig | str: The app configuration as an APPConfig instance, or the file
            path to the configuration JSON file if `return_file_path` is True.
    """
    if return_file_path:
        return handler.get_config_path(
            config_name=app_name, config_handler_folder=config_handler_folder
        )
    return handler.get_config(
        config_name=app_name,
        config_handler_folder=config_handler_folder,
        config_class=APPConfig,
    )
