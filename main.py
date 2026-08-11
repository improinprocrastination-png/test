import time
import serial
import serial.tools.list_ports
from pynput.keyboard import Controller, Key

# Инициализация эмулятора клавиатуры
keyboard = Controller()

def find_serial_port():
    """Поиск подходящего USB-Serial порта в macOS."""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        # Устройства U-Prox обычно определяются как usbserial, usbmodem или CP210x
        if "usbserial" in port.device or "usbmodem" in port.device or "SLAB" in port.device:
            return port.device
    return None

def main():
    port_name = find_serial_port()
    
    if not port_name:
        print("[-] Подходящий USB-Serial порт не найден.")
        print("[!] Доступные порты:")
        for p in serial.tools.list_ports.comports():
            print(f"    - {p.device}: {p.description}")
        
        # Если порт не определился автоматически, укажите его вручную
        port_name = input("\nВведите путь к порту вручную (например, /dev/cu.usbserial-1410): ").strip()

    baud_rate = 9600  # Стандартная скорость для большинства считывателей

    try:
        ser = serial.Serial(port_name, baud_rate, timeout=1)
        print(f"[+] Подключено к порту: {port_name}")
        print("[+] Ожидание считывания карт (Ctrl+C для выхода)...\n")

        while True:
            if ser.in_waiting > 0:
                # Чтение строки данных от считывателя
                raw_data = ser.readline()
                # Декодирование из байтов в текст и очистка от невидимых символов (\r, \n)
                card_id = raw_data.decode('utf-8', errors='ignore').strip()

                if card_id:
                    print(f"[->] Считан код: {card_id}")
                    
                    # 1. Эмуляция печати кода карты
                    keyboard.type(card_id)
                    
                    # 2. Нажатие клавиши Enter
                    keyboard.press(Key.enter)
                    keyboard.release(Key.enter)
                    
            time.sleep(0.05)

    except serial.SerialException as e:
        print(f"[-] Ошибка подключения к порту: {e}")
    except KeyboardInterrupt:
        print("\n[!] Работа скрипта завершена.")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()

if __name__ == "__main__":
    main()
