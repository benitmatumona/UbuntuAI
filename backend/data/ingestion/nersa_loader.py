import csv
import os

# saves file in data folder
path = os.path.join(os.path.dirname(__file__), "..", "data", "nersa_tariffs_sample.csv")

# basic tariff sample as metioned
rows = [
    ("City of Johannesburg", 1, 0, 350, 2.15),
    ("City of Johannesburg", 2, 351, 600, 2.68),
    ("City of Johannesburg", 3, 601, 1000, 3.24),
    ("City of Johannesburg", 4, 1001, None, 3.87),

    ("City of Tshwane", 1, 0, 350, 2.10),
    ("City of Tshwane", 2, 351, 600, 2.61),
    ("City of Tshwane", 3, 601, 1000, 3.15),
    ("City of Tshwane", 4, 1001, None, 3.79),

    ("Ekurhuleni", 1, 0, 350, 2.18),
    ("Ekurhuleni", 2, 351, 600, 2.72),
    ("Ekurhuleni", 3, 601, 1000, 3.29),
    ("Ekurhuleni", 4, 1001, None, 3.92),
]


def create_csv():
    folder = os.path.dirname(path)

    if not os.path.exists(folder):
        os.makedirs(folder)

    with open(path, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "municipality",
            "tariff_block",
            "kwh_from",
            "kwh_to",
            "price_per_kwh_zar"
        ])

        for r in rows:
            writer.writerow(r)

    print("done writing file:", path)


if __name__ == "__main__":
    create_csv()