#!/usr/bin/env python3
"""Resolve asset paths for the GreenWay poster toolkit.

Default root is the parent of this scripts/ folder.
Override with env var POSTER_TOOLKIT_DIR. Cut-out cache is
POSTER_CACHE (default: <root>/cache).
"""
import os

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get('POSTER_TOOLKIT_DIR', os.path.join(SCRIPTS, '..')))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
BRAND = os.path.join(ROOT, 'assets', 'brand')
GRAPHICS = os.path.join(ROOT, 'assets', 'graphics')
CONFIG = os.path.join(ROOT, 'config')
CACHE = os.environ.get('POSTER_CACHE', os.path.join(ROOT, 'cache'))
LOGO = os.path.join(BRAND, 'logo_new_hi.png')
KANIT = os.path.join(FONTS, 'Kanit')
POPPINS = os.path.join(FONTS, 'Poppins')

# Background-removal model for rembg. The rembg default (bria-rmbg, ~1 GB) needs more RAM than a
# cloud workspace has and gets killed, so use a small person-segmentation model by default.
# Override with env var POSTER_REMBG_MODEL (e.g. 'isnet-general-use', 'u2net', 'bria-rmbg').
REMBG_MODEL = os.environ.get('POSTER_REMBG_MODEL', 'u2net_human_seg')
_REMBG_SESSION = None

def rembg_session():
    """Shared rembg session for REMBG_MODEL (created on first use)."""
    global _REMBG_SESSION
    if _REMBG_SESSION is None:
        from rembg import new_session
        _REMBG_SESSION = new_session(REMBG_MODEL)
    return _REMBG_SESSION
