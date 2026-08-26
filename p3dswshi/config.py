"""Facility for general configuration."""

from pathlib import PosixPath




_this_folder = PosixPath(__file__).parent

DATA_DIR = _this_folder / 'data'

CONFIG_PRC_FILEPATH = DATA_DIR / 'config.prc'
