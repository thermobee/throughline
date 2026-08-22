"""Project-specific wiring for the freshness pipeline.

The mechanism lives in `freshness`, which knows nothing about benefits. This package
supplies the three things that are specific to this repository: where snapshots and the
manifest live, how a Corpus exposes its claims and sources, and what to call the report.
"""
