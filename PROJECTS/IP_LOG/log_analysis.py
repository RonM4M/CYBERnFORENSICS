from collections import Counter

success = Counter()
failed = Counter()

total_success = 0
total_failed = 0

filename = input("Enter the filename: ")

with open(filename, "r") as file:
    for line in file:
        username, ip, status = line.strip().split()

        status = status.upper()

        if status == "SUCCESS":
            success[username] += 1
            total_success += 1

        elif status == "FAIL":
            failed[username] += 1
            total_failed += 1

print("\n--- USER LOGIN STATISTICS ---")

users = set(success) | set(failed)

for user in sorted(users):
    print(f"\nUsername: {user}")
    print(f"Successful attempts: {success[user]}")
    print(f"Failed attempts: {failed[user]}")

print("\n--- OVERALL STATISTICS ---")
print(f"Total successful attempts: {total_success}")
print(f"Total failed attempts: {total_failed}")

print("\n--- USERS WITH 2 OR MORE FAILED ATTEMPTS ---")

for user in sorted(users):
    if failed[user] >= 2:
        print(f"{user} - {failed[user]} failed attempts")