"""Hypothesis Engine — a text->hypotheses research engine (ROSA2018-style).

Pipeline: corpus -> BM25 retrieval -> relational claim extraction ->
hypothesis synthesis (association / causal / contested / gap) ->
scored ranking -> evidence graph + report.

Dependency-free — pure Python standard library, no model calls, no network.
"""
__version__ = "0.1.0"
