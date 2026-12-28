import grpc
from concurrent import futures
import threading

from arduino_serial import abrir_arduino

# Importando arquivos gerados
import smart_portao_pb2
import smart_portao_pb2_grpc


class PortaoServicer(smart_portao_pb2_grpc.PortaoServicer):

    def __init__(self):
        self.status = 0  # o portão deve começar fechado
        self.lock = threading.Lock()

    def abrirPortao(self, request, context):
        # O motor de passos gira sempre a partir de onde está: repetir o
        # comando forçaria o portão além do fim do curso
        with self.lock:
            if self.status != 1:
                arduino.write(b'z')
                self.status = 1
                print("Portão Aberto")
        return smart_portao_pb2.PortaoStatus(status=1)  # 1 representa aberto

    def fecharPortao(self, request, context):
        with self.lock:
            if self.status != 0:
                arduino.write(b'x')
                self.status = 0
                print("Portão Fechado")
        return smart_portao_pb2.PortaoStatus(status=0)  # 0 representa fechado


arduino = abrir_arduino()

# Criando o servidor gRPC
server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
smart_portao_pb2_grpc.add_PortaoServicer_to_server(PortaoServicer(), server)

# Escutando a porta 50053
server.add_insecure_port('[::]:50053')
server.start()
print('Servidor do portão ouvindo na porta 50053.')

try:
    server.wait_for_termination()
except KeyboardInterrupt:
    server.stop(0)
