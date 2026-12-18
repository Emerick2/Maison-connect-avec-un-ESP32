import time
from machine import PWM, Pin

PIN_SERVO = 18
IMPULSION_MIN_MS = 0.5
IMPULSION_MAX_MS = 2.4
PERIODE_MS = 20

class Servo:
    def __init__(self, pin_numero=PIN_SERVO):
        self._pwm = PWM(Pin(pin_numero), freq=50)
        self.angle(0)

    def angle(self, degres):
        degres = max(0, min(180, degres))
        impulsion_ms = IMPULSION_MIN_MS + (degres / 180) * (IMPULSION_MAX_MS - IMPULSION_MIN_MS)
        rapport_cyclique = int((impulsion_ms / PERIODE_MS) * 65535)
        self._pwm.duty_u16(rapport_cyclique)

    def relacher(self):
        self._pwm.deinit()


def main():
    servo = Servo()
    servo.angle(180)
    time.sleep(1)

    for angle_cible in (0, 45, 90, 135, 180, 90, 0):
        servo.angle(angle_cible)
        time.sleep(0.5)

    servo.relacher()

if __name__ == "__main__":
    main()
