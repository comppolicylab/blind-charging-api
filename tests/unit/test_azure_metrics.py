from unittest.mock import patch

import pytest

from app.server.metrics.azure import AzureMonitorMetricsConfig

CONN = "InstrumentationKey=00000000-0000-0000-0000-000000000000"


@pytest.mark.parametrize(
    "extra,expected",
    [
        ({}, False),
        ({"enable_live_metrics": True}, True),
        ({"enable_live_metrics": False}, False),
    ],
)
async def test_azure_monitor_live_metrics_flag(extra, expected):
    cfg = AzureMonitorMetricsConfig(connection_string=CONN, **extra)
    with patch("app.server.metrics.azure.configure_azure_monitor") as configure:
        async with cfg.driver:
            pass
    configure.assert_called_once_with(
        connection_string=CONN, enable_live_metrics=expected
    )
