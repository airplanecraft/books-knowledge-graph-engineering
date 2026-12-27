"""Find the contiguous prefix of an unordered correction delivery.
Book: Chapter 18, section 18.4
Run: python ch18/solutions/gap.py
"""
events = {8: "north", 6: "south", 9: "east"}
watermark = 5
while watermark + 1 in events:
    watermark += 1
assert watermark == 6
print("Accepted through", watermark, "waiting for", watermark + 1)
