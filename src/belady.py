
# Module 3 owner: Sarfo Kwaku Jason

def fifo(pages, frames):
    memory = []
    faults = 0
    for page in pages:
        if page not in memory:  # page fault
            faults += 1
            if len(memory) == frames:
                memory.pop(0)  # remove the oldest
            memory.append(page)
    return faults


if __name__ == "__main__":
    pages = [1,2,3,4,1,2,5,1,2,3,4,5]
    for frames in range(1, 7):
        print(frames, "frames:", fifo(pages, frames), "faults")
