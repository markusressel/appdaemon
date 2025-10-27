from pathlib import Path
from typing import Annotated, Any

from pydantic import BaseModel, Field, model_validator
from typing_extensions import deprecated

import utils
from appdaemon.models.config.appdaemon import AppDaemonConfig
from appdaemon.models.config.dashboard import DashboardConfig
from appdaemon.models.config.http import HTTPConfig
from appdaemon.models.config.log import AppDaemonFullLogConfig
from appdaemon.models.config.misc import AppDaemonCLIKwargs


class MainConfig(BaseModel):
    appdaemon: AppDaemonConfig
    hadashboard: DashboardConfig | None = None
    admin: dict[str, Any] | None = None
    old_admin: dict[str, Any] | None = None
    api: dict[str, Any] | None = None
    http: HTTPConfig | None = None
    logs: AppDaemonFullLogConfig = Field(default_factory=AppDaemonFullLogConfig)
    log: Annotated[dict | None, deprecated("'log' directive deprecated, please convert to new 'logs' syntax")] = None

    @classmethod
    def from_config_file(cls, file: str | Path):
        file = file if isinstance(file, Path) else Path(file)
        raw_cfg = utils.read_config_file(file)
        match raw_cfg:
            case {"appdaemon": dict() as cfg}:
                cfg["config_file"] = file
                cfg["config_dir"] = file.parent
                return cls.model_validate(raw_cfg)
            case _:
                raise ValueError(f"Invalid configuration file: {file}")

    @classmethod
    def from_cli_kwargs(cls, cli_kwargs: AppDaemonCLIKwargs):
        cfg = cls.from_config_file(cli_kwargs.configfile)
        cfg.appdaemon.config_dir = cli_kwargs.config

        if cli_kwargs.debug:
            cfg.appdaemon.loglevel = cli_kwargs.debug

        if cli_kwargs.moduledebug:
            cfg.appdaemon.module_debug = cli_kwargs.moduledebug

        return cfg

    @model_validator(mode="before")
    @classmethod
    def validate_ad_cfg(cls, data: Any) -> Any:
        # replace None values with empty dictionaries
        if isinstance(data, dict):
            data = {key: val if val is not None else {} for key, val in data.items()}
        return data
