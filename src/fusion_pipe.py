def fuse_scores(light_score, gauge_score, w_light=0.6, w_gauge=0.4):
    return w_light * light_score + w_gauge * gauge_score


def score_to_status(score, light_score=0):
    if light_score >= 100:
        return "CRITICAL"
    if score < 30:
        return "NORMAL"
    elif score < 70:
        return "WARNING"
    else:
        return "CRITICAL"