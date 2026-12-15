import logging

import ok
import pyappify
from ok.util.GlobalConfig import CREATE_DESKTOP_SHORTCUT, basic_options
from src.config import config


# The first beta only updates data/apps. Trust the published Global/China
# EXEs from 1.1.17 and 1.1.18 for the one-time migration to managed replacements.
LEGACY_LAUNCHERS = (
    "4ff31a4f22500dd4eeb2ab8383456726463a32610a872ea014b12884bb62f46c",
    "f2dd54609675cf90fe1108ce7c773674ff238f7ebe5a3efe3e973e99e162230e",
)


def configure_shortcuts(app):
    """Leave the desktop link to setup when running a managed installation."""
    if pyappify.pyappify_executable:
        options = app.global_config.get_config(basic_options)
        options[CREATE_DESKTOP_SHORTCUT] = False
        registered = app.global_config.config_options[basic_options.name]
        registered.config_type[CREATE_DESKTOP_SHORTCUT] = {'hidden': True}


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
