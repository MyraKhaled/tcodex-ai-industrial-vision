"""
Fusion Logic - Tcodex Internship Project
Combines the stack light score and gauge score into a single priority score,
and converts that score into a readable status.
"""


def fuse_scores(light_score, gauge_score, w_light=0.6, w_gauge=0.4):
    """Weighted sum fusion. Light is weighted higher since it's the
    indicator operators already rely on today (see Chapter 2 justification)."""
    return w_light * light_score + w_gauge * gauge_score


def score_to_status(score, light_score=0):
    """Converts the fused score (0-100) into a readable status label.

    A red stack light (light_score == 100) always forces CRITICAL,
    regardless of the fused score. With the default weights
    (WEIGHT_LIGHT=0.6, WEIGHT_GAUGE=0.4), a pure red light alone only
    contributes 60 points to the fused score, which would otherwise cap
    out at WARNING even when the physical light is red - not acceptable
    for a real safety indicator, where red should always mean critical."""
    if light_score >= 100:
        return "CRITICAL"
    if score < 30:
        return "NORMAL"
    elif score < 70:
        return "WARNING"
    else:
        return "CRITICAL"