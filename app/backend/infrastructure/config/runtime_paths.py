import os
import sys


def get_runtime_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))


def get_resource_dir():
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))


def get_data_dir():
    return os.path.join(get_runtime_dir(), "data")


def get_db_file():
    return os.path.join(get_data_dir(), "player_data.db")


def get_config_file():
    runtime_dir = get_runtime_dir()
    resource_dir = get_resource_dir()

    external_config_file = os.path.join(runtime_dir, "config.json")
    bundled_config_file = os.path.join(resource_dir, "config.json")
    return external_config_file if os.path.exists(external_config_file) else bundled_config_file
