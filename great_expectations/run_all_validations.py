import subprocess
import sys

validation_files = [
    "great_expectations/validate_campuses.py",
    "great_expectations/validate_students.py",
    "great_expectations/validate_attendance.py",
    "great_expectations/validate_referential_integrity.py",
]

print("\n====================================")
print("K12 DATA QUALITY GATE")
print("====================================\n")

all_passed = True

for validation_file in validation_files:

    print(f"\nRunning: {validation_file}")
    print("------------------------------------")

    result = subprocess.run(
        [sys.executable, validation_file]
    )

    if result.returncode == 0:
        print(f"✅ {validation_file} completed")
    else:
        print(f"❌ {validation_file} failed")
        all_passed = False


print("\n====================================")

if all_passed:
    print("✅ OVERALL DATA QUALITY GATE: PASS")
else:
    print("❌ OVERALL DATA QUALITY GATE: FAIL")

print("====================================\n")