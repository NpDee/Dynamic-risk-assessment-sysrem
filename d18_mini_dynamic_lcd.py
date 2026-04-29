# dynamic risk assessment system
from machine import Pin, I2C
import time

from pico_i2c_lcd import I2cLcd

i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)

I2C_ADDR = 0x27   # change if needed (use i2c.scan())
lcd = I2cLcd(i2c, I2C_ADDR, 2, 16)

lcd.clear()
lcd.putstr("System Starting...")
time.sleep(2)


pir = Pin(15, Pin.IN)
trig = Pin(3, Pin.OUT)
echo = Pin(2, Pin.IN)
ldr = Pin(26, Pin.IN)   # Digital LDR


green = Pin(16, Pin.OUT)
yellow = Pin(17, Pin.OUT)
red = Pin(18, Pin.OUT)
buzzer = Pin(19, Pin.OUT)


def get_distance():
    trig.low()
    time.sleep_us(2)
    trig.high()
    time.sleep_us(10)
    trig.low()

    timeout = 10000

    start_time = time.ticks_us()
    while echo.value() == 0:
        if time.ticks_diff(time.ticks_us(), start_time) > timeout:
            return 999

    start = time.ticks_us()

    start_time = time.ticks_us()
    while echo.value() == 1:
        if time.ticks_diff(time.ticks_us(), start_time) > timeout:
            return 999

    end = time.ticks_us()

    duration = end - start
    distance = (duration * 0.0343) / 2
    return distance


while True:

    motion = pir.value()
    distance = get_distance()
    light = ldr.value()

    risk = 0

    if motion == 1:
        risk += 40

    if distance < 30:
        risk += 30

    if light == 1:
        risk += 30

   
    if risk < 30:
        green.high()
        yellow.low()
        red.low()
        buzzer.low()
        status = "LOW RISK"

    elif risk < 70:
        green.low()
        yellow.high()
        red.low()
        buzzer.low()
        status = "MEDIUM RISK"

    else:
        green.low()
        yellow.low()
        red.high()
        buzzer.high()
        status = "HIGH RISK!"

    
    lcd.clear()
    lcd.putstr(status + "\n")
    lcd.putstr("D:{:.1f} M:{} L:{}".format(distance, motion, light))

    
    print(status)
    print("Motion:", motion)
    print("Distance:", distance)
    print("Light (0=bright,1=dark):", light)
    print("Risk Score:", risk)
    print("-----------------------")

    time.sleep(1)