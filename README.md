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
- 📡 Comunicação **bidirecional via MQTT** — Node-RED controla os atuadores e ESP32 responde em tempo real
- 🎨 **Dashboard fofo** no Node-RED com cores pastéis e cards interativos
- 📊 Registro automático de alertas no **Google Sheets**
- 📧 Envio automático de **email** ao detectar alertas

---

## 🗂️ Estrutura do Repositório

```
📁 casa-inteligente-iot/
├── 📄 main.py              # Firmware MicroPython principal
├── 📄 ssd1306.py           # Driver do display OLED
├── 📄 diagram.json         # Circuito Wokwi (VS Code)
├── 📄 wokwi.toml           # Configuração do simulador Wokwi
├── 📄 nodered_flow.json    # Fluxo completo do Node-RED
├── 📄 dashboard_template.html  # Template HTML do dashboard fofo
├── 📄 apps_script.js       # Google Apps Script (Sheets + Email)
└── 📄 README.md
```

> ⚠️ **Atenção:** o firmware `.bin` do MicroPython não está incluído por ser um arquivo grande.  
> Baixe em: https://micropython.org/download/ESP32_GENERIC/ → versão **v1.27.0 (2025-12-09)**

---

## 🛠️ Pré-requisitos

| Ferramenta | Versão |
|-----------|--------|
| VS Code | Qualquer |
| Extensão Wokwi (VS Code) | Community License |
| Python 3 | 3.9+ |
| mpremote | 1.28 |
| Node.js | 18+ |
| Node-RED | 4.x |
| node-red-dashboard | 3.x |

---

## 🚀 Como Executar

### 1. Clonar o repositório

```bash
git clone https://github.com/SEU_USUARIO/casa-inteligente-iot.git
cd casa-inteligente-iot
```

### 2. Baixar o firmware MicroPython

Baixe `ESP32_GENERIC-20251209-v1.27.0.bin` em https://micropython.org/download/ESP32_GENERIC/  
e coloque na raiz da pasta do projeto.

### 3. Instalar mpremote

```bash
pip3 install mpremote==1.28 --user
```

### 4. Abrir no VS Code

```bash
code .
```

### 5. Iniciar a simulação Wokwi

- Clique no `diagram.json`
- Clique no **▶** para iniciar
- Aguarde `>>>` aparecer no Wokwi Terminal

### 6. Carregar o firmware no ESP32 simulado

No terminal do Mac/Linux:

```bash
# Passo 1 — rodar o comando
python3 ~/.local/bin/mpremote connect port:rfc2217://localhost:4000 \
  fs cp ssd1306.py :ssd1306.py + \
  fs cp main.py :main.py + reset

# Passo 2 — clicar no Wokwi Terminal e pressionar Ctrl+A
# Passo 3 — rodar o mesmo comando novamente
```

> 💡 **Dica:** o Wokwi Terminal precisa estar visível enquanto o comando roda.

O sistema exibirá no terminal:
```
WiFi OK! IP: 10.13.37.3
MQTT OK!
Web: http://10.13.37.3
Sensores: {'temp': 24.0, 'umid': 40.0, ...}
```

---

## 🎛️ Configurando o Node-RED

### 1. Instalar e iniciar

```bash
npm install -g node-red
node-red
```

### 2. Importar o fluxo

- Acesse http://localhost:1880
- Menu **☰ → Importar** → selecione `nodered_flow.json`
- No nó **Dashboard Visual**, cole o conteúdo de `dashboard_template.html`
- Clique em **Implementar**

### 3. Acessar o dashboard

```
http://localhost:1880/ui
```

---

## 📊 Configurando Google Sheets + Email

### 1. Criar a planilha

- Acesse https://sheets.google.com
- Crie uma planilha chamada **"Alertas Casa Inteligente"**
- Linha 1: `Data/Hora | Tipo de Alerta | Sensor | Valor`
- Copie o **ID** da planilha (da URL)

### 2. Criar o Apps Script

- Na planilha: **Extensões → Apps Script**
- Cole o conteúdo de `apps_script.js`
- Substitua as variáveis no topo:
  ```javascript
  var SPREADSHEET_ID = 'SEU_ID_AQUI';
  var EMAIL_DESTINO  = 'EMAIL_AQUI';
  var NOME_REMETENTE = 'SEU_NOME_AQUI';
  ```
- Execute a função `testar()` para autorizar permissões
- **Implantar → Nova implantação** → Aplicativo da Web → Qualquer pessoa
- Copie a URL gerada

### 3. Atualizar o Node-RED

- No nó **Formata Alerta**, substitua `SUA_URL_APPS_SCRIPT_AQUI` pela URL copiada

---

## 📡 Tópicos MQTT

| Tópico | Direção | Descrição |
|--------|---------|-----------|
| `casa/sensor/temperatura` | ESP32 → Node-RED | Temperatura °C |
| `casa/sensor/umidade` | ESP32 → Node-RED | Umidade % |
| `casa/sensor/luminosidade` | ESP32 → Node-RED | Luminosidade 0-4095 |
| `casa/sensor/gas` | ESP32 → Node-RED | Gás/Fumaça 0-4095 |
| `casa/sensor/presenca` | ESP32 → Node-RED | Presença 0 ou 1 |
| `casa/alerta` | ESP32 → Node-RED | Alertas automáticos |
| `casa/cmd/led_vermelho` | Node-RED → ESP32 | on / off |
| `casa/cmd/led_verde` | Node-RED → ESP32 | on / off |
| `casa/cmd/led_azul` | Node-RED → ESP32 | on / off |
| `casa/cmd/servo` | Node-RED → ESP32 | 0, 90 ou 180 |
| `casa/cmd/buzzer` | Node-RED → ESP32 | on / off |

---

## 🔌 Esquema de Conexões (Wokwi)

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

## 📸 Screenshots

| Wokwi + OLED | Dashboard Node-RED |
|---|---|
| ESP32 rodando com sensores e OLED | Dashboard fofo com sensores e controles |

---

## 🎓 Tecnologias Utilizadas

`MicroPython` `MQTT` `HiveMQ` `Node-RED` `ESP32` `Wokwi` `Google Apps Script` `Google Sheets` `Gmail`

---

## 📝 Licença

Projeto acadêmico — uso educacional livre.
