"""Palier 6 -- scenario porte : squelette a completer."""
import time
from machine import PWM, Pin
 
PIN_SERVO = 18
IMPULSION_MIN_MS = 0.5
IMPULSION_MAX_MS = 2.4
PERIODE_MS = 20

PIN_PIR = 27
TEMPORISATION_S = 5  # duree d'ouverture de la porte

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


def journal(message):
    a, mo, j, h, mi, s = time.localtime()[:6]
    date = '{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}'.format(a, mo, j, h, mi, s)
    print(message, "| [", date, "]")
 
def scenario_porte(pir, servo, temporisation_s=TEMPORISATION_S):
    if (pir.value() == 1) :
        journal("On ouvre la porte.")
        servo.angle(90)
        time.sleep(temporisation_s)
        journal("On ferme la porte.")
        servo.angle(0)
 
def main():
    print('=== Palier 6 : scenario porte ===')
    servo = Servo()
    pir = Pin(PIN_PIR, Pin.IN)
    while (True) :
        scenario_porte(pir, servo)
        time.sleep(0.5)

 
if __name__ == '__main__':
    main()