import csv
from enum import Enum
import json
import pickle


#  ENUM 
class Room(Enum):
    KITCHEN, BEDROOM, GARAGE = "Кухня", "Спальня", "Гараж"


# КЛАСИ ПРИСТРОЇВ 
class Device:

    def __init__(self, name: str, room: Room, power: float):
        self.name, self.room, self.power, self.is_on = name, room, power, False

    def turn_on(self):
        self.is_on = True

    def __repr__(self):
        return f"{self.__class__.__name__}({self.name}, {self.room.value}, {self.power}W, On={self.is_on})"


class SmartLight(Device):

    def __init__(self, name: str, room: Room, power: float):
        super().__init__(name, room, power)
        self.brightness = 100


class SmartThermostat(Device):

    def __init__(self, name: str, room: Room, power: float):
        super().__init__(name, room, power)
        self.temperature = 22.0


# КЛАС-МЕНЕДЖЕР (З РОБОТОЮ З ФАЙЛАМИ) 
class HomeHub:

    def __init__(self):
        self.devices = []
        self.config = {}  # Зовнішні конфігурації

    def add_device(self, device: Device):
        self.devices.append(device)

    #  "ЗОВНІШНІ НАЛАШТУВАННЯ" (JSON)
    def load_config(self, filepath="config.json"):
        with open(filepath, "r", encoding="utf-8") as f:
            self.config = json.load(f)
        print(
            f"⚙️ [JSON] Налаштування '{self.config['hub_name']}' завантажено. Ліміт системи: {self.config['max_hub_power']}W"
        )

    #  "ПОВНИЙ БЕКАП СИСТЕМИ" (PICKLE) - ЗБЕРЕЖЕННЯ
    def save_system_state(self, filepath="system.pkl"):
        with open(filepath, "wb") as f:
            pickle.dump(self.devices, f)
        print(
            "💾 [Pickle] Весь стан Хабу успішно законсервовано в бінарний файл."
        )

    #  "ПОВНИЙ БЕКАП СИСТЕМИ" (PICKLE) - ВІДНОВЛЕННЯ
    def load_system_state(self, filepath="system.pkl"):
        try:
            with open(filepath, "rb") as f:
                self.devices = pickle.load(f)
            print(
                f"🔄 [Pickle] Систему відновлено! Кількість знайдених смарт-пристроїв: {len(self.devices)}"
            )
        except FileNotFoundError:
            print(
                "⚠️ [Pickle] Файл резервної копії не знайдено. Створюємо чистий хаб."
            )

    # "ТАБЛИЧНИЙ ЗВІТ" (CSV)
    def export_devices_report(self, filepath="devices_report.csv"):
        with open(filepath, "w", newline="", encoding="utf-16") as f:
            writer = csv.writer(f, delimiter="\t")
            writer.writerow(
                ["Тип пристрою", "Назва", "Кімната", "Потужність (Вт)", "Статус"]
            )
            # Рядки
            for d in self.devices:
                writer.writerow([
                    d.__class__.__name__,
                    d.name,
                    d.room.value,
                    d.power,
                    "Увімкнено" if d.is_on else "Вимкнено",
                ])
        print(
            f"📊 [CSV] Табличний звіт успішно експортовано у файл: {filepath}"
        )

if __name__ == "__main__":
    
    default_config = {"hub_name": "Розумний будинок", "max_hub_power": 3500}
    with open("config.json", "w", encoding="utf-8") as f:
        json.dump(default_config, f, indent=4, ensure_ascii=False)

    print(" : ЗЧИТУВАННЯ КОНФІГУРАЦІЇ JSON ")
    hub = HomeHub()
    hub.load_config()

    print("\n: ДОДАВАННЯ ДАНИХ ТА СЕРІАЛІЗАЦІЯ ЧЕРЕЗ PICKLE")
    lamp = SmartLight("Кухонна люстра", Room.KITCHEN, 60.0)
    term = SmartThermostat("Терморегулятор", Room.BEDROOM, 120.0)
    term.turn_on()  

    hub.add_device(lamp)
    hub.add_device(term)
    print(f"Поточні пристрої в пам'яті: {hub.devices}")
    hub.save_system_state() 

    print("\n: ІМІТАЦІЯ ПЕРЕЗАПУСКУ ПРОГРАМИ (ОЧИЩЕННЯ ПАМ'ЯТІ)")
    del hub
    del lamp
    del term

    # Створюємо новий пустий хаб, ніби програму запустили знову
    new_hub = HomeHub()
    print(f"Пристрої у новому хабі до відновлення: {new_hub.devices}")
    new_hub.load_system_state()  
    print(f"Пристрої у новому хабі ПІСЛЯ відновлення: {new_hub.devices}")

    print("\n: ГЕНЕРАЦІЯ ЗВІТУ ДЛЯ EXCEL (CSV) ")
    new_hub.export_devices_report()
