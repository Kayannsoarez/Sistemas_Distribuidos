from concurrent import futures
import time

import grpc

# Arquivos gerados a partir do termostato.proto
import termostato_pb2 as pb
import termostato_pb2_grpc as pb_grpc
from termostato import Termostato

# gRPC: o contrato fica no .proto, e o código do cliente e do servidor é gerado
# a partir dele. As mensagens vão em binário (Protocol Buffers) por HTTP/2.

PORT = 6102


class TermostatoServicer(pb_grpc.TermostatoServicer):

    def __init__(self):
        self.termostato = Termostato()

    def Ler(self, request, context):
        return pb.Leitura(**self.termostato.ler())

    def MudarAlvo(self, request, context):
        try:
            return pb.Leitura(**self.termostato.mudar_alvo(request.alvo))
        except ValueError as erro:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(erro))

    # Cada yield envia uma leitura, sem o cliente precisar pedir de novo
    def Acompanhar(self, request, context):
        for _ in range(request.quantidade):
            if not context.is_active():
                return  # o cliente saiu
            yield pb.Leitura(**self.termostato.ler())
            time.sleep(1)


def main():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    pb_grpc.add_TermostatoServicer_to_server(TermostatoServicer(), server)
    server.add_insecure_port(f'127.0.0.1:{PORT}')
    server.start()
    print(f'--- Servidor gRPC na porta {PORT} ---')
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)
        print('Servidor encerrado.')


if __name__ == '__main__':
    main()
