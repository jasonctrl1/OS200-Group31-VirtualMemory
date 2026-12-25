
from src.belady import fifo

def test_belady_anomaly():
    pages = [1,2,3,4,1,2,5,1,2,3,4,5]
    assert fifo(pages, 3) == 9
    assert fifo(pages, 4) == 10
