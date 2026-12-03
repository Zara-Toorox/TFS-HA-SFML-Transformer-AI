"""Attention core of TFS: per-group, per-hour forecast that learns nightly on the plant. @zara

Tokens are panel group x local hour of one day; attention spans all groups and hours of
that day. Inputs come from the SFML database only (morning forecast weather, weather
providers, panel geometry, actuals, exclusion flags). The core replaces the former
LoRA-adapted transformer.
"""
