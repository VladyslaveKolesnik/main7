from datetime import datetime
from enum import Enum
import time


class Room(Enum):
    KITCHEN, BEDROOM, GARAGE = "Кухня", "Спальня", "Гараж"


class Device:

    def __init__(self, name: str, room: Room, power: float):
        self.name, self.room, self.power, self.is_on = name, room, power, False

    def turn_on(self):
        self.is_on = True

    def turn_off(self):
        self.is_on = False

    def __add__(self, other):
        return (
            self.power + other.power if isinstance(other, Device) else NotImplemented
        )

    def __repr__(self):
        return f"{self.name} ({self.room.value}), {self.power}W, On={self.is_on}"


class SmartLight(Device):

    def __init__(self, name, room, power):
        super().__init__(name, room, power)
        self.brightness = 100


class SmartThermostat(Device):

    def __init__(self, name, room, power):
        super().__init__(name, room, power)
        self.temperature = 22.0


class NightModeManager:

    def __init__(self, hub, timeout: float = 1.0):
        self.hub, self.timeout, self.states, self.status = (
            hub,
            timeout,
            {},
            "Active",
        )

    def __enter__(self):
        self.start_time = datetime.now()
        for d in self.hub.devices:
            self.states[d] = {
                "is_on": d.is_on,
                "val": (
                    d.brightness
                    if isinstance(d, SmartLight)
                    else d.temperature
                ),
            }
            if isinstance(d, SmartLight):
                d.turn_off()
            elif isinstance(d, SmartThermostat):
                d.temperature = 18.0
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        if (datetime.now() - self.start_time).total_seconds() > self.timeout:
            self.status = "Expired"
            print(f" [Тайм-аут!] Статус змінено на: {self.status}")

        for d, state in self.states.items():
            d.is_on = state["is_on"]
            if isinstance(d, SmartLight):
                d.brightness = state["val"]
            elif isinstance(d, SmartThermostat):
                d.temperature = state["val"]
        return True


class HomeHub:

    def __init__(self):
        self.devices = []

    def __iter__(self):
        return iter(sorted(self.devices, key=lambda d: (d.room.value, -d.power)))


# --- ПЕРЕВІРКА ---
if __name__ == "__main__":
    hub = HomeHub()
    hub.devices = [
        SmartLight("Люстра", Room.KITCHEN, 60.0),
        SmartLight("Нічник", Room.BEDROOM, 15.0),
        SmartThermostat("Термостат", Room.BEDROOM, 120.0),
    ]

    #  Тест __add__
    print(f"Сума потужностей: {hub.devices[0] + hub.devices[2]} Вт")

    #  Тест сортованої ітерації
    print("\nСортований список:")
    for dev in hub:
        print(dev)

    #Тест контекст-менеджера з Time-Out
    hub.devices[2].turn_on()  # увімкнемо термостат
    with NightModeManager(hub, timeout=0.5):
        time.sleep(0.7)  # провокуємо Expired

    print(
        f"Температура термостата після виходу: {hub.devices[2].temperature}°C"
    )
