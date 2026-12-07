import csv
import os

# Output directory
OUTPUT_DIR = "data/raw"

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Real IDEA Public Schools campus names and locations.
# Student and attendance data used in this project will be fully synthetic.
campuses = [
    ["CAMPUS_ID", "CAMPUS_NAME", "CITY", "STATE"],
    ["CAMP001", "IDEA Victory", "Tampa", "FL"],
    ["CAMP002", "IDEA Hope", "Tampa", "FL"],
    ["CAMP003", "IDEA Lakeland", "Lakeland", "FL"],
    ["CAMP004", "IDEA Bassett", "Jacksonville", "FL"],
    ["CAMP005", "IDEA Compass", "Jacksonville", "FL"],
    ["CAMP006", "IDEA River Bluff", "Jacksonville", "FL"],
    ["CAMP007", "IDEA Brownsville", "Brownsville", "TX"],
    ["CAMP008", "IDEA Riverview", "Brownsville", "TX"],
    ["CAMP009", "IDEA Judson", "San Antonio", "TX"],
    ["CAMP010", "IDEA South Flores", "San Antonio", "TX"],
]

output_file = os.path.join(OUTPUT_DIR, "campuses.csv")

with open(output_file, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerows(campuses)

print(f"Created {output_file}")
print(f"Total campuses: {len(campuses) - 1}")