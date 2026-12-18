import time
from machine import Pin
import dht
 
capteur = dht.DHT11(Pin(4))
time.sleep(2)

def horodatage():
   """Return local time as 'YYYY-MM-DD HH:MM:SS'."""
   a, mo, j, h, mi, s = time.localtime()[:6]
   return '{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}'.format(a, mo, j, h, mi, s)


while True:
    try :
        capteur.measure()
        temperature = capteur.temperature()
        humidity = capteur.humidity()
        print("Température : ",temperature, " | Heure :", horodatage())
        print("Humidité : ",humidity, " | Heure :", horodatage())

    except OSError as e:
        print("Echec reception :", e)
    
    time.sleep(2)
    

