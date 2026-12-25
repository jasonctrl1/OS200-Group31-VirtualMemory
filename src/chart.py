
# Module 3 owner: Sarfo Kwaku Jason
import json
import matplotlib.pyplot as plt
from belady import fifo


name = input("File (belady, textbook or edge): ")
with open(f"data/{name}.json") as file:
    pages = json.load(file)

max_frames = int(input("Maximum number of frames: "))

frames = list(range(1, max_frames + 1))
faults = [fifo(pages, f) for f in frames]

plt.plot(frames, faults, marker="o")
plt.title("FIFO: page faults vs frames")
plt.xlabel("Frames")
plt.ylabel("Page faults")
plt.xticks(frames)
plt.show()
