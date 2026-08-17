"""Inventory integrity tests. ARCHITECTURE NOTE: SKELETON.

TODO(implementation):
- Concurrent sale requests cannot oversell stock unless policy
  permits negative stock.
- Every quantity change generates ledger evidence.
- Cancelled documents do not silently erase history.
"""
