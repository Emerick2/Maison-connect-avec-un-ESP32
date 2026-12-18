"""main.py -- maison connectee en reseau (TP4), a partir de la seance 3."""
import time
import network
import dht
import network
from machine import ADC, Pin
from umqtt.simple import MQTTClient
from servo import Servo
from lampe import Lampe
from porte import scenario_porte
import config  # copie de config.example.py, jamais deposee

PALIER = 2  # passer a 3, puis a 4, une fois le palier precedent valide
PIN_PIR, PIN_DHT, PIN_LDR = 27, 4, 34
INTERVALLE_S = 2  # DHT11 : au moins 1 s entre deux mesures
servo, lampe = Servo(), Lampe()  # une seule fois ; utilises par sur_message()

def topic(*segments):  # fourni : contrat de topics de la seance 3
    return '/'.join(('maison', config.GROUP_ID) + segments).encode()

def connecter_wifi(wlan):  # palier 2
    wlan.active(True)
    delai = 1
    while (wlan.isconnected() == False) :
        try :
            print(f"Tentative de connexion au réseau Wi-Fi : {config.WIFI_SSID}")
            wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
            
            while not wlan.isconnected():
                print('.', end = " ")
                time.sleep_ms(500)

            if (wlan.isconnected()) :
                print("\nConnecté au réseau Wi-Fi avec succès : ", wlan.ifconfig())
        except OSError as _:
            print("Échec de la réception")
        time.sleep(delai)
        if (delai+0.5 <= 10) :
            delai+=0.5


# --------------------------------------------
if __name__=="__main__":
    wlan = network.WLAN(network.STA_IF)
    connecter_wifi(wlan)