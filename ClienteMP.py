import socket          # Para conectar ao servidor
import time            # Para controlar o tempo de envio
import random          # Para gerar temperaturas simuladas
import datetime        # Para registrar data/hora
import threading       # Para ouvir alertas em paralelo

# 🔹 Cria o socket do cliente e conecta ao servidor
cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
cliente.connect(('localhost', 5000))  #  Altere para o IP real do servidor, se necessário

# 🔹 Identificação única do sensor (mude para criar vários sensores)
sensor_id = "Sensor01"

# 🔹 Função para ouvir alertas do servidor em paralelo
def ouvir_alertas():
    while True:
        try:
            alerta = cliente.recv(1024).decode()
            if alerta:
                print("[SERVIDOR]", alerta)  #  Mostra o alerta recebido do servidor
        except:
            break  # 🆕 Encerra a thread se houver erro (ex: desconexão)

# 🔹 Inicia a thread que vai ouvir alertas
threading.Thread(target=ouvir_alertas, daemon=True).start()  #  Executa em segundo plano

# 🔹 Loop que envia leituras de temperatura periodicamente
while True:
    temperatura = round(random.uniform(10, 40), 2)  #  Gera temperatura simulada
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  #  Data/hora atual

    # Monta a mensagem no formato ID;Temperatura;Timestamp
    mensagem = f"{sensor_id};{temperatura};{timestamp}"
    cliente.send(mensagem.encode())  #  Envia a leitura para o servidor
    print(f"[CLIENTE] Enviado -> {mensagem}")
    time.sleep(60)  # Espera 60 segundos (1 minuto) antes da próxima leitura
