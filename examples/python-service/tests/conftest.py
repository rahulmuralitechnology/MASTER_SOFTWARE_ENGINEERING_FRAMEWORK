"""Record requirement IDs from @pytest.mark.req in JUnit XML properties (Section 27.3)."""

import pytest


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "req(*ids): requirement IDs verified by this test")


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item: pytest.Item) -> None:
    ids = [i for m in item.iter_markers(name="req") for i in m.args]
    if ids:
        item.user_properties.append(("requirements", ",".join(sorted(set(ids)))))
