import inspect
from google.adk.plugins import BasePlugin, LoggingPlugin


print({"base_plugin": inspect.signature(BasePlugin), "logging_plugin": inspect.signature(LoggingPlugin), "callbacks": [name for name in dir(BasePlugin) if "callback" in name]})
