"""lampe.py -- module : classe Lampe (reprise du palier 5)."""
import time
from machine import Pin
 
PIN_LAMPE = 25

class Lampe:
    def __init__(self, pin_numero=PIN_LAMPE):
        self.led = Pin(pin_numero, Pin.OUT)

    def allumer(self):
        self.led.value(1)

    def eteindre(self):
        self.led.value(0)

    def etat(self):
        etat = self.led.value()
        if (etat == 1) :
            return "ON"
        else :
            return "OFF"
 
def essai():
    lampe = Lampe(PIN_LAMPE)
    lampe.allumer()
    print("l'état de la lampe est :", lampe.etat())
    time.sleep(2)
    lampe.eteindre()
    print("l'état de la lampe est :", lampe.etat())
 
if __name__ == '__main__':
    essai()

