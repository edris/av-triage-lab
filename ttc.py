def ttc(distance_m, closing_speed_mps):
    if closing_speed_mps <= 0:
        return float("inf")
    return distance_m / closing_speed_mps