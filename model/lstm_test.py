# ===============================================
# SCRIPT: testar_modelo.py
# Teste do modelo LSTM para Fator de Potência
# ===============================================

from keras.models import load_model
from sklearn.preprocessing import MinMaxScaler
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pickle

# ========== CONFIGURAÇÕES ==========
CAMINHO_ARQUIVO = 'logger.csv'
JANELA_TEMPORAL = 90

# ========== CARREGAMENTO DOS DADOS ==========
print("Carregando dados...")
base = pd.read_csv(CAMINHO_ARQUIVO, sep=';')
base = base[base['Sensor'].str.lower().str.contains('fator') |
            base['Sensor'].str.lower().str.contains('powerfactor')]
base = base.dropna(subset=['Value'])
dados_completos = base[['Value']].values

# ========== CARREGAMENTO DO MODELO ==========
print("\nCarregando modelo e normalizador...")
modelo = load_model('modelo_lstm_fator_potencia.h5')

with open('normalizador.pkl', 'rb') as f:
    normalizador = pickle.load(f)

# ========== PREPARAÇÃO DOS DADOS ==========
indice_divisao = int(len(dados_completos) * 0.8)
base_treinamento = dados_completos[:indice_divisao]
base_teste = dados_completos[indice_divisao:]

dados_teste_completos = np.concatenate(
    (base_treinamento[-JANELA_TEMPORAL:], base_teste),
    axis=0
)

dados_teste_normalizados = normalizador.transform(dados_teste_completos)

X_teste = []
for i in range(JANELA_TEMPORAL, len(dados_teste_normalizados)):
    X_teste.append(dados_teste_normalizados[i-JANELA_TEMPORAL:i, 0])

X_teste = np.array(X_teste)
X_teste = np.reshape(X_teste, (X_teste.shape[0], X_teste.shape[1], 1))

# ========== PREVISÕES ==========
print("Realizando previsões...")
previsoes = modelo.predict(X_teste)
previsoes = normalizador.inverse_transform(previsoes)

# ========== MÉTRICAS ==========
print("\n" + "="*50)
print("RESULTADOS")
print("="*50)
print(f"Média dos valores reais (teste): {base_teste.mean():.4f}")
print(f"Média das previsões: {previsoes.mean():.4f}")

mae = np.mean(np.abs(base_teste - previsoes))
mape = np.mean(np.abs((base_teste - previsoes) / base_teste)) * 100

print(f"Erro Médio Absoluto (MAE): {mae:.4f}")
print(f"Erro Percentual Médio Absoluto (MAPE): {mape:.2f}%")

# ========== GRÁFICOS ==========
# Primeira figura: Gráficos de previsões
plt.figure(figsize=(18, 8))  

# Gráfico 1: Previsões x Valores Reais 
plt.subplot(2, 1, 1)  
# plt.plot(base_teste, color='red', label='Valores Reais', linewidth=1.5)
# plt.plot(previsoes, color='blue', label='Previsões', linewidth=1.5, alpha=0.7)
plt.plot(base_teste, color='red', linewidth=1.5)
plt.plot(previsoes, color='blue', linewidth=1.5, alpha=0.7)
plt.title('Previsão do Fator de Potência')
plt.xlabel('Linha do tempo')
plt.ylabel('Fator de Potência')
plt.legend()
plt.grid(True, alpha=0.3)

# Gráfico 2: Zoom nas primeiras 50 amostras
plt.subplot(2, 1, 2)  
limite = min(50, len(base_teste))
# plt.plot(base_teste[:limite], color='red', label='Valores Reais', linewidth=1.5)
# plt.plot(previsoes[:limite], color='blue', label='Previsões', linewidth=1.5, alpha=0.7)
plt.plot(base_teste[:limite], color='red', linewidth=1.5)
plt.plot(previsoes[:limite], color='blue', linewidth=1.5, alpha=0.7)
plt.title(f'Primeiras {limite} Amostras')
plt.xlabel('Linha do Tempo')
plt.ylabel('Fator de Potência')
plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Segunda figura: Gráficos de análise de erros
plt.figure(figsize=(18, 8)) 
erros = base_teste - previsoes

# Gráfico 3: Distribuição dos erros - TOPO
plt.subplot(2, 1, 1)  
plt.hist(erros, bins=50, edgecolor='black', alpha=0.7)
plt.title('Distribuição dos Erros')
plt.xlabel('Erro (Real - Previsto)')
plt.ylabel('Frequência')
plt.grid(True, alpha=0.3)

# Gráfico 4: Dispersão real vs previsto - EMBAIXO
plt.subplot(2, 1, 2)  
plt.scatter(base_teste, previsoes, alpha=0.3)
plt.plot([base_teste.min(), base_teste.max()],
         [base_teste.min(), base_teste.max()],
         'r--', linewidth=2)
plt.title('Valores Reais vs Previsões')
plt.xlabel('Valores Reais')
plt.ylabel('Previsões')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()