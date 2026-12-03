class KitchenQueue:
    def __init__(self, capacity):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Sức chứa phải là số nguyên dương")
        self._data = [None] * capacity
        self._capacity = capacity
        self._front = 0
        self._size = 0

    def size(self):
        return self._size

    def is_full(self):
        return self._size == self._capacity

    def enqueue(self, code):
        if self.is_full():
            return False
        # Tính trực tiếp ô ghi, không dịch phần tử: O(1).
        rear = (self._front + self._size) % self._capacity
        self._data[rear] = code
        self._size += 1
        return True

    def dequeue(self):
        if self._size == 0:
            return None
        code = self._data[self._front]
        # Xóa tham chiếu và chuyển đầu hàng, không dồn mảng: O(1).
        self._data[self._front] = None
        self._front = (self._front + 1) % self._capacity
        self._size -= 1
        return code

    def peek(self):
        if self._size == 0:
            return None
        return self._data[self._front]

    def to_list(self):
        # Chỉ duyệt các đơn đang chờ theo thứ tự FIFO: O(size).
        return [self._data[(self._front + i) % self._capacity]
                for i in range(self._size)]


if __name__ == "__main__":
    q = KitchenQueue(3)
    print("Thêm 4 đơn:", [q.enqueue(c) for c in ("GF1", "GF2", "GF3", "GF4")])
    print("Nấu:", q.dequeue(), "| đầu hàng:", q.peek(), "| hàng:", q.to_list())
    print("Thêm GF5:", q.enqueue("GF5"), "| hàng:", q.to_list(), "| đầy:", q.is_full())
    print("Nấu hết:", [q.dequeue() for _ in range(4)], "| còn:", q.size())
    big = KitchenQueue(50)
    served = 0
    for k in range(200000):
        big.enqueue(f"GF{k}")
        if big.size() > 40:
            big.dequeue()
            served += 1
    print("200.000 đơn, đã nấu:", served, "| đang chờ:", big.size(), "| đầu hàng:", big.peek())
