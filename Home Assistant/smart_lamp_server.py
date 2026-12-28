import grpc
from concurrent import futures

from arduino_serial import abrir_arduino

# Importando arquivos gerados
import smart_lamp_pb2
import smart_lamp_pb2_grpc


class LampadaServicer(smart_lamp_pb2_grpc.LampadaServicer):

    def ligarLampada(self, request, context):
        arduino.write(b'n')
        print("Lampada Ligada")
        return smart_lamp_pb2.LampadaStatus(status=1)  # 1 representa ligada

    def desligarLampada(self, request, context):
        arduino.write(b'm')
        print("Lampada Desligada")
        return smart_lamp_pb2.LampadaStatus(status=0)  # 0 representa desligada


arduino = abrir_arduino()

# Criando o servidor gRPC
server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
smart_lamp_pb2_grpc.add_LampadaServicer_to_server(LampadaServicer(), server)

# Escutando a porta 50051
server.add_insecure_port('[::]:50051')
server.start()
print('Servidor da lâmpada ouvindo na porta 50051.')

try:
    server.wait_for_termination()
except KeyboardInterrupt:
    server.stop(0)
