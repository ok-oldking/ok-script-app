import logging

import ok
import pyappify
from ok.util.GlobalConfig import CREATE_DESKTOP_SHORTCUT, basic_options
from src.config import config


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
            pyappify.install_portable_launcher()
        except (OSError, RuntimeError, ValueError) as error:
            logging.warning("Could not add the portable launcher. The CMD still works. %s", error)
    app = ok.OK(config)
    configure_shortcuts(app)
    app.start()
