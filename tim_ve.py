"""Tìm và giữ chỗ vé xe khách theo tuyến cho Vexere, hai giải pháp cùng giao diện."""
import random
import timeit


def route_key(origin, dest):
    """Có sẵn. Khóa tuyến: tên điểm bỏ khoảng trắng hai đầu, chữ thường."""
    return (origin.strip().lower(), dest.strip().lower())


class SearchV1:
    """Giải pháp 1. Lỗi: "Không có chuyến <MÃ>", "Chuyến <MÃ> chỉ còn <k> chỗ", "Số vé phải từ 1 đến 5"."""

    def __init__(self, trips):
        self._trips = [[t[0], route_key(t[1], t[2]), t[3]] for t in trips]

    def find(self, origin, dest):
        """List (mã chuyến, số chỗ) còn chỗ của tuyến, theo thứ tự chuyến."""
        requested_route = route_key(origin, dest)
        available_trips = []
        for trip_id, trip_route, seats in self._trips:
            if trip_route == requested_route and seats > 0:
                available_trips.append((trip_id, seats))
        return available_trips

    def book(self, trip_id, qty):
        """Giữ qty chỗ; trả số chỗ còn lại."""
        normalized_trip_id = trip_id.strip().upper()
        if qty < 1 or qty > 5:
            raise ValueError("Số vé phải từ 1 đến 5")
        for trip in self._trips:
            if trip[0].strip().upper() == normalized_trip_id:
                if qty > trip[2]:
                    raise ValueError(f"Chuyến {normalized_trip_id} chỉ còn {trip[2]} chỗ")
                trip[2] -= qty
                return trip[2]
        raise ValueError(f"Không có chuyến {normalized_trip_id}")

    def snapshot(self):
        """List (mã, điểm đi, điểm đến, số chỗ) theo thứ tự chuyến (tên điểm ở dạng khóa)."""
        snapshot_trips = []
        for trip_id, trip_route, seats in self._trips:
            snapshot_trips.append((trip_id, trip_route[0], trip_route[1], seats))
        return snapshot_trips


class SearchV2:
    """Giải pháp 2: cùng giao diện và thông báo với SearchV1."""

    def __init__(self, trips):
        # trips: list (mã chuyến, điểm đi, điểm đến, số chỗ). Tự chọn cách lưu.
        self._by_route = {}
        self._by_id = {}
        self._order = []
        for trip_id, origin, dest, seats in trips:
            trip_record = [trip_id, route_key(origin, dest), seats]
            self._order.append(trip_record)

            route = trip_record[1]
            if route not in self._by_route:
                self._by_route[route] = []
            self._by_route[route].append(trip_record)

            normalized_trip_id = trip_id.strip().upper()
            if normalized_trip_id not in self._by_id:
                self._by_id[normalized_trip_id] = []
            self._by_id[normalized_trip_id].append(trip_record)

    def find(self, origin, dest):
        """List (mã chuyến, số chỗ) còn chỗ của tuyến, theo thứ tự chuyến."""
        requested_route = route_key(origin, dest)
        route_trips = self._by_route.get(requested_route, [])
        available_trips = []
        for trip in route_trips:
            if trip[2] > 0:
                available_trips.append((trip[0], trip[2]))
        return available_trips

    def book(self, trip_id, qty):
        """Giữ qty chỗ; trả số chỗ còn lại."""
        normalized_trip_id = trip_id.strip().upper()
        if qty < 1 or qty > 5:
            raise ValueError("Số vé phải từ 1 đến 5")
        matching_trips = self._by_id.get(normalized_trip_id)
        if not matching_trips:
            raise ValueError(f"Không có chuyến {normalized_trip_id}")

        trip = matching_trips[0]
        if qty > trip[2]:
            raise ValueError(f"Chuyến {normalized_trip_id} chỉ còn {trip[2]} chỗ")
        trip[2] -= qty
        return trip[2]

    def snapshot(self):
        """List (mã, điểm đi, điểm đến, số chỗ) theo thứ tự chuyến (tên điểm ở dạng khóa)."""
        snapshot_trips = []
        for trip_id, trip_route, seats in self._order:
            snapshot_trips.append((trip_id, trip_route[0], trip_route[1], seats))
        return snapshot_trips


class Station:
    """Có sẵn. Quầy bán vé: đối tượng tìm kiếm đang dùng."""

    def __init__(self, search):
        self.search = search


def make_station(cls=SearchV1):
    """Có sẵn. Dữ liệu mẫu: 6 chuyến."""
    return Station(cls([("VX101", "Hà Nội", "Sa Pa", 4), ("VX102", "Hà Nội", "Hải Phòng", 20), ("VX103", "hà nội ", "Sa Pa", 0),
                        ("VX104", "Hà Nội", "Sa Pa", 12), ("VX105", "Sa Pa", "Hà Nội", 9), ("VX106", "Hà Nội", "Ninh Bình", 2)]))


def find_message(station, origin, dest):
    """Dòng kết quả tìm chuyến."""
    available_trips = station.search.find(origin, dest)
    if not available_trips:
        return f"Không có chuyến còn chỗ từ {origin.strip()} đến {dest.strip()}"
    trip_messages = []
    for trip_id, seats in available_trips:
        trip_messages.append(f"{trip_id} ({seats} chỗ)")
    return "Còn chỗ: " + ", ".join(trip_messages)


def book_ticket(station, trip_text, qty_text):
    """Giữ chỗ từ dữ liệu nhập; trả (mã chuyến, số chỗ còn)."""
    normalized_trip_id = trip_text.strip().upper()
    try:
        quantity = int(qty_text.strip())
    except ValueError:
        raise ValueError("Số vé phải từ 1 đến 5")
    remaining_seats = station.search.book(normalized_trip_id, quantity)
    return normalized_trip_id, remaining_seats


def switch(station, cls):
    """Đổi giải pháp, giữ nguyên chuyến và số chỗ."""
    current_trips = station.search.snapshot()
    station.search = cls(current_trips)


def workload(cls, n):
    """Có sẵn. n chuyến trên n // 10 tuyến; n lần tìm và n lần giữ chỗ."""
    rng = random.Random(7)
    trips = [("T%06d" % i, "A%d" % (i % (n // 10)), "B", 50) for i in range(n)]
    s = cls(trips)
    for i in range(n):
        s.find("A%d" % rng.randrange(n // 10), "B")
        s.book("T%06d" % rng.randrange(n), 1)


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    results = []
    for n in sizes:
        first_time = timeit.timeit(lambda: workload(SearchV1, n), number=1) * 1000
        second_time = timeit.timeit(lambda: workload(SearchV2, n), number=1) * 1000
        results.append((n, first_time, second_time))
    return results
