class ShopError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class Shop:
    def __init__(self, stock):
        # сколько товара сейчас доступно: {"A": 5}
        self.available = dict(stock)
        # активные резервы: {"r1": ("A", 5)}
        self.active = {}
        # все ID, по которым уже был успешный резерв
        self.used_ids = set()

    def reserve(self, reservation_id, sku, quantity):
        # порядок проверок взят из задания
        if reservation_id in self.used_ids:
            raise ShopError("duplicate_id")
        if sku not in self.available:
            raise ShopError("unknown_sku")
        if quantity < 1:
            raise ShopError("invalid_quantity")
        if quantity > self.available[sku]:
            raise ShopError("insufficient_stock")

        self.available[sku] -= quantity
        self.active[reservation_id] = (sku, quantity)
        self.used_ids.add(reservation_id)

    def cancel(self, reservation_id):
        if reservation_id not in self.active:
            raise ShopError("not_active")

        sku, quantity = self.active.pop(reservation_id)
        self.available[sku] += quantity

    def get_state(self):
        return {
            "available": dict(self.available),
            "active_ids": sorted(self.active),
        }
