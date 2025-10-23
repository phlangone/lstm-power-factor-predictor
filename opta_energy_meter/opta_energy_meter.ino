/**
 * Author: Paulo H. Langone Miranda
 */

/**
 * Standard libs
 */
#include <stdio.h>

/**
 * Finder 7M 
 */
#include <Finder7M.h>

/**
 * RTOS Mbed
 */
#include <rtos.h>
using namespace rtos;

/**
 * Bibliotecas MQTT e WiFi
*/
#include <ArduinoMqttClient.h>
#include <WiFi.h>

/**
 * Biblioteca para manipular JSON
*/
#include <Arduino_JSON.h>

/**
 * Depuração (0 - Não; 1 - Sim)
 */
#define DEBUG 1

/**
 * Credenciais WiFi 
 */
const char* WIFI_SSID = "Pos_Sist_Emb";
const char* WIFI_PASS = "LPFS@senai109";

/**
 * Configurações MQTT
 */
const char* MQTT_BROKER_IP = "broker.hivemq.com";
const int MQTT_BROKER_PORT = 1883;

/**
 * Tópicos MQTT
 */
const char* MQTT_TOPIC_PUB = "energy/data";

/**
 * Configurações Modbus
 */
const int MODBUS_7M_ADDRESS = 1;

/**
 * Estrutura de dados de energia
 */
typedef struct {
  float runtime;           // Tempo de operação (s)
  float voltage;           // Tensão média (V)
  float current;           // Corrente média (A)
  float activePower;      // Potência ativa total (kW)
  float reactivePower;    // Potência reativa total (kVAr)
  float apparentPower;    // Potência aparente total (kVA)
  float powerFactor;      // Fator de potência
  float frequency;         // Frequência (Hz)
  float activeEnergy;     // Energia ativa acumulada (kWh)
} energy_data_t;

/**
 * Cria objetos WiFiClient e MqttClient
 * Cria objeto finder7m
 */
WiFiClient wifiClient;
MqttClient mqttClient(wifiClient);
Finder7M f7m;

/**
  * Fila de comunicação entre as Threads
  */
Queue<energy_data_t, 5> energyQueue;

/**
 * Mutex para acesso à Serial
 */
Mutex serialMutex;

/**
 * Função de callback chamada quando uma mensagem é publicada em um tópico assinado
*/
void onMqttMessage(int messageSize) 
{
  // NÃO IMPLEMENTADA
}

/**
 * setup
*/
void setup() 
{
  /**
   * Inicia a Serial
  */
  Serial.begin(9600);
  while (!Serial);

  Serial.println("Iniciando Opta Energy Monitor...");

  /**
   * Cria e inicia as threads
   */
  static Thread MB_Thread;
  static Thread MQTT_Thread;
  MB_Thread.start(&ModbusReadThread);
  MQTT_Thread.start(&MqttThread);
}

/**
 * Thread para publicar os dados de energia ao broker MQTT
 */
void MqttThread()
{
  energy_data_t energyDataFromQueue;

  /**
   * Tentativa de conexão WiFi com o AP,,03
  */
  serialMutex.lock();
  Serial.print("Tentando se conectar WPA com o AP de SSID: ");
  Serial.println(WIFI_SSID);
  serialMutex.unlock();
  while (WiFi.begin(WIFI_SSID, WIFI_PASS) != WL_CONNECTED) 
  {
    // Falha, tentar novamente...
    serialMutex.lock();
    Serial.print(".");
    serialMutex.unlock();
    delay(5000);
  }
  serialMutex.lock();
  Serial.println("Conectado à rede WiFi!\n");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
  serialMutex.unlock();

  /**
   * Tentativa de conexão com o broker MQTT
  */
  serialMutex.lock();
  Serial.print("Tentando se conectar ao broker: ");
  Serial.println(MQTT_BROKER_IP);
  serialMutex.unlock();
  if (!mqttClient.connect(MQTT_BROKER_IP, MQTT_BROKER_PORT)) 
  {
    serialMutex.lock();
    Serial.print("A conexão com o broker falhou! Erro = ");
    Serial.println(mqttClient.connectError());
    serialMutex.unlock();
  }
  else
  {
    serialMutex.lock();
    Serial.println("Conectado ao broker MQTT!\n"); 
    serialMutex.unlock(); 
  }

  /**
   * Registra função de callback para eventos
   * Assina tópicos de interesse
   */
  mqttClient.onMessage(onMqttMessage);  

  for(;;)
  {
    // Aguarda dado da fila
    osEvent evt = energyQueue.get(1000);
    if (evt.status == osEventMessage)
    {
      energy_data_t* energyDataFromQueue = (energy_data_t*)evt.value.p;
      publishEnergyData(energyDataFromQueue);
    }

    ThisThread::sleep_for(100);
  }
}

/**
 * Thread de leitura dos dados via Modbus RTU
 */
void ModbusReadThread() 
{
  energy_data_t energyData;

  /**
   * Inicia cliente (master) Modbus RTU
   */
  serialMutex.lock();
  Serial.println("Iniciando cliente Modbus RTU");
  serialMutex.unlock();

  if (!f7m.init(9600)) 
  {
    serialMutex.lock();
    Serial.println("Falha ao iniciar Finder 7M!");
    serialMutex.unlock();
  }
  else
  {
    serialMutex.lock();
    Serial.println("Finder 7M iniciado!");
    serialMutex.unlock();
  }

  for(;;)
  {
    // Ler parâmetros de energia
    serialMutex.lock();
    Serial.println("\n--- Lendo parâmetros de energia ---");
    serialMutex.unlock();

    if (readEnergyParameters(&energyData)) 
	  {
      serialMutex.lock();
      Serial.println("Leitura Modbus bem-sucedida!");
      serialMutex.unlock();
      
      // Exibir dados no Serial Monitor
      if (DEBUG)
      {
        serialMutex.lock();
        Serial.println("\nDados lidos:");
        Serial.print("Runtime: "); Serial.print(energyData.runtime); Serial.println(" s");
        Serial.print("Tensão: "); Serial.print(energyData.voltage); Serial.println(" V");
        Serial.print("Corrente: "); Serial.print(energyData.current); Serial.println(" A");
        Serial.print("Potência Ativa: "); Serial.print(energyData.activePower); Serial.println(" W");
        Serial.print("Potência Reativa: "); Serial.print(energyData.reactivePower); Serial.println(" VAr");
        Serial.print("Potência Aparente: "); Serial.print(energyData.apparentPower); Serial.println(" VA");
        Serial.print("Fator de Potência: "); Serial.println(energyData.powerFactor);
        Serial.print("Frequência: "); Serial.print(energyData.frequency); Serial.println(" Hz");
        Serial.print("Energia Total: "); Serial.print(energyData.activeEnergy); Serial.println(" kWh");
        serialMutex.unlock();
      }

      // Envia para a fila
      energyQueue.put(&energyData);
    } 

    else 
    {
      serialMutex.lock();
      Serial.println("Erro na leitura Modbus!");
      serialMutex.unlock();
    } 

    // Aguardar antes da próxima leitura
    ThisThread::sleep_for(5000); 
  }
}

/**
 * loop()
 */
void loop()
{
    // Keep Alive MQTT
    mqttClient.poll();

    // Aguarda 1s
    delay(1000);
}

/**
 * Função para ler todos os parâmetros de energia do Finder 7M
 */
bool readEnergyParameters(energy_data_t *data)
{
  bool success = true;

  // Runtime
  Measure runtime = f7m.getRunTime(MODBUS_7M_ADDRESS);
  data->runtime = runtime.toFloat();
  success &= !runtime.isReadError();
  delay(10);

  // Tensão
  Measure voltage = f7m.getVoltagePhase1(MODBUS_7M_ADDRESS);
  data->voltage = voltage.toFloat();
  success &= !voltage.isReadError();
  delay(10);

  // Potência Ativa
  Measure activePower = f7m.getActivePowerTotal(MODBUS_7M_ADDRESS);
  data->activePower = activePower.toFloat();
  success &= !activePower.isReadError();
  delay(10);

  // Potência Reativa
  Measure reactivePower = f7m.getReactivePowerTotal(MODBUS_7M_ADDRESS);
  data->reactivePower = reactivePower.toFloat();
  success &= !reactivePower.isReadError();
  delay(10);

  // Potência Aparente
  Measure apparentPower = f7m.getApparentPowerTotal(MODBUS_7M_ADDRESS);
  data->apparentPower = apparentPower.toFloat();
  success &= !apparentPower.isReadError();
  delay(10);

  // Fator de Potência
  Measure powerFactor = f7m.getPowerFactorTotal(MODBUS_7M_ADDRESS);
  data->powerFactor = powerFactor.toFloat();
  success &= !powerFactor.isReadError();
  delay(10);

  // Frequência
  Measure frequency = f7m.getFrequency(MODBUS_7M_ADDRESS);
  data->frequency = frequency.toFloat();
  success &= !frequency.isReadError();
  delay(10);

  // Corrente
  Measure current = f7m.getCurrentPhase1(MODBUS_7M_ADDRESS);
  data->current = current.toFloat();
  success &= !current.isReadError();
  delay(10);

  // Energia (Ativa)
  Measure activeEnergy = f7m.getMIDInActiveEnergy(MODBUS_7M_ADDRESS);
  data->activeEnergy = activeEnergy.toFloat();
  success &= !activeEnergy.isReadError();

  return success;
}

/**
 * Função para publicar todos os dados via MQTT
 */
void publishEnergyData(const energy_data_t* data) 
{
  if (!mqttClient.connected()) 
  {
    serialMutex.lock();
    Serial.println("MQTT desconectado, tentando reconectar...");
    serialMutex.unlock();
    if (!mqttClient.connect(MQTT_BROKER_IP, MQTT_BROKER_PORT)) 
    {
      serialMutex.lock();
      Serial.print("Falha na conexão MQTT: ");
      Serial.println(mqttClient.connectError());
      serialMutex.unlock();
      return;
    }
  }

  // Cria o JSON a partir da estrutura
  JSONVar json = criarJSONEnergyData(data);

  // Converte para string
  String payload = JSON.stringify(json);

  // Publica no tópico
  mqttClient.beginMessage(MQTT_TOPIC_PUB);
  mqttClient.print(payload.c_str());
  mqttClient.endMessage();
}

/**
 * Função para criar objeto JSON com os dados de energia
 */
JSONVar criarJSONEnergyData(const energy_data_t* data) 
{
  // Cria o objeto JSON
  JSONVar json;

  // Buffer para formatação
  char buffer[32];

  // Formata cada valor com 3 casas decimais como string
  snprintf(buffer, sizeof(buffer), "%.3f", data->runtime);
  json["runtime"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->voltage);
  json["voltage"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->current);
  json["current"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->activePower);
  json["activePower"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->reactivePower);
  json["reactivePower"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->apparentPower);
  json["apparentPower"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->powerFactor);
  json["powerFactor"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->frequency);
  json["frequency"] = buffer;
  
  snprintf(buffer, sizeof(buffer), "%.3f", data->activeEnergy);
  json["activeEnergy"] = buffer;

  return json;
}
