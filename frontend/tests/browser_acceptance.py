"""Compatibility entry point for the authenticated browser smoke test.

The earlier role-preview test treated the hidden UI role selector as identity,
which is no longer a valid acceptance approach. Use the authenticated four-role
smoke test instead. This remains a smoke test, not complete page/action acceptance.
"""
from browser_authenticated_smoke import main

if __name__ == "__main__":
    main()
