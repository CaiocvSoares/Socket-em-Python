import socket          # Para comunicação via rede
import threading       # Para lidar com múltiplos clientes ao mesmo tempo
import csv             # Para salvar os dados em arquivo CSV
import datetime        # Para registrar data/hora das leituras

# 🔹 Função que trata cada cliente conectado
def handle_cliente(conn, addr):
    print(f"[SERVIDOR] Conexão recebida de {addr}")
    while True:
        try:
            dados = conn.recv(1024).decode()  # Recebe até 1024 bytes e converte de bytes para string
            if not dados:                     # Se não recebeu nada, cliente desconectou
                break

            # Divide a mensagem em partes: ID, temperatura e timestamp
            sensor_id, temperatura, timestamp = dados.split(';')
            temperatura = float(temperatura)

            print(f"[DADOS] Sensor: {sensor_id} | Temp: {temperatura}°C | Hora: {timestamp}")

            # 🔹 Salva no arquivo CSV
            with open('log.csv', 'a', newline='') as arquivo:
                writer = csv.writer(arquivo)
                writer.writerow([sensor_id, temperatura, timestamp])

            # 🔹 Verifica se a temperatura está fora do intervalo aceitável
            if temperatura < 15 or temperatura > 35:
                alerta = f"ALERTA: {sensor_id} fora do padrão ({temperatura}°C)"
                conn.send(alerta.encode())  # Envia alerta para o cliente

        except Exception as e:
            print(f"[ERRO] {e}")
            break

    conn.close()
    print(f"[SERVIDOR] Conexão encerrada com {addr}")

# 🔹 Cria o socket do servidor
servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind(('localhost', 5000))  # Roda no localhost na porta 5000
servidor.listen()
print("[SERVIDOR] Servidor de monitoramento iniciado...")

# 🔹 Loop para aceitar vários clientes
while True:
    conn, addr = servidor.accept()  # Espera um cliente conectar
    thread = threading.Thread(target=handle_cliente, args=(conn, addr))
    thread.start()  # Inicia uma thread para lidar com o cliente
