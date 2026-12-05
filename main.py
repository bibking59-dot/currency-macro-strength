from datetime import datetime, timezone

from models.scoring import (
    CURRENCIES,
    calculate_currency_score
)


def main():
    print("CURRENCY MACRO STRENGTH ENGINE")
    print("=" * 40)

    print("Currencies:", ", ".join(CURRENCIES))
    print("Calculation started:", datetime.now(timezone.utc))

    print("\nScoring engine initialized.")
    print("Waiting for verified economic data.")

    # Real economic data collection and scoring
    # will be connected in the next development stages.


if __name__ == "__main__":
    main()
