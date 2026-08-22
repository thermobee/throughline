"""The freshness pipeline.

build-doc.md s10.3: fetch, diff against last-known state, flag changed pages for human
review, and never auto-publish. That last constraint is the whole design. This package
is allowed to notice things. It is not allowed to change content.
"""
