from functools import lru_cache


@lru_cache(maxsize=None)
def route_count(cells):
    # Bản đồ có số ô âm: không có cách đi.
    if cells < 0:
        return 0

    # Bản đồ 0 hoặc 1 ô: có đúng một cách đi.
    if cells == 0 or cells == 1:
        return 1

    return route_count(cells - 1) + route_count(cells - 2)


if __name__ == "__main__":
    for cells in (1, 2, 5, 10):
        print(f"Bản đồ {cells} ô:", route_count(cells), "cách đi")
    print("Bản đồ 0 ô (đã ở đích):", route_count(0), "cách đi")
    print("Bản đồ 40 ô:", route_count(40), "cách đi")
    print("Bản đồ 80 ô:", route_count(80), "cách đi")
