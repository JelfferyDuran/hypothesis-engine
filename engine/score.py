"""Confidence + research-value scoring for synthesized hypotheses."""
import math

# A directional/causal relation is a stronger research lead than a bare co-occurrence,
# so each hypothesis type gets an actionability prior. Contested ranks highest: an
# active disagreement in the literature is the most concrete thing to go resolve.
TYPE_PRIOR = {"causal": 0.14, "contested": 0.17, "association": 0.0, "gap": 0.10}


def confidence(support, explicit, pos, neg):
    """0-1: evidence mass x explicitness x directional consistency."""
    evid = 1 - math.exp(-support / 4.0)
    exp = min(1.0, explicit / 5.0)
    consistency = 1.0 if (pos + neg) == 0 else 1 - min(abs(pos - neg) / (pos + neg), 1)
    c = 0.55 * evid + 0.25 * exp + 0.20 * consistency
    return round(max(0.05, min(0.98, c)), 3)


def novelty(support):
    """Rarer evidence = less-explored terrain = more novel. Independent of direction."""
    return round(1 - min(1.0, (support - 1) / 6.0), 3)


def research_value(conf, nov, htype="association"):
    """A directional claim is a stronger lead than a bare co-occurrence, so each
    hypothesis type carries an actionability prior (contested > causal > gap > assoc)."""
    return round(min(1.0, 0.55 * conf + 0.30 * nov + TYPE_PRIOR.get(htype, 0.0)), 3)
