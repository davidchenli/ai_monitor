from datetime import date
from unittest.mock import Mock
import pandas as pd
import pytest
from pytest_mock import MockerFixture

from repository.bigquery import Monitor


@pytest.fixture
def mock_date() -> date:
    return pd.to_datetime('2024-04-22').date()


@pytest.fixture
def mock_monitor_bigquery(mocker: MockerFixture) -> Mock:
    mock_init = mocker.patch.object(Monitor, attribute='__init__', return_value=None)
    manager = Mock()
    manager.attach_mock(mock_init, 'Init')
    return manager
