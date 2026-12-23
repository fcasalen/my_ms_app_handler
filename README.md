## my_ms_apps_handler
![coverage](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffcasalen%2Fmy_ms_apps_handler%2Frefs%2Fheads%2Fmain%2Fcoverage_state.json&query=%24.totals.percent_covered_display&suffix=%25&label=coverage
)
![versions](https://img.shields.io/badge/python-3.11+-blue)
[![license](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

Python package for handling Microsoft applications with automated browser interactions.

## Requirements
- a modern web browser (Firefox, Chrome, Edge, or Safari) installed on your system

## Installation
```bash
pip install git+https://github.com/fcasalen/my_ms_apps_handler.git
```

## Usage Examples
Sync usage example:
```python
from my_ms_app_handler import APPHandlerSync, get_app_config, get_webdriver, BrowserType

import httpx

client = httpx.Client()
app_config = get_app_config("my_app") # Replace "my_app" with the name of your app configuration.
webdriver = get_webdriver(browser_type=BrowserType.FIREFOX)

app = APPHandlerSync(client=client, config=app_config, webdriver=webdriver)

r = app.request("GET", "https://app_my_app") # Replace "app_my_app" with the URL of your app's endpoint.

client.close()

webdriver.quit()
```

Async usage example:
```python
from my_ms_app_handler import APPHandlerAsync, get_app_config, get_webdriver, BrowserType

import asyncio
import httpx
from concurrent.futures import ThreadPoolExecutor

async def main():
    client = httpx.AsyncClient()
    app_config = get_app_config("my_app") # Replace "my_app" with the name of your app configuration.

    # SeleniumWire2 WebDriver needs to be run in a separate thread to avoid raising exceptions related to the event loop.
    executor = ThreadPoolExecutor(max_workers=1) # Create a thread pool executor for running the WebDriver in a separate thread.
    webdriver = await asyncio.get_running_loop().run_in_executor(
        executor,
        lambda: get_webdriver(browser_type=BrowserType.FIREFOX, headless=True)
    ) # Run the WebDriver initialization in the separate thread.

    app = APPHandlerAsync(client=client, config=app_config, webdriver=webdriver)

    r = await app.request("GET", "https://app_my_app") # Replace "app_my_app" with the URL of your app's endpoint.

    await client.aclose()
    webdriver.quit()

asyncio.run(main())
```


## Notes
If you haven't set up your app configuration yet, the `get_app_config` function will prompt you to indicate the file path to your configuration. It simply saves the path to the configuration file for future use. If you forgot which file you used, you can always check the saved path by calling get_app_config with the return_file_path=True argument.

get_webdriver has argument headless which defaults to True. Set it to False if you want to see the browser window during automated interactions. Also, sometimes you will be required to interact with the browser manually, in which case headless mode should be disabled (usually if you config file doesn't indicate the base_url to your tenand and uses the common endpoint).


## Development
Feel free to contribute! Fork the repository, make your changes, and submit a pull request.

Run the following commands to set up pre-commit hooks for code quality and security checks and to check for any secrets in the codebase before committing.

```bash
pre-commit install
detect-secrets scan > .secrets.baseline
```
