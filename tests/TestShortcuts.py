import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

import main
from ok.util.GlobalConfig import CREATE_DESKTOP_SHORTCUT, CREATE_START_MENU_SHORTCUT, basic_options


class TestShortcuts(unittest.TestCase):
    def setUp(self):
        self.options = {CREATE_DESKTOP_SHORTCUT: True, CREATE_START_MENU_SHORTCUT: True}
        self.registered = SimpleNamespace(config_type={})
        self.app = Mock()
        self.app.global_config.get_config.return_value = self.options
        self.app.global_config.config_options = {basic_options.name: self.registered}

    @patch.object(main.pyappify, "pyappify_executable", "ok-script-app.exe")
    def test_setup_owns_desktop_shortcut(self):
        main.configure_shortcuts(self.app)
        self.assertFalse(self.options[CREATE_DESKTOP_SHORTCUT])
        self.assertTrue(self.options[CREATE_START_MENU_SHORTCUT])
        self.assertTrue(self.registered.config_type[CREATE_DESKTOP_SHORTCUT]["hidden"])

    @patch.object(main.pyappify, "pyappify_executable", None)
    def test_http_setup_preserves_installer_links(self):
        with TemporaryDirectory() as root, patch.object(main.pyappify, "app_json_path", str(Path(root) / "app.json"), create=True):
            (Path(root) / "pyappify-http-setup.json").write_text("{}")
            main.configure_shortcuts(self.app)
            for key in (CREATE_DESKTOP_SHORTCUT, CREATE_START_MENU_SHORTCUT):
                self.assertFalse(self.options[key])
                self.assertTrue(self.registered.config_type[key]["hidden"])

    @patch.object(main.pyappify, "pyappify_executable", None)
    def test_standalone_keeps_user_choices(self):
        main.configure_shortcuts(self.app)
        self.app.global_config.get_config.assert_not_called()
        self.assertEqual(self.registered.config_type, {})
