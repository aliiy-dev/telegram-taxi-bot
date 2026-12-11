class TaxiBotError(Exception):
    """Base exception for Taxi Bot."""


class OrderNotFoundError(TaxiBotError):
    def __init__(self, order_id: int):
        self.order_id = order_id
        super().__init__(f"Buyurtma topilmadi: {order_id}")


class OrderAlreadyClaimedError(TaxiBotError):
    def __init__(self, order_id: int, driver_name: str):
        self.order_id = order_id
        self.driver_name = driver_name
        super().__init__(f"Buyurtma #{order_id} allaqachon olingan: {driver_name}")


class RouteNotFoundError(TaxiBotError):
    pass


class UserBannedError(TaxiBotError):
    pass
