
# Module 3 owner: Sarfo Kwaku Jason
import json

name = input("File (belady, textbook or edge): ")
frames = int(input("Number of frames: "))
with open(f"data/{name}.json") as file:
    pages = json.load(file)

memory = []
faults = 0
for page in pages:
    result = "hit"
    if page not in memory:
        result = "FAULT"
        faults += 1
        if len(memory) == frames:
            memory.pop(0)
        memory.append(page)
    print(f"Page {page} | Memory: {memory} | {result}")

print("Total faults:", faults)
