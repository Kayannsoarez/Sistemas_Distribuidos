import grpc
from concurrent import futures

from arduino_serial import abrir_arduino

# Importando arquivos gerados
import smart_ventilador_pb2
import smart_ventilador_pb2_grpc


class VentiladorServicer(smart_ventilador_pb2_grpc.VentiladorServicer):

    def ligarVentilador(self, request, context):
        arduino.write(b'a')
        print("Ventilador Ligado")
        return smart_ventilador_pb2.VentiladorStatus(status=1)  # 1 representa ligado

    def desligarVentilador(self, request, context):
        arduino.write(b's')
        print("Ventilador Desligado")
        return smart_ventilador_pb2.VentiladorStatus(status=0)  # 0 representa desligado


arduino = abrir_arduino()

# Criando o servidor gRPC
server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
smart_ventilador_pb2_grpc.add_VentiladorServicer_to_server(VentiladorServicer(), server)

# Escutando a porta 50052
server.add_insecure_port('[::]:50052')
server.start()
print('Servidor do ventilador ouvindo na porta 50052.')

try:
    server.wait_for_termination()
except KeyboardInterrupt:
    server.stop(0)
