"""Tests never ask Awin which feeds exist: they read the feeds a test configures."""
import os

os.environ["AWIN_FEEDS"] = "static"
