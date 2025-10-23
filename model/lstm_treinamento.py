# ===============================================
# SCRIPT: treinar_modelo.py
# Treinamento do modelo LSTM para Fator de Potência
# ===============================================

from keras.models import Sequential
from keras.layers import Dense, Dropout, LSTM
from sklearn.preprocessing import MinMaxScaler
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pickle

# ========== CONFIGURAÇÕES ==========
CAMINHO_ARQUIVO = 'logger.csv'  # Arquivo CSV com dados
PERCENTUAL_TESTE = 0.2          # 20% para teste, 80% treino
JANELA_TEMPORAL = 90            # Janela temporal (número de amostras anteriores)
EPOCHS = 50                     # Número de épocas
BATCH_SIZE = 128                # Tamanho do batch

# ========== CARREGAMENTO DOS DADOS ==========
print("Carregando dados...")
base = pd.read_csv(CAMINHO_ARQUIVO, sep=';')

print(f"Total de registros: {len(base)}")
print(f"Colunas disponíveis: {base.columns.tolist()}")

# Filtra apenas os dados do sensor de Fator de Potência
base = base[base['Sensor'].str.lower().str.contains('fator') |
            base['Sensor'].str.lower().str.contains('powerfactor')]

print(f"Registros de Fator de Potência: {len(base)}")

# Remove valores nulos
base = base.dropna(subset=['Value'])
print(f"Registros após remover nulos: {len(base)}")

# Extrai apenas a coluna 'Value'
dados_completos = base[['Value']].values
print(f"Shape dos dados: {dados_completos.shape}")

# ========== DIVISÃO TREINO/TESTE ==========
indice_divisao = int(len(dados_completos) * (1 - PERCENTUAL_TESTE))
base_treinamento = dados_completos[:indice_divisao]
base_teste = dados_completos[indice_divisao:]

print(f"\nTreinamento: {len(base_treinamento)} registros")
print(f"Teste: {len(base_teste)} registros")

# ========== NORMALIZAÇÃO ==========
print("\nNormalizando dados...")
normalizador = MinMaxScaler(feature_range=(0, 1))
base_treinamento_normalizada = normalizador.fit_transform(base_treinamento)

# ========== PREPARAÇÃO DOS DADOS ==========
print("Preparando dados de treinamento...")
previsores = []
valores_reais = []

for i in range(JANELA_TEMPORAL, len(base_treinamento_normalizada)):
    previsores.append(base_treinamento_normalizada[i-JANELA_TEMPORAL:i, 0])
    valores_reais.append(base_treinamento_normalizada[i, 0])

previsores = np.array(previsores)
valores_reais = np.array(valores_reais)
previsores = np.reshape(previsores, (previsores.shape[0], previsores.shape[1], 1))

print(f"Shape dos previsores: {previsores.shape}")
print(f"Shape dos valores reais: {valores_reais.shape}")

# ========== CONSTRUÇÃO DO MODELO LSTM ==========
print("\nConstruindo modelo LSTM...")
regressor = Sequential()
regressor.add(LSTM(units=100, return_sequences=True, input_shape=(JANELA_TEMPORAL, 1)))
regressor.add(Dropout(0.3))
regressor.add(LSTM(units=50, return_sequences=True))
regressor.add(Dropout(0.3))
regressor.add(LSTM(units=50, return_sequences=True))
regressor.add(Dropout(0.3))
regressor.add(LSTM(units=50))
regressor.add(Dropout(0.3))
regressor.add(Dense(units=1, activation='linear'))

regressor.compile(optimizer='adam', loss='mean_squared_error', metrics=['mean_absolute_error'])
regressor.summary()

# ========== TREINAMENTO ==========
print(f"\nIniciando treinamento com {EPOCHS} épocas...")
historico = regressor.fit(
    previsores, valores_reais,
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    validation_split=0.1,
    verbose=1
)

# ========== SALVAMENTO ==========
regressor.save('modelo_lstm_fator_potencia.h5')
print("\nModelo salvo: modelo_lstm_fator_potencia.h5")

with open('normalizador.pkl', 'wb') as f:
    pickle.dump(normalizador, f)
print("Normalizador salvo: normalizador.pkl")

# ========== VISUALIZAÇÃO ==========
plt.figure(figsize=(8, 4))
plt.plot(historico.history['loss'], label='Loss Treino')
plt.plot(historico.history['val_loss'], label='Loss Validação')
plt.title('Histórico de Loss')
plt.xlabel('Época')
plt.ylabel('Loss')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

print("\nTreinamento concluído!")
print("\nTreinamento concluído!")