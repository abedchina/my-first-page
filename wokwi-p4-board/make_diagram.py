"""Generates diagram.json for the Wokwi simulation of the ESP P4 AI ABED2926 student board."""
import json, os

parts = [
    {"type": "board-esp32-devkit-c-v4", "id": "esp", "top": 0, "left": 0, "attrs": {}},
    {"type": "chip-pcf8574", "id": "pcf", "top": 30, "left": 330, "attrs": {}},
    {"type": "wokwi-dip-switch-8", "id": "sw1", "top": 150, "left": 330, "rotate": 0, "attrs": {}},
    {"type": "wokwi-lcd1602", "id": "lcd", "top": -250, "left": 250, "attrs": {"pins": "i2c"}},
    {"type": "wokwi-rgb-led", "id": "rgb", "top": 230, "left": -180, "attrs": {"common": "cathode"}},
    {"type": "wokwi-buzzer", "id": "bz", "top": 250, "left": -80, "attrs": {"volume": "0.2"}},
    {"type": "wokwi-servo", "id": "servo", "top": 330, "left": -260, "attrs": {}},
    {"type": "wokwi-pushbutton", "id": "btn1", "top": 250, "left": 150, "attrs": {"color": "green", "label": "MODE (IO32)"}},
    {"type": "wokwi-pushbutton", "id": "btn2", "top": 330, "left": 150, "attrs": {"color": "red", "label": "BEEP (IO33)"}},
    {"type": "wokwi-potentiometer", "id": "pot", "top": 380, "left": 20, "attrs": {}},
    {"type": "wokwi-text", "id": "t1", "top": -40, "left": 540, "attrs": {"text": "D0-D7 (5V OUT via 74HCT244)"}},
    {"type": "wokwi-text", "id": "t2", "top": 230, "left": 330, "attrs": {"text": "SW1 = PCF address A0 A1 A2 (1-3)"}},
]
colors = ["red", "orange", "yellow", "green", "blue", "purple", "white", "red"]
for i in range(8):
    parts.append({"type": "wokwi-led", "id": f"d{i}", "top": -10, "left": 550 + 45 * i,
                  "attrs": {"color": colors[i], "label": f"D{i}"}})

c = [
    ["esp:TX", "$serialMonitor:RX", "", []],
    ["esp:RX", "$serialMonitor:TX", "", []],
    # I2C bus: PCF8574 + LCD (LCD backpack is 0x27)
    ["pcf:SDA", "esp:21", "yellow", []], ["pcf:SCL", "esp:22", "cyan", []],
    ["pcf:VCC", "esp:3V3", "red", []], ["pcf:GND", "esp:GND.2", "black", []],
    ["lcd:SDA", "esp:21", "yellow", []], ["lcd:SCL", "esp:22", "cyan", []],
    ["lcd:VCC", "esp:5V", "red", []], ["lcd:GND", "esp:GND.2", "black", []],
    # address switch SW1 (positions 1-3) -> A0 A1 A2, ON = 3.3V
    ["sw1:1a", "esp:3V3", "red", []], ["sw1:2a", "esp:3V3", "red", []], ["sw1:3a", "esp:3V3", "red", []],
    ["sw1:1b", "pcf:A0", "gray", []], ["sw1:2b", "pcf:A1", "gray", []], ["sw1:3b", "pcf:A2", "gray", []],
    # RGB, buzzer, servo, buttons, pot
    ["rgb:R", "esp:25", "red", []], ["rgb:G", "esp:26", "green", []], ["rgb:B", "esp:27", "blue", []],
    ["rgb:COM", "esp:GND.1", "black", []],
    ["bz:2", "esp:14", "orange", []], ["bz:1", "esp:GND.1", "black", []],
    ["servo:PWM", "esp:13", "orange", []], ["servo:V+", "esp:5V", "red", []], ["servo:GND", "esp:GND.1", "black", []],
    ["btn1:1.l", "esp:32", "green", []], ["btn1:2.l", "esp:GND.1", "black", []],
    ["btn2:1.l", "esp:33", "green", []], ["btn2:2.l", "esp:GND.1", "black", []],
    ["pot:SIG", "esp:34", "violet", []], ["pot:VCC", "esp:3V3", "red", []], ["pot:GND", "esp:GND.1", "black", []],
]
for i in range(8):
    c.append([f"d{i}:A", f"pcf:P{i}", colors[i], []])
    c.append([f"d{i}:C", "esp:GND.3", "black", []])

d = {"version": 1, "author": "Abed Mihilia", "editor": "wokwi", "parts": parts, "connections": c, "dependencies": {}}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagram.json")
open(out, "w", encoding="utf-8").write(json.dumps(d, indent=2, ensure_ascii=False))
print("parts", len(parts), "connections", len(c))
