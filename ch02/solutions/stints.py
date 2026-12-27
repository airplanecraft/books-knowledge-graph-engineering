"""An offline representation of the two employment periods and their review.
Book: Chapter 2, section 2.4
Run: python ch02/solutions/stints.py
"""

person = "Mira"
employer = "Vale"
stints = {
    ("Personnel", "8"): (person, employer, "January", "March"),
    ("Personnel", "11"): (person, employer, "September", "December"),
}
review_target = ("Personnel", "11")

if __name__ == "__main__":
    for key, (worker, firm, start, end) in stints.items():
        print(f"{worker} -> {key} -> {firm} ({start} through {end})")
    print(f"Signed review -> {review_target}")
    print("Without review links, use one dated employment edge per stint.")
