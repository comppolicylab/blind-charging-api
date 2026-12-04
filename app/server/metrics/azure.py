import logging
from functools import cached_property
from typing import Literal

from azure.monitor.opentelemetry import configure_azure_monitor
from pydantic import BaseModel

from .base import BaseMetricsDriver

logger = logging.getLogger(__name__)


class AzureMonitorMetricsConfig(BaseModel):
    engine: Literal["azure"] = "azure"
    connection_string: str
    # Live Metrics (QuickPulse) is off by default. Its endpoint is not reachable
    # through the Azure Monitor Private Link Scope, so in private deployments
    # every ping fails DNS resolution and logs a full traceback.
    enable_live_metrics: bool = False

    @cached_property
    def driver(self):
        return AzureMonitorMetricsDriver(
            connection_string=self.connection_string,
            enable_live_metrics=self.enable_live_metrics,
        )


class AzureMonitorMetricsDriver(BaseMetricsDriver):
    def __init__(self, connection_string: str, enable_live_metrics: bool = False):
        self.connection_string = connection_string
        self.enable_live_metrics = enable_live_metrics

    async def __aenter__(self):
        self._init()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self._cleanup()

    def _init(self):
        configure_azure_monitor(
            connection_string=self.connection_string,
            enable_live_metrics=self.enable_live_metrics,
        )

        logger.info("Azure Monitor metrics driver initialized.")

        return self

    def _cleanup(self):
        pass
