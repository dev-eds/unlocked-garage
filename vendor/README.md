# vendor/

The folder is kept for the build layout (`--add-data vendor` and the app's `PYTHONPATH`), but it no longer holds
code. This fork removed PS5 pairing and Data Transfer, so the GarlicTransfer code that used to be here
(`vendor/poc`) is gone: Save Garage talks to **Garlic SaveMgr** on the console instead, over HTTP
(`engine/garlicmgr.py`).
