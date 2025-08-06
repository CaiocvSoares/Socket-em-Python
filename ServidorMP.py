import socket          # Para comunicação via rede
import threading       # Para lidar com múltiplos clientes ao mesmo tempo
import csv             # Para salvar os dados em arquivo CSV
import datetime        # Para registrar data/hora das leituras
import matplotlib.pyplot as plt  #  Para gerar gráfico das temperaturas
from collections import defaultdict  #  Para agrupar temperaturas por sensor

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

# 🔹 Função auxiliar para gerar gráfico e mostrar resumo
def gerar_resumo_e_grafico():
    dados = defaultdict(list)

    try:
        with open('log.csv', 'r') as arquivo:
            leitor = csv.reader(arquivo)
            for linha in leitor:
                if len(linha) != 3:
                    continue
                sensor_id, temperatura, _ = linha
                dados[sensor_id].append(float(temperatura))
    except FileNotFoundError:
        print("[INFO] Nenhum log encontrado ainda.")
        return

    print("\n📊 Temperatura média por sensor:")
    for sensor, temps in dados.items():
        media = sum(temps) / len(temps)
        print(f"- {sensor}: {media:.2f}°C")

    # 🔹 Gera gráfico simples
    sensores = list(dados.keys())
    medias = [sum(t) / len(t) for t in dados.values()]

    plt.figure(figsize=(8, 5))
    plt.bar(sensores, medias)
    plt.title("Temperatura Média por Sensor")
    plt.xlabel("Sensor")
    plt.ylabel("Temperatura Média (°C)")
    plt.tight_layout()
    plt.savefig("grafico_temperaturas.png")  #  Salva gráfico como imagem
    print("\n[INFO] Gráfico salvo como 'grafico_temperaturas.png'")

# 🔹 Cria o socket do servidor
servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind(('localhost', 5000))  # Roda no localhost na porta 5000
servidor.listen()
print("[SERVIDOR] Servidor de monitoramento iniciado...")

# 🔹 Thread que escuta clientes
def aceitar_clientes():
    while True:
        conn, addr = servidor.accept()  # Espera um cliente conectar
        thread = threading.Thread(target=handle_cliente, args=(conn, addr))
        thread.start()  # Inicia uma thread para lidar com o cliente

# 🔹 Inicia a thread principal de clientes
threading.Thread(target=aceitar_clientes, daemon=True).start()

# 🔹 Loop principal (pode ser usado para gerar resumo manual)
try:
    while True:
        comando = input("\nDigite 'resumo' para gerar relatório ou 'sair' para encerrar:\n> ").strip().lower()
        if comando == "resumo":
            gerar_resumo_e_grafico()
        elif comando == "sair":
            print("[SERVIDOR] Encerrando servidor.")
            break
except KeyboardInterrupt:
    print("\n[SERVIDOR] Encerrado via Ctrl+C.")
