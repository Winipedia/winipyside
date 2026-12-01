"""Configs for pyrig.

All subclasses of ConfigFile in the configs package are automatically called.
"""

from collections.abc import Callable
from typing import Any, override

from pyrig.core.subprocesses import Args
from pyrig.rig.configs.base.workflow import (  # deptry: ignore[DEP004]
    WorkflowConfigFile as PyrigWorkflowConfigFile,
)
from pyrig.rig.configs.version_control.remote.workflows.health_check import (  # deptry: ignore[DEP004]  # noqa: E501
    HealthCheckWorkflowConfigFile as PyrigHealthCheckWorkflowConfigFile,
)
from pyrig.rig.configs.version_control.remote.workflows.release import (  # deptry: ignore[DEP004]  # noqa: E501
    ReleaseWorkflowConfigFile as PyrigReleaseWorkflowConfigFile,
)


class PySideWorkflowConfigFileMixin(PyrigWorkflowConfigFile):
    """Mixin to add PySide6-specific workflow steps.

    This mixin provides common overrides for PySide6 workflows to work on
    GitHub Actions headless Linux environments.
    """

    @override
    def steps_core_installed_setup(
        self,
        *,
        python_version: str | None = None,
        update_dependencies: bool = False,
    ) -> tuple[Callable[[], dict[str, Any]], ...]:
        """Get the core installed setup steps.

        We need to install additional system dependencies for pyside6.
        """
        steps = super().steps_core_installed_setup(
            python_version=python_version,
            update_dependencies=update_dependencies,
        )

        return (*steps, self.step_install_pyside_system_dependencies)

    def step_install_pyside_system_dependencies(self) -> dict[str, Any]:
        """Get the step to install PySide6 dependencies."""
        return self.step(
            run=Args(
                "sudo",
                "apt-get",
                "update",
                "&&",
                "sudo",
                "apt-get",
                "install",
                "-y",
                "libegl1",
                "libpulse0",
                "libva-drm2",
            ).multiline(),
            if_condition="runner.os == 'Linux'",
        )


class HealthCheckWorkflowConfigFile(
    PySideWorkflowConfigFileMixin,
    PyrigHealthCheckWorkflowConfigFile,
):
    """Health check workflow.

    Extends pyrig health check workflow to add additional steps.
    This is necessary to make pyside6 work on github actions which is a headless linux
    environment.
    """

    @override
    def step_run_tests(self) -> dict[str, Any]:
        """Get the test step.

        We need to add some env vars
        so QtWebEngine doesn't try to use GPU acceleration etc.
        """
        step = super().step_run_tests()
        step.setdefault("env", {}).update(
            {
                "QT_QPA_PLATFORM": "offscreen",
                "QTWEBENGINE_DISABLE_SANDBOX": "1",
                "QTWEBENGINE_CHROMIUM_FLAGS": Args(
                    "--no-sandbox",
                    "--disable-gpu",
                    "--disable-software-rasterizer",
                    "--disable-dev-shm-usage",
                ).multiline(),
            },
        )
        return step


class ReleaseWorkflowConfigFile(
    PySideWorkflowConfigFileMixin,
    PyrigReleaseWorkflowConfigFile,
):
    """Release workflow.

    Extends pyrig release workflow to add additional steps.
    This is necessary to make pyside6 work on github actions which is a headless linux
    environment.
    """
