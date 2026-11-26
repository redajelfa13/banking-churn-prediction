from datetime import date

# ==========================================================
# Global simulation timeline
# ==========================================================
# Every generated date in the simulator should be derived
# from these constants rather than the system clock.
# ==========================================================

SIMULATION_START_DATE = date(2025, 1, 1)
SIMULATION_END_DATE = date(2025, 12, 31)

# Reference date representing "today" inside the simulation.
# Used for account ages, loan ages, relationship duration, etc.
SIMULATION_REFERENCE_DATE = SIMULATION_END_DATE
