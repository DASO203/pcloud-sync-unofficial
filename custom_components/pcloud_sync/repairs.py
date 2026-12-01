"""Repairs: guide the user when a watch folder is not allowed by Home Assistant.

The integration never changes ``allowlist_external_dirs`` itself - that list is
the administrator's decision. Instead a repair issue shows the exact
configuration.yaml snippet and offers to restart Home Assistant afterwards.
"""

from __future__ import annotations

import os
from typing import Any

import voluptuous as vol

from homeassistant import data_entry_flow
from homeassistant.components.repairs import RepairsFlow
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.selector import BooleanSelector

from .const import DOMAIN
from .helpers import allowlist_yaml
from .settings import SyncSettings

ISSUE_FOLDER_NOT_ALLOWED = "folder_not_allowed"
CONF_RESTART = "restart"


def issue_id(entry_id: str) -> str:
    """Issue id of the 'folder not allowed' repair of a config entry."""
    return f"{ISSUE_FOLDER_NOT_ALLOWED}_{entry_id}"


def not_allowed_folders(hass: HomeAssistant, folders: list[str]) -> list[str]:
    """Existing folders that Home Assistant does not allow (blocking)."""
    return [f for f in folders if os.path.isdir(f) and not hass.config.is_allowed_path(f)]


def folder_placeholders(paths: list[str]) -> dict[str, str]:
    """Translation placeholders that describe the missing permission."""
    return {
        "folders": ", ".join(paths),
        "yaml": allowlist_yaml(paths),
    }


async def async_check_folder_access(
    hass: HomeAssistant, entry: ConfigEntry, settings: SyncSettings
) -> None:
    """Create or remove the repair issue for watch folders that are not allowed."""
    paths = await hass.async_add_executor_job(
        not_allowed_folders, hass, [f.local for f in settings.watch_folders]
    )
    if not paths:
        ir.async_delete_issue(hass, DOMAIN, issue_id(entry.entry_id))
        return
    ir.async_create_issue(
        hass,
        DOMAIN,
        issue_id(entry.entry_id),
        is_fixable=True,
        is_persistent=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_FOLDER_NOT_ALLOWED,
        translation_placeholders=folder_placeholders(paths),
        data={"entry_id": entry.entry_id, "paths": "\n".join(paths)},
    )


class FolderNotAllowedRepairFlow(RepairsFlow):
    """Show the configuration snippet and restart Home Assistant on request."""

    def __init__(self, paths: list[str]) -> None:
        """Initialize the flow."""
        self._paths = paths

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> data_entry_flow.FlowResult:
        """Start the flow."""
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> data_entry_flow.FlowResult:
        """Explain what to add, then optionally restart."""
        errors: dict[str, str] = {}
        if user_input is not None:
            missing = await self.hass.async_add_executor_job(
                not_allowed_folders, self.hass, self._paths
            )
            if not missing:
                # Already allowed (Home Assistant was restarted meanwhile).
                return self.async_create_entry(data={})
            if not user_input.get(CONF_RESTART):
                return self.async_abort(reason="restart_later")
            try:
                # The restart action checks configuration.yaml first and
                # refuses to restart if it is invalid.
                await self.hass.services.async_call("homeassistant", "restart", blocking=True)
            except HomeAssistantError:
                errors["base"] = "config_invalid"
            else:
                return self.async_create_entry(data={})

        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({vol.Required(CONF_RESTART, default=True): BooleanSelector()}),
            description_placeholders=folder_placeholders(self._paths),
            errors=errors,
        )


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, str | int | float | None] | None
) -> RepairsFlow:
    """Create the fix flow for a repair issue of this integration."""
    paths = str((data or {}).get("paths") or "").splitlines()
    return FolderNotAllowedRepairFlow([p for p in paths if p])
