# ===================================================================
#  ESP P4 AI ABED2926 - student board simulation (Wokwi, MicroPython)
#  Abed Mihilia 2 2026
#
#  Wokwi has no Guition ESP32-P4 yet, so a normal ESP32 stands in for it.
#  Same MicroPython code as in Thonny - only the pin numbers change:
#
#    real board (P4)          simulation (ESP32)
#    SDA / SCL          ->    21 / 22
#    IO32 button MODE   ->    32
#    IO33 button BEEP   ->    33
#    IO49 IO50 IO51 RGB ->    25 26 27
#    IO31 buzzer        ->    14
#    IO30 servo         ->    13
#    IO52 potentiometer ->    34 (ADC)
#    PCF8574 P0-P7 -> 74HCT244 -> D0-D7 (LEDs here)
#
#  Try:
#   - green button MODE: running light / binary counter / bar graph
#   - red button BEEP: buzzer + all D0-D7 blink
#   - potentiometer: servo angle + RGB colour + percent on the LCD
#   - DIP switch 1-3 = PCF address 0x20..0x26 (all three ON = 0x27 = LCD -> conflict!)
# ===================================================================
from machine import Pin, I2C, PWM, ADC
import time
from lcd_i2c import LCD

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)
lcd = LCD(i2c, 0x27)

btn_mode = Pin(32, Pin.IN, Pin.PULL_UP)
btn_beep = Pin(33, Pin.IN, Pin.PULL_UP)
red = PWM(Pin(25), freq=1000)
green = PWM(Pin(26), freq=1000)
blue = PWM(Pin(27), freq=1000)
servo = PWM(Pin(13), freq=50)
buzzer = PWM(Pin(14), freq=1000)
buzzer.duty_u16(0)
pot = ADC(Pin(34))
pot.atten(ADC.ATTN_11DB)          # full range 0..3.3V

MODES = ["RUN  ", "COUNT", "BAR  "]
mode = 0
pcf = None


def find_pcf():
    found = i2c.scan()
    for a in range(0x20, 0x27):   # 0x27 is the LCD
        if a in found:
            return a
    return None


def pcf_write(value):
    if pcf is not None:
        i2c.writeto(pcf, bytes([value]))


def servo_angle(a):               # 0..180 -> 0.5..2.5 ms at 50 Hz
    servo.duty_u16(int(1638 + a * (8192 - 1638) / 180))


def rgb_wheel(pos):               # pos 0..255
    if pos < 85:
        r, g, b = 255 - pos * 3, pos * 3, 0
    elif pos < 170:
        pos -= 85
        r, g, b = 0, 255 - pos * 3, pos * 3
    else:
        pos -= 170
        r, g, b = pos * 3, 0, 255 - pos * 3
    red.duty_u16(r * 257)
    green.duty_u16(g * 257)
    blue.duty_u16(b * 257)


def beep():
    buzzer.duty_u16(30000)
    pcf_write(0xFF)
    time.sleep_ms(120)
    buzzer.duty_u16(0)
    pcf_write(0x00)
    time.sleep_ms(120)


lcd.move(0, 0); lcd.text("ESP P4 AI BOARD")
lcd.move(0, 1); lcd.text("Abed Mihilia")
print("ESP P4 AI ABED2926 - simulation")
print("PCF8574 powers up with ALL outputs HIGH -> D0-D7 ON (like the real board)")
time.sleep(1.5)
lcd.clear()

pattern, counter = 1, 0
last_mode = last_beep = 1
t_scan = t_step = 0

while True:
    now = time.ticks_ms()

    # look for the PCF again every second (the DIP switch may have moved)
    if time.ticks_diff(now, t_scan) > 1000:
        t_scan = now
        a = find_pcf()
        if a != pcf:
            pcf = a
            if a is None:
                print("PCF8574 not found! DIP 1+2+3 ON -> 0x27 = LCD address. Change the switch.")
            else:
                print("PCF8574 found at", hex(a))

    raw = pot.read_u16()              # 0..65535
    percent = raw * 100 // 65535
    angle = raw * 180 // 65535
    servo_angle(angle)
    rgb_wheel(raw * 255 // 65535)

    m = btn_mode.value()
    if m == 0 and last_mode == 1:     # pressed
        mode = (mode + 1) % 3
        print("MODE ->", MODES[mode])
    last_mode = m

    bp = btn_beep.value()
    if bp == 0 and last_beep == 1:
        print("BEEP")
        beep()
    last_beep = bp

    if time.ticks_diff(now, t_step) > 150:
        t_step = now
        if mode == 0:                 # running light D0 -> D7
            pattern = 1 if pattern == 0x80 else pattern << 1
            out = pattern
        elif mode == 1:               # binary counter
            counter = (counter + 1) & 0xFF
            out = counter
        else:                         # bar graph from the pot
            n = raw * 8 // 65536 + (1 if raw > 0 else 0)
            out = (0xFF >> (8 - n)) if n else 0
        pcf_write(out)

        lcd.move(0, 0)
        if pcf is None:
            lcd.text("PCF ? DIP=0x27! ")
        else:
            lcd.text("PCF 0x%02X %s " % (pcf, MODES[mode]))
        lcd.move(0, 1)
        lcd.text("POT%3d%% SRV%3d  " % (percent, angle))

    time.sleep_ms(20)
