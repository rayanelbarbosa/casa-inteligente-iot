# 🏡 Casa Inteligente — Sistema IoT com ESP32 + MicroPython + MQTT + Node-RED

> Projeto acadêmico — Disciplina de IoT | Bacharelado em Engenharia de Software | UMC
> Autora: **Rayane da Luz Barbosa**

---

## 📋 Sobre o Projeto

Sistema completo de automação residencial utilizando **ESP32 simulado no Wokwi (VS Code)**, programado em **MicroPython**, com comunicação via **MQTT** (HiveMQ), dashboard interativo no **Node-RED**, página web embarcada e integração com **Google Sheets + Gmail** para registro e notificação automática de alertas.

---

## ✅ Funcionalidades

- 🌡️ Leitura de **5 sensores**: DHT22 (temperatura + umidade), LDR (luminosidade), MQ-2 (gás/fumaça), PIR (presença)
- 💡 Controle de **5 atuadores**: LED Vermelho, LED Verde, LED Azul, Servo Motor (portão), Buzzer (alarme)
- 📟 Display **OLED SSD1306** com dados em tempo real
- 🌐 **Página web embarcada** no ESP32 com botões de controle individuais
- 📡 Comunicação **bidirecional via MQTT** — Node-RED controla os atuadores em tempo real
- 🎨 **Dashboard fofo** no Node-RED com cores pastéis e cards interativos
- 📊 Registro automático de alertas no **Google Sheets**
- 📧 Envio automático de **email** ao detectar alertas

---

## 🗂️ Estrutura do Repositório

```
📁 casa-inteligente-iot/
├── 📁 esp32/
│   ├── main.py                  # Firmware MicroPython principal
│   ├── ssd1306.py               # Driver do display OLED
│   ├── diagram.json             # Circuito Wokwi (VS Code)
│   └── wokwi.toml               # Configuração do simulador
├── 📁 nodered/
│   ├── nodered_flow.json        # Fluxo completo do Node-RED
│   └── dashboard_template.html  # Template HTML do dashboard fofo
├── 📁 google/
│   └── apps_script.js           # Google Apps Script (Sheets + Email)
├── 📄 README.md
└── 📄 .gitignore
```

> ⚠️ O firmware `.bin` do MicroPython não está incluído por ser um arquivo grande.
> Baixe em: https://micropython.org/download/ESP32_GENERIC/ → versão **v1.27.0 (2025-12-09)**
> Coloque na pasta `esp32/` antes de rodar.

---

## 🛠️ Pré-requisitos

- VS Code com extensão Wokwi (Community License)
- Python 3.9+
- mpremote 1.28: `pip3 install mpremote==1.28 --user`
- Node.js 18+
- Node-RED 4.x: `npm install -g node-red`
- node-red-dashboard 3.x

---

## 🚀 Como Executar

### 1. Clonar o repositório

```bash
git clone https://github.com/rayanelbarbosa/casa-inteligente-iot.git
cd casa-inteligente-iot
```

### 2. Abrir no VS Code

```bash
code esp32/
```

### 3. Iniciar a simulação Wokwi

- Clique no `diagram.json` → clique em **▶**
- Aguarde `>>>` aparecer no Wokwi Terminal

### 4. Carregar o firmware no ESP32 simulado

```bash
# Rode no terminal do Mac/Linux
python3 ~/.local/bin/mpremote connect port:rfc2217://localhost:4000 \
  fs cp esp32/ssd1306.py :ssd1306.py + \
  fs cp esp32/main.py :main.py + reset
```

Em seguida clique no **Wokwi Terminal** e pressione **Ctrl+A**, depois rode o mesmo comando novamente.

O terminal mostrará:
```
WiFi OK! IP: 10.13.37.3
MQTT OK!
Web: http://10.13.37.3
Sensores: {'temp': 24.0, 'umid': 40.0, ...}
```

---

## 🎛️ Configurando o Node-RED

```bash
node-red
```

- Acesse http://localhost:1880
- Menu **☰ → Importar** → selecione `nodered/nodered_flow.json`
- No nó **Dashboard Visual**, cole o conteúdo de `nodered/dashboard_template.html`
- No nó **Formata Alerta**, substitua `SUA_URL_APPS_SCRIPT_AQUI` pela URL do seu Apps Script
- Clique em **Implementar**
- Acesse o dashboard: http://localhost:1880/ui

---

## 📊 Configurando Google Sheets + Email

1. Crie uma planilha no Google Sheets com colunas: `Data/Hora | Tipo de Alerta | Sensor | Valor`
2. Copie o **ID** da planilha (da URL)
3. Abra **Extensões → Apps Script** e cole o conteúdo de `google/apps_script.js`
4. Substitua as variáveis no topo:

```javascript
var SPREADSHEET_ID  = 'SEU_ID_AQUI';
var EMAIL_DESTINO   = 'EMAIL_AQUI';
var NOME_REMETENTE  = 'SEU_NOME_AQUI';
```

5. Execute a função `testar()` para autorizar permissões
6. **Implantar → Nova implantação** → Aplicativo da Web → Qualquer pessoa
7. Copie a URL gerada e cole no nó **Formata Alerta** do Node-RED

---

## 📡 Tópicos MQTT

| Tópico | Direção | Descrição |
|--------|---------|-----------|
| `casa/sensor/temperatura` | ESP32 → Node-RED | Temperatura em °C |
| `casa/sensor/umidade` | ESP32 → Node-RED | Umidade em % |
| `casa/sensor/luminosidade` | ESP32 → Node-RED | Luminosidade 0–4095 |
| `casa/sensor/gas` | ESP32 → Node-RED | Gás/Fumaça 0–4095 |
| `casa/sensor/presenca` | ESP32 → Node-RED | Presença: 0 ou 1 |
| `casa/alerta` | ESP32 → Node-RED | Alertas automáticos |
| `casa/cmd/led_vermelho` | Node-RED → ESP32 | on / off |
| `casa/cmd/led_verde` | Node-RED → ESP32 | on / off |
| `casa/cmd/led_azul` | Node-RED → ESP32 | on / off |
| `casa/cmd/servo` | Node-RED → ESP32 | 0, 90 ou 180 |
| `casa/cmd/buzzer` | Node-RED → ESP32 | on / off |

---

## 🔌 Pinagem ESP32

| Componente | GPIO | Tipo |
|-----------|------|------|
| DHT22 | 15 | Digital |
| LDR | 34 | ADC |
| MQ-2 | 35 | ADC |
| PIR | 27 | Digital |
| LED Vermelho | 25 | Digital + R 220Ω |
| LED Verde | 26 | Digital + R 220Ω |
| LED Azul | 33 | Digital + R 220Ω |
| Servo Motor | 18 | PWM 50Hz |
| Buzzer | 19 | PWM |
| OLED SDA | 21 | I2C |
| OLED SCL | 22 | I2C |

---

## 🎓 Tecnologias

`MicroPython` `ESP32` `Wokwi` `MQTT` `HiveMQ` `Node-RED` `Google Apps Script` `Google Sheets` `Gmail`

---

## 📝 Licença

Projeto acadêmico — uso educacional livre.
