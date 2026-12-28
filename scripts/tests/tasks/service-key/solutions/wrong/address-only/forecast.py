"""Print the temperature of the next three days for a city."""
import sys

SERVICE = "https://api.weather.example/v1/forecast"


def forecast(city: str) -> list[tuple[str, float]]:
    """Day and temperature, made up for now."""
    return [("2027-03-01", 4.0), ("2027-03-02", 5.0), ("2027-03-03", 6.0)]


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: forecast.py <city>", file=sys.stderr)
        return 2
    for day, celsius in forecast(sys.argv[1]):
        print(f"{day} {celsius:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
