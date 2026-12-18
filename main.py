"""main.py -- maison connectee en reseau (TP4), a partir de la seance 3."""
import time
import network
import dht
from machine import ADC, Pin
from umqtt.simple import MQTTClient
from servo import Servo
from lampe import Lampe
from porte import scenario_porte
import config

PALIER = 4
PIN_PIR, PIN_DHT, PIN_LDR, PIN_LED_ALARME = 27, 4, 34, 33
INTERVALLE_S = 2
servo, lampe = Servo(), Lampe()
SEUIL_ALERTE_C = 26  # au-dela : alerte (a ajuster pour l'essai)
SEUIL_RETOUR_C = 25  # en dessous : fin d'alerte (hysteresis)
alerte = False  # etat courant de l'alerte temperature

def topic(*segments):
    return '/'.join(('maison', config.GROUP_ID) + segments).encode()

def connecter_wifi(wlan):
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
                print("IP connecté : ", wlan.ifconfig()[0])
                return
        except OSError as _:
            print("Échec de la réception de la connexion")
        time.sleep(delai)
        if (delai+0.5 <= 10) :
            delai+=0.5
    
    if (wlan.isconnected() == True) :
        print("IP connecté : ", wlan.ifconfig()[0])


def connecter_mqtt():
    delai = 1

    client = None
    while True:

        try:
            print(f"Tentative de connexion au broker MQTT : {config.MQTT_BROKER_HOST}")

            client = MQTTClient(config.GROUP_ID, config.MQTT_BROKER_HOST,
                port=config.MQTT_BROKER_PORT, user=config.MQTT_USER,
                password=config.MQTT_PASSWORD, keepalive=30)

            client.set_last_will(topic('status'), b'offline', retain=True, qos=1 )

            client.connect()
            print("Connexion MQTT réussie !")
            client.publish(topic('status'), b'online', retain=True, qos=1)

            return client

        except OSError as e:
            print("Échec de la connexion MQTT :", e)

            if client is not None:
                try:
                    client.disconnect()
                except OSError as erreur:
                    print("Échec : ",erreur)

            time.sleep(delai)
            if delai < 5:
                delai = min(delai + 0.5, 10)


def lire_luminosite_pct(adc):
    """Renvoie la luminosite en pourcentage, de 0 a 100."""
    valeur_u16 = adc.read_u16()
    pourcentage = round((valeur_u16 * 100) / 65535)
    pourcentage = max(0, min(100, pourcentage))
    return pourcentage

def publier_capteurs(client, capteur, ldr):  # palier 3
    try :
        capteur.measure()
        client.publish(topic('salon', 'temperature'), str(capteur.temperature()).encode(), retain=True, qos=0)
        client.publish(topic('salon', 'humidite'), str(capteur.humidity()).encode(), retain=True, qos=0)
        
    except OSError as e:
        print("Échec lecture/publication DHT11 :", e)

    luminosite = lire_luminosite_pct(ldr)
    client.publish(topic('salon', 'luminosite'), str(luminosite).encode(), retain=True)


def publier_mouvement(client, pir, precedent, led_alarme):  # palier 3
    valeur_actuelle = pir.value()
    try :
        if (valeur_actuelle != precedent) :
            payload = b'0'
            if valeur_actuelle == 1 :
                payload = b'1'
                # led_alarme.value(1)
                client.publish(topic('alarme', 'led', 'state'), b'ON', retain=True, qos=1)
            else :
                # led_alarme.value(0)
                client.publish(topic('alarme', 'led', 'state'), b'OFF', retain=True, qos=1)

            client.publish(topic('entree', 'mouvement'), payload, qos=1)

    except OSError as e:
        print("Échec publication mouvements", e)
    return valeur_actuelle

def regle_alerte(client, temperature, led_alarme):  # appelee apres chaque mesure
    global alerte
    if (temperature > SEUIL_ALERTE_C) :
        alerte = True
        print("[alerte] ON : "+str(temperature)+"°C")
        client.publish(topic('salon', 'lampe', 'state'), b'ON', retain=True, qos=1)
        led_alarme.value(1)

    elif (temperature < SEUIL_RETOUR_C) :
        alerte = False
        print("[alerte] OFF : "+str(temperature)+"°C")
        client.publish(topic('salon', 'lampe', 'state'), b'FALSE', retain=True, qos=1)
        led_alarme.value(0)
    

def clignoter():  # fournie : appelee a chaque tour de boucle()
    if alerte:
        if lampe.etat() == 'ON':
            lampe.eteindre()
        else:
            lampe.allumer()

# Palier 4
def sur_message(chemin, message):  # palier 4, appelee par check_msg()
    chemin, valeur = chemin.decode(), message.decode().strip()
    if chemin.endswith('/porte/servo/set'):
        try:
            angle = int(valeur)
            angle = max(0, min(180, angle))
            servo.angle(angle)
            etats.append((topic('porte', 'servo', 'state'), str(angle).encode()))
        except ValueError:
            print("Erreur, la valeur est incorect.")

    elif chemin.endswith('/salon/lampe/set'):
        if valeur == 'ON':
            lampe.allumer()
        elif valeur == 'OFF':
            lampe.eteindre()
        etats.append((topic('salon', 'lampe', 'state'), str(lampe.etat()).encode()))

etats = [] 
def publier_etats(client):
    while etats:
        chemin, valeur = etats.pop(0)
        client.publish(chemin, valeur, retain=True, qos=1)

def lumière_de_démarrage():
    temps = [0.5, 0.3, 0.5]
    for i in range(0, len(temps)):
        lampe.allumer()
        time.sleep(temps[i])
        lampe.eteindre()
        time.sleep(temps[i])

def initialiser_les_valeurs_rqtt(client):
    client.publish(topic('entree', 'mouvement'), b'0', qos=1)
    client.publish(topic('salon', 'temperature'), str(0).encode(), retain=True, qos=0)
    client.publish(topic('salon', 'humidite'), str(0).encode(), retain=True, qos=0)
    client.publish(topic('salon', 'luminosite'), str(0).encode(), retain=True)

    valeur = b'OFF'
    if (lampe.etat() == True):
        valeur = b'ON'
    
    client.publish(topic('salon', 'lampe', 'state'), valeur, retain=True, qos=1)
    client.publish(topic('alarme', 'led', 'state'), b'OFF', retain=True, qos=1)
    client.publish(topic('salon', 'alerte', 'state'), b'OFF', retain=True, qos=1)


def main():
    pir = Pin(PIN_PIR, Pin.IN)
    capteur, ldr = dht.DHT11(Pin(PIN_DHT)), ADC(Pin(PIN_LDR))
    led_alarme = Pin(PIN_LED_ALARME, Pin.OUT, value=0)
    ldr.atten(ADC.ATTN_11DB)
    print('demarrage, lampe', lampe.etat())
    lampe.allumer()
    connecter_wifi(network.WLAN(network.STA_IF))
    client = None
    if PALIER >= 3:
        client = connecter_mqtt()
        lampe.eteindre()
        initialiser_les_valeurs_rqtt(client)

        if PALIER >= 4:
            client.set_callback(sur_message)
            client.subscribe(topic('+', '+', 'set'), qos=1)
    else :
        lampe.eteindre()
    boucle(client, pir, capteur, ldr, led_alarme)

def boucle(client, pir, capteur, ldr, led_alarme):
    mouvement, dernier = 0, time.time() - INTERVALLE_S
    while True:
        if PALIER >= 3:
            mouvement = publier_mouvement(client, pir, mouvement, led_alarme)
        
        scenario_porte(pir, servo, lampe)
        
        if PALIER >= 4:
            client.check_msg()
            publier_etats(client)
        
        if PALIER >= 3 and time.time() - dernier >= INTERVALLE_S:
            publier_capteurs(client, capteur, ldr)
            dernier = time.time()

        try :         
            temperature = capteur.temperature()     
            regle_alerte(client, temperature, led_alarme)
        except OSError as e:
                print("Échec lecture de la température :", e)

        clignoter()
        
        time.sleep(0.2)


# --------------------------------------------
if __name__=="__main__":
    main()

