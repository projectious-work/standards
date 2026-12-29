"""Sends messages; here they only go to the screen."""


class ScreenMessages:
    def send(self, address: str, text: str) -> None:
        print(f"to {address}: {text}")
