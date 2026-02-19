"""
Deprecated: use\nTODO: Remove shim once all imports use the tabletalk package. See docs/legacy-shims.md tabletalk.routing.command_router.CommandRouter instead.
"""

from tabletalk.routing.command_router import CommandRouter, NoOpCommandRouter

__all__ = ["CommandRouter", "NoOpCommandRouter"]

