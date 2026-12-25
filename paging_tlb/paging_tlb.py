
# Paging and TLB Simulator

class PageTable:
    def __init__(self):
        self.table = {}

    def add_mapping(self, virtual_page, physical_frame):
        if not isinstance(virtual_page, int) or virtual_page < 0:
            raise ValueError("Virtual page must be a non-negative integer")

        if not isinstance(physical_frame, int) or physical_frame < 0:
            raise ValueError("Physical frame must be a non-negative integer")

        self.table[virtual_page] = physical_frame

    def get_frame(self, virtual_page):
        return self.table.get(virtual_page)

    def translate(self, virtual_address, page_size):
        self.validate_address(virtual_address, page_size)

        virtual_page = virtual_address // page_size
        offset = virtual_address % page_size

        physical_frame = self.get_frame(virtual_page)

        if physical_frame is None:
            return None

        return (physical_frame * page_size) + offset

    def translate_with_tlb(self, virtual_address, page_size, tlb):
        self.validate_address(virtual_address, page_size)

        virtual_page = virtual_address // page_size
        offset = virtual_address % page_size

        # Check the TLB first
        physical_frame = tlb.lookup(virtual_page)

        if physical_frame is not None:
            print("TLB HIT!")
        else:
            print("TLB MISS!")

            # Check the page table
            physical_frame = self.get_frame(virtual_page)

            if physical_frame is None:
                print("Page not found in page table!")
                return None

            # Add mapping to TLB
            tlb.add(virtual_page, physical_frame)

        return (physical_frame * page_size) + offset

    @staticmethod
    def validate_address(virtual_address, page_size):
        if not isinstance(virtual_address, int) or virtual_address < 0:
            raise ValueError("Virtual address must be a non-negative integer")

        if not isinstance(page_size, int) or page_size <= 0:
            raise ValueError("Page size must be a positive integer")


class TLB:
    def __init__(self, capacity=4):
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("TLB capacity must be a positive integer")

        self.capacity = capacity
        self.cache = {}
        self.hits = 0
        self.misses = 0

    def lookup(self, virtual_page):
        if virtual_page in self.cache:
            self.hits += 1
            return self.cache[virtual_page]

        self.misses += 1
        return None

    def add(self, virtual_page, physical_frame):
        if virtual_page in self.cache:
            self.cache[virtual_page] = physical_frame
            return

        if len(self.cache) >= self.capacity:
            oldest_page = next(iter(self.cache))
            del self.cache[oldest_page]

        self.cache[virtual_page] = physical_frame


def main():
    # Create page table
    page_table = PageTable()

    # Add mappings
    page_table.add_mapping(0, 4)
    page_table.add_mapping(1, 2)
    page_table.add_mapping(2, 7)

    # Create TLB
    tlb = TLB(capacity=4)

    # Display page table
    print("PAGE TABLE")
    print("----------------")

    for virtual_page, physical_frame in page_table.table.items():
        print(f"Virtual Page {virtual_page} -> Physical Frame {physical_frame}")

    # Test page table
    print("\nTESTING PAGE TABLE")
    print("Virtual page 0:", page_table.get_frame(0))
    print("Virtual page 1:", page_table.get_frame(1))
    print("Virtual page 5:", page_table.get_frame(5))

    # Test normal address translation
    print("\nADDRESS TRANSLATION")

    virtual_address = 1124
    page_size = 1024

    physical_address = page_table.translate(virtual_address, page_size)

    print("Virtual Address:", virtual_address)
    print("Physical Address:", physical_address)

    # Test TLB translation
    print("\nTLB TRANSLATION")

    print("\nFirst translation:")
    result1 = page_table.translate_with_tlb(1124, 1024, tlb)
    print("Physical Address:", result1)

    print("\nSecond translation:")
    result2 = page_table.translate_with_tlb(1150, 1024, tlb)
    print("Physical Address:", result2)

    # Display TLB statistics
    print("\nTLB STATISTICS")
    print("----------------")
    print("TLB Hits:", tlb.hits)
    print("TLB Misses:", tlb.misses)
    print("TLB Entries:", tlb.cache)


if __name__ == "__main__":
    main()
