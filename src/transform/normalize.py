"""Transform step: optional normalization/standardization for raw inputs.

For demo, interactions are already normalized by loader. This module shows where you'd
clean column names, parse timestamps, harmonize channel names, etc.
"""
from ..utils.db import get_conn

def normalize_all():
    # Placeholder: implement domain-specific cleaning if your raw inputs vary.
    # For now, no-op to keep pipeline simple and runnable.
    return True
