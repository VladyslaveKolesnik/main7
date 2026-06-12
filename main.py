import sys
from enum import Enum
import json
import pickle
import csv

# --- ENUM (Локації розумного будинку) ---
class Room(Enum):
    KITCHEN, BEDROOM, GARAGE = "Кухня", "Спальня", "Гараж"

# --- БАЗОВИЙ КЛАС ТА НАЩАДКИ ІЗ УНІКАЛЬНИМИ ПОЛЯМИ ---
class Device:
    def __init__(self, name: str, room: Room, power: float):
        self.name, self.room, self.power, self.is_on = name, room, power, False

    def turn_on(self):
        self.is_on = True

    def turn_off(self):
        self.is_on = False

    def __add__(self, other):
        if isinstance(other, Device):
            return self.power + other.power
        return NotImplemented

    def __str__(self):
        return f"Пристрій '{self.name}' у кімнаті {self.room.value}"

    def __repr__(self):
        return f"{self.__class__.__name__}({self.name}, {self.room.value}, {self.power}W, On={self.is_on})"

class SmartLight(Device):
    def __init__(self, name: str, room: Room, power: float, brightness: int = 100):
        super().__init__(name, room, power)
        self.brightness = brightness  # Рівень освітлення у %

    def __repr__(self):
        return f"SmartLight({self.name}, {self.room.value}, {self.power}W, Яскравість={self.brightness}%, On={self.is_on})"

class SmartThermostat(Device):
    def __init__(self, name: str, room: Room, power: float, temperature: float = 22.0):
        super().__init__(name, room, power)
        self.temperature = temperature  # Рівень температури в °C

    def __repr__(self):
        return f"SmartThermostat({self.name}, {self.room.value}, {self.power}W, Температура={self.temperature}°C, On={self.is_on})"

# ---  КАСТОМНИЙ ІТЕРАТОР (ФІЛЬТРАЦІЯ) ---
class ActiveDeviceIterator:
    def __init__(self, devices_list):
        self.devices = devices_list
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self.index < len(self.devices):
            device = self.devices[self.index]
            self.index += 1
            if device.is_on:
                return device
        raise StopIteration

# ---  СЕРВІС РОБОТИ З ФАЙЛАМИ (СЕРІАЛІЗАЦІЯ) ---
class DataSerializer:
    @staticmethod
    def load_config(filepath="config.json"):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                config = json.load(f)
            print(f"⚙️ [JSON] Конфіг '{config['hub_name']}' завантажено. Ліміт: {config['max_hub_power']}W")
            return config
        except (FileNotFoundError, json.JSONDecodeError):
            print("⚠️ [JSON] Файл конфігурації не знайдено. Активовано дефолтні ліміти.")
            return {"hub_name": "Розумний будинок", "max_hub_power": 3500}

    @staticmethod
    def save_state(filepath, data):
        with open(filepath, "wb") as f:
            pickle.dump(data, f)
        print("💾 [Pickle] Повний ООП-стан системи законсервовано у файл.")

    @staticmethod
    def load_state(filepath):
        try:
            with open(filepath, "rb") as f:
                data = pickle.load(f)
            print(f"🔄 [Pickle] Об'єкти відновлено. Знайдено смарт-пристроїв: {len(data)}")
            return data
        except FileNotFoundError:
            print("⚠️ [Pickle] Файл бекапу не знайдено. Створено порожню систему.")
            return []

    @staticmethod
    def export_csv(filepath, data):
        with open(filepath, "w", newline="", encoding="utf-16") as f:
            writer = csv.writer(f, delimiter="\t")
            writer.writerow(["Тип пристрою", "Назва", "Кімната", "Потужність (Вт)", "Статус", "Дод. Налаштування"])
            for d in data:
                extra = f"Яскравість: {d.brightness}%" if isinstance(d, SmartLight) else f"Температура: {d.temperature}°C"
                writer.writerow([d.__class__.__name__, d.name, d.room.value, d.power, "Увімкнено" if d.is_on else "Вимкнено", extra])
        print(f"📊 [CSV] Табличний звіт згенеровано для Excel у файл: {filepath}")

# --- КЛАС-МЕНЕДЖЕР ---
class HomeHub:
    def __init__(self):
        self.devices = []
        self.config = {}

    def add_device(self, device: Device):
        self.devices.append(device)

    def get_active_devices(self):
        return ActiveDeviceIterator(self.devices)

    def generate_devices_by_pages(self, page_size: int):
        for i in range(0, len(self.devices), page_size):
            yield self.devices[i:i + page_size]

# --- ІНТЕРФЕЙС КОРИСТУВАЧА (CLI) ---
def show_menu():
    print("\n" + "=" * 45)
    print(" 🏠 ЦЕНТРАЛЬНА СИСТЕМА 'РОЗУМНОГО БУДИНКУ'")
    print("=" * 45)
    print("1. Вивести повний список усіх пристроїв")
    print("2. Підключити нове розумне світло (Задати яскравість)")
    print("3. Підключити новий термостат (Задати температуру)")
    print("4. Керувати пристроєм (On/Off або змінити рівень)")
    print("5. Вивести ТІЛЬКИ увімкнені пристрої (Ітератор)")
    print("6. Посторінковий аудит обладнання (Генератор)")
    print("7. Експортувати табличний звіт у CSV")
    print("0. Зберегти стан системи та вийти")
    print("=" * 45)

def main():
    hub = HomeHub()
    hub.config = DataSerializer.load_config()
    hub.devices = DataSerializer.load_state("system.pkl")
    
    print(f"\nВітаємо у системі '{hub.config.get('hub_name')}'!")

    while True:
        show_menu()
        try:
            choice = input("Оберіть дію (0-7): ").strip()
            
            match choice:
                case "1":
                    print("\n--- СПИСОК ОБЛАДНАННЯ В МЕРЕЖІ ---")
                    if not hub.devices:
                        print("Хаб порожній. Немає підключених пристроїв.")
                    for idx, dev in enumerate(hub.devices, 1):
                        print(f"[{idx}] {dev!r}")
                
                case "2" | "3":
                    is_light = (choice == "2")
                    print(f"\n--- РЕЄСТРАЦІЯ {'СВІТЛА' if is_light else 'ТЕРМОСТАТА'} ---")
                    name = input("Введіть назву пристрою: ").strip()
                    if not name:
                        raise ValueError("Назва не може бути порожньою!")
                    
                    print("Доступні кімнати: 1. Кухня, 2. Спальня, 3. Гараж")
                    room_idx = input("Оберіть номер кімнати: ").strip()
                    match room_idx:
                        case "1": room = Room.KITCHEN
                        case "2": room = Room.BEDROOM
                        case "3": room = Room.GARAGE
                        case _: raise ValueError("Вказано неіснуючу локацію!")
                    
                    power = float(input("Введіть споживану потужність (Вт): "))
                    if power <= 0:
                        raise ValueError("Потужність повинна бути додатною!")
                        
                    if is_light:
                        brightness = int(input("Введіть початковий рівень освітлення (0-100%): "))
                        if not (0 <= brightness <= 100):
                            raise ValueError("Яскравість повинна бути в межах від 0 до 100%!")
                        dev = SmartLight(name, room, power, brightness)
                    else:
                        temperature = float(input("Введіть цільовий рівень температури (°C): "))
                        if not (10.0 <= temperature <= 35.0):
                            raise ValueError("Температура повинна бути в межах від 10 до 35°C!")
                        dev = SmartThermostat(name, room, power, temperature)
                        
                    hub.add_device(dev)
                    print(f" [Success] Пристрій '{name}' успішно додано до системи.")

                case "4":
                    print("\n--- КЕРУВАННЯ ТА НАЛАШТУВАННЯ ПРИСТРОЇВ ---")
                    if not hub.devices:
                        print("Немає пристроїв для керування.")
                        continue
                    for idx, dev in enumerate(hub.devices, 1):
                        print(f"{idx}. {dev.name} [On={dev.is_on}]")
                        
                    num = int(input("Введіть номер пристрою: ")) - 1
                    if not (0 <= num < len(hub.devices)):
                        raise ValueError("Неправильний номер пристрою!")
                    
                    target = hub.devices[num]
                    print(f"\nОбрано: {target.name}")
                    print("1. Переключити живлення (On/Off)")
                    print("2. Змінити рівень (Яскравість або Температуру)")
                    sub_choice = input("Оберіть підпункт: ").strip()
                    
                    match sub_choice:
                        case "1":
                            target.turn_off() if target.is_on else target.turn_on()
                            print(f" [Success] Стан живлення змінено. Зараз: {'On' if target.is_on else 'Off'}")
                        case "2":
                            if isinstance(target, SmartLight):
                                new_bright = int(input(f"Поточна яскравість {target.brightness}%. Введіть нову (0-100): "))
                                if not (0 <= new_bright <= 100): raise ValueError("Некоректна яскравість!")
                                target.brightness = new_bright
                                print(f" [Success] Рівень освітлення встановлено на {new_bright}%")
                            elif isinstance(target, SmartThermostat):
                                new_temp = float(input(f"Поточна температура {target.temperature}°C. Введіть нову (10-35): "))
                                if not (10.0 <= new_temp <= 35.0): raise ValueError("Некоректна температура!")
                                target.temperature = new_temp
                                print(f" [Success] Рівень температури встановлено на {new_temp}°C")
                        case _:
                            print("🚨 Скасовано. Невідомий підпункт.")

                case "5":
                    print("\n--- УВІМКНЕНІ ПРИСТРОЇ ---")
                    active = list(hub.get_active_devices())
                    if not active:
                        print("Немає увімкнених пристроїв.")
                    else:
                        for idx, dev in enumerate(active, 1):
                            print(f"[{idx}] {dev!r}")
                case "6":
                    print("\n--- ПОСТОРІНКОВИЙ АУДИТ ОБЛАДНАННЯ ---")
                    if not hub.devices:
                        print("Немає пристроїв для аудиту.")
                        continue
                    page_size = int(input("Введіть розмір сторінки: "))
                    if page_size <= 0:
                        raise ValueError("Розмір сторінки повинен бути додатним!")
                    for page_no, page in enumerate(hub.generate_devices_by_pages(page_size), 1):
                        print(f"\nСторінка {page_no}")
                        for dev in page:
                            print(f" - {dev!r}")
                        if page_no < (len(hub.devices) + page_size - 1) // page_size:
                            input("Натисніть Enter для перегляду наступної сторінки...")
                case "7":
                    filepath = input("Введіть шлях до CSV-файлу: ").strip() or "report.csv"
                    DataSerializer.export_csv(filepath, hub.devices)
                case "0":
                    DataSerializer.save_state("system.pkl", hub.devices)
                    print("Вихід із системи. Стан збережено.")
                    break
                case _:
                    print("Невірна команда. Спробуйте ще раз.")
        except ValueError as e:
            print(f"Помилка: {e}")
        except Exception as e:
            print(f"Непередбачена помилка: {e}")

if __name__ == "__main__":
    main()
