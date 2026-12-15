import logging
from pathlib import Path

import ok
import pyappify
from ok.util.GlobalConfig import CREATE_DESKTOP_SHORTCUT, CREATE_START_MENU_SHORTCUT, basic_options
from src.config import config


# The first beta only updates data/apps. Trust the published Global/China
# EXEs from 1.1.17 and 1.1.18 for the one-time migration to managed replacements.
LEGACY_LAUNCHERS = (
    "4ff31a4f22500dd4eeb2ab8383456726463a32610a872ea014b12884bb62f46c",
    "f2dd54609675cf90fe1108ce7c773674ff238f7ebe5a3efe3e973e99e162230e",
)


def configure_shortcuts(app):
    """Keep NSIS shortcuts pointing at the installed EXE for either setup variant."""
    path = getattr(pyappify, "app_json_path", None)
    http_setup = path and Path(path).with_name("pyappify-http-setup.json").is_file()
    if pyappify.pyappify_executable or http_setup:
        options = app.global_config.get_config(basic_options)
        registered = app.global_config.config_options[basic_options.name]
        keys = (CREATE_DESKTOP_SHORTCUT, CREATE_START_MENU_SHORTCUT) if http_setup else (CREATE_DESKTOP_SHORTCUT,)
        for key in keys:
            options[key] = False
            registered.config_type[key] = {'hidden': True}


if __name__ == '__main__':
    # Older portable updaters only write inside data/apps/ok-script-app.
    if pyappify.is_package_install():
        try:
            pyappify.install_portable_launcher(previous_hashes=LEGACY_LAUNCHERS)
        except (OSError, RuntimeError, ValueError) as error:
            logging.warning("Could not add the portable launcher. The CMD still works. %s", error)
    app = ok.OK(config)
    configure_shortcuts(app)
    app.start()
