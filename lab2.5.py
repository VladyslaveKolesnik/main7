from enum import Enum

class Room(Enum):
    KITCHEN, BEDROOM, GARAGE = "Кухня", "Спальня", "Гараж"


# БАЗОВИЙ КЛАС ТА НАЩАДКИ 
class Device:

    def __init__(self, name: str, room: Room, power: float):
        self.name, self.room, self.power, self.is_on = name, room, power, False

    def turn_on(self):
        self.is_on = True

    def turn_off(self):
        self.is_on = False

    def __repr__(self):
        return f"{self.name} ({self.room.value}), {self.power}W, On={self.is_on}"


class SmartLight(Device):
    pass


class SmartThermostat(Device):
    pass


# "ФУНКТОР (БІЗНЕС-ЛОГІКА ЗІ СТАНОМ)"
class EnergyTracker:
    """Функтор, що активує пристрій та накопичує стан системи (лічильник)."""

    def __init__(self):
        self.total_triggers = 0  

    def __call__(self, device: Device):
        """Магічний метод, який робить об'єкт функцією (obj())."""
        self.total_triggers += 1
        device.turn_on()
        print(
            f"🔌 [Функтор __call__] Увімкнено: {device.name}. Лічильник системи: {self.total_triggers}"
        )

#  "КАСТОМНИЙ ІТЕРАТОР (ФІЛЬТРАЦІЯ)"
class ActiveDeviceIterator:
    """Окремий клас-ітератор. Реалізує протокол фільтрації увімкнених пристроїв."""

    def __init__(self, devices_list):
        self.devices = devices_list
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        """Власна логіка обходу: повертає тільки об'єкти зі статусом is_on == True."""
        while self.index < len(self.devices):
            device = self.devices[self.index]
            self.index += 1
            if device.is_on:  
                return device
        raise StopIteration  # Сигнал завершення циклу for


#  "ГЕНЕРАТОР (ПАМ'ЯТЬ / ПАГІНАЦІЯ)"
class HomeHub:

    def __init__(self):
        self.devices = []
        self.tracker = EnergyTracker()  # Композиція функтора

    def add_device(self, device: Device):
        self.devices.append(device)

    def activate_device(self, device: Device):
        self.tracker(device)  # Виклик функтора

    def get_active_devices(self):
        """Використання кастомного ітератора для фільтрації."""
        return ActiveDeviceIterator(self.devices)

    def generate_devices_by_pages(self, page_size: int):
        """Генератор із ключовим словом yield для  видачі пристроїв сторінками."""
        for i in range(0, len(self.devices), page_size):
            yield self.devices[i : i + page_size]


hub = HomeHub()

lamp = SmartLight("Кухонна люстра", Room.KITCHEN, 60.0)
tv = SmartLight("Кавомашина", Room.KITCHEN, 150.0)
term = SmartThermostat("Термостат", Room.BEDROOM, 120.0)
garage_light = SmartLight("Прожектор", Room.GARAGE, 200.0)

hub.add_device(lamp)
hub.add_device(tv)
hub.add_device(term)
hub.add_device(garage_light)

print(" ДЕМОНСТРАЦІЯ ЗМІНИ СТАНУ ФУНКТОРУ (__call__) ")
hub.activate_device(lamp)
hub.activate_device(term)
hub.activate_device(garage_light)
print(
    f"Фінальний стан лічильника функтора: {hub.tracker.total_triggers}\n"
)

print("Демонстрація фільтрації через кастомний ітератор (ЦИКЛ FOR):")
print("Цикл for виводить ТІЛЬКИ увімкнені пристрої (без Кавомашини):")
for dev in hub.get_active_devices():
    print(f"-> {dev}")

print("\n Демонстрація роботи генератора ( ПАГІНАЦІЯ ЧЕРЕЗ yield) ")
print("Посторінковий вивід аудиту системи (по 2 пристрої за раз):")
for page_num, page_content in enumerate(
    hub.generate_devices_by_pages(page_size=2), 1
):
    print(f"Сторінка {page_num} з пам'яті: {page_content}")
