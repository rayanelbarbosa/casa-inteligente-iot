import network
import time
import socket
from machine import Pin, PWM, SoftI2C, ADC
from umqtt.simple import MQTTClient
import dht
import ssd1306

WIFI_SSID = "Wokwi-GUEST"
WIFI_PASS = ""
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_CLIENT = "esp32-casa-rayane"

T_TEMP = "casa/sensor/temperatura"
T_UMID = "casa/sensor/umidade"
T_LUZ = "casa/sensor/luminosidade"
T_GAS = "casa/sensor/gas"
T_PIR = "casa/sensor/presenca"
T_ALERTA = "casa/alerta"
T_LED_R = "casa/cmd/led_vermelho"
T_LED_G = "casa/cmd/led_verde"
T_LED_B = "casa/cmd/led_azul"
T_SERVO = "casa/cmd/servo"
T_BUZZER = "casa/cmd/buzzer"

dht_sensor = dht.DHT22(Pin(15))
pir = Pin(27, Pin.IN)
ldr_adc = ADC(Pin(34)); ldr_adc.atten(ADC.ATTN_11DB)
gas_adc = ADC(Pin(35)); gas_adc.atten(ADC.ATTN_11DB)
led_r = Pin(25, Pin.OUT)
led_g = Pin(26, Pin.OUT)
led_b = Pin(33, Pin.OUT)
servo_pwm = PWM(Pin(18), freq=50)
buzzer = PWM(Pin(19), freq=1000)
buzzer.duty(0)
i2c = SoftI2C(scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

estado = {"led_r": False, "led_g": False, "led_b": False, "servo": 0, "buzzer": False}
leituras = {"temp": 0.0, "umid": 0.0, "luz": 0, "gas": 0, "pir": 0}

def mover_servo(angulo):
    duty = int(40 + (angulo / 180) * 75)
    servo_pwm.duty(duty)
    estado["servo"] = angulo

def atualizar_oled():
    oled.fill(0)
    oled.text("Casa Inteligente", 0, 0)
    oled.text("T:{:.1f}C H:{:.0f}%".format(leituras["temp"], leituras["umid"]), 0, 12)
    oled.text("Luz:{}".format(leituras["luz"]), 0, 24)
    oled.text("Gas:{}".format(leituras["gas"]), 0, 36)
    oled.text("PIR:{}".format("SIM" if leituras["pir"] else "NAO"), 0, 48)
    oled.show()

def ler_sensores():
    try:
        dht_sensor.measure()
        leituras["temp"] = dht_sensor.temperature()
        leituras["umid"] = dht_sensor.humidity()
    except Exception as e:
        print("Erro DHT:", e)
    leituras["luz"] = ldr_adc.read()
    leituras["gas"] = gas_adc.read()
    leituras["pir"] = pir.value()

def verificar_alertas(client):
    if leituras["temp"] > 35:
        msg = "TEMP ALTA:{:.1f}C".format(leituras["temp"])
        client.publish(T_ALERTA, msg)
        buzzer.duty(512); time.sleep(0.3); buzzer.duty(0)
        print("ALERTA:", msg)
    if leituras["gas"] > 3800:
        msg = "GAS DETECTADO:{}".format(leituras["gas"])
        client.publish(T_ALERTA, msg)
        buzzer.duty(512); time.sleep(0.3); buzzer.duty(0)
        print("ALERTA:", msg)
    if leituras["pir"]:
        client.publish(T_ALERTA, "PRESENCA DETECTADA")
        print("ALERTA: PRESENCA")

def mqtt_callback(topic, msg):
    t = topic.decode()
    m = msg.decode().strip().lower()
    print("CMD:", t, "->", m)
    if t == T_LED_R:
        estado["led_r"] = (m == "on"); led_r.value(1 if estado["led_r"] else 0)
    elif t == T_LED_G:
        estado["led_g"] = (m == "on"); led_g.value(1 if estado["led_g"] else 0)
    elif t == T_LED_B:
        estado["led_b"] = (m == "on"); led_b.value(1 if estado["led_b"] else 0)
    elif t == T_SERVO:
        try: mover_servo(int(m))
        except: pass
    elif t == T_BUZZER:
        estado["buzzer"] = (m == "on")
        buzzer.duty(512 if estado["buzzer"] else 0)
    atualizar_oled()

def pagina_html():
    return """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Casa Inteligente</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:Arial;background:#1a1a2e;color:#eee;text-align:center;padding:20px}}
h1{{color:#e94560}}.card{{background:#16213e;border-radius:12px;padding:15px;margin:10px auto;max-width:400px}}
button{{background:#e94560;color:#fff;border:none;padding:10px 20px;border-radius:8px;margin:5px;cursor:pointer;font-size:1em}}
.on{{background:#0f9b58}}</style></head>
<body><h1>Casa Inteligente</h1>
<div class="card"><h2>Sensores</h2>
<p>Temperatura: {temp:.1f}C</p><p>Umidade: {umid:.0f}%</p>
<p>Luminosidade: {luz}</p><p>Gas: {gas}</p><p>Presenca: {pir}</p></div>
<div class="card"><h2>Luzes</h2>
<a href="/led_r/toggle"><button class="{cr}">LED Vermelho: {lr}</button></a><br>
<a href="/led_g/toggle"><button class="{cg}">LED Verde: {lg}</button></a><br>
<a href="/led_b/toggle"><button class="{cb}">LED Azul: {lb}</button></a></div>
<div class="card"><h2>Portao</h2>
<a href="/servo/0"><button>Fechar</button></a>
<a href="/servo/90"><button>Meio</button></a>
<a href="/servo/180"><button>Abrir</button></a></div>
<div class="card"><h2>Alarme</h2>
<a href="/buzzer/toggle"><button class="{cbz}">Buzzer: {bz}</button></a></div>
</body></html>""".format(
        temp=leituras["temp"], umid=leituras["umid"],
        luz=leituras["luz"], gas=leituras["gas"],
        pir="Sim" if leituras["pir"] else "Nao",
        lr="ON" if estado["led_r"] else "OFF",
        lg="ON" if estado["led_g"] else "OFF",
        lb="ON" if estado["led_b"] else "OFF",
        bz="ON" if estado["buzzer"] else "OFF",
        cr="on" if estado["led_r"] else "",
        cg="on" if estado["led_g"] else "",
        cb="on" if estado["led_b"] else "",
        cbz="on" if estado["buzzer"] else "")

def tratar_web(conn, client, path):
    if path == "/led_r/toggle":
        estado["led_r"] = not estado["led_r"]; led_r.value(1 if estado["led_r"] else 0)
        client.publish(T_LED_R, "on" if estado["led_r"] else "off")
    elif path == "/led_g/toggle":
        estado["led_g"] = not estado["led_g"]; led_g.value(1 if estado["led_g"] else 0)
        client.publish(T_LED_G, "on" if estado["led_g"] else "off")
    elif path == "/led_b/toggle":
        estado["led_b"] = not estado["led_b"]; led_b.value(1 if estado["led_b"] else 0)
        client.publish(T_LED_B, "on" if estado["led_b"] else "off")
    elif path.startswith("/servo/"):
        try: ang = int(path.split("/")[-1]); mover_servo(ang); client.publish(T_SERVO, str(ang))
        except: pass
    elif path == "/buzzer/toggle":
        estado["buzzer"] = not estado["buzzer"]
        buzzer.duty(512 if estado["buzzer"] else 0)
        client.publish(T_BUZZER, "on" if estado["buzzer"] else "off")
    atualizar_oled()
    html = pagina_html()
    conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n" + html)
    conn.close()

def main():
    print("Iniciando sistema...")
    oled.fill(0); oled.text("Iniciando...", 0, 0); oled.show()
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASS)
    for _ in range(20):
        if wlan.isconnected(): break
        print(".", end=""); time.sleep(0.5)
    ip = wlan.ifconfig()[0]
    print("\nWiFi OK! IP:", ip)
    oled.fill(0); oled.text("WiFi OK!", 0, 0); oled.text(ip, 0, 12); oled.show()
    mqtt = MQTTClient(MQTT_CLIENT, MQTT_BROKER, port=MQTT_PORT)
    mqtt.set_callback(mqtt_callback)
    mqtt.connect()
    for t in [T_LED_R, T_LED_G, T_LED_B, T_SERVO, T_BUZZER]:
        mqtt.subscribe(t)
    print("MQTT OK!")
    oled.fill(0); oled.text("MQTT OK!", 0, 0); oled.text(ip, 0, 12); oled.show()
    time.sleep(1)
    srv = socket.socket()
    srv.bind(("", 80)); srv.listen(1); srv.setblocking(False)
    print("Web: http://{}".format(ip))
    ultimo_pub = 0
    while True:
        try:
            conn, addr = srv.accept()
            conn.settimeout(2)
            req = conn.recv(1024).decode()
            path = req.split(" ")[1] if " " in req else "/"
            tratar_web(conn, mqtt, path)
        except OSError: pass
        agora = time.ticks_ms()
        if time.ticks_diff(agora, ultimo_pub) >= 2000:
            ultimo_pub = agora
            ler_sensores()
            mqtt.publish(T_TEMP, str(leituras["temp"]))
            mqtt.publish(T_UMID, str(leituras["umid"]))
            mqtt.publish(T_LUZ, str(leituras["luz"]))
            mqtt.publish(T_GAS, str(leituras["gas"]))
            mqtt.publish(T_PIR, str(leituras["pir"]))
            verificar_alertas(mqtt)
            atualizar_oled()
            print("Sensores:", leituras)
        mqtt.check_msg()
        time.sleep_ms(50)

main()
