import grpc

import termostato_pb2 as pb
import termostato_pb2_grpc as pb_grpc

PORT = 6102


def mostrar(titulo, leitura):
    print(f'{titulo:15} {leitura.temperatura:.2f} °C (alvo {leitura.alvo})')


def main():
    with grpc.insecure_channel(f'127.0.0.1:{PORT}') as canal:
        termostato = pb_grpc.TermostatoStub(canal)

        mostrar('Agora:', termostato.Ler(pb.Vazio(), timeout=5))
        mostrar('Alvo em 20:', termostato.MudarAlvo(pb.Alvo(alvo=20), timeout=5))

        # Streaming: uma única chamada, e as leituras vão chegando
        for leitura in termostato.Acompanhar(pb.Periodo(quantidade=4), timeout=10):
            mostrar('Acompanhando:', leitura)

        try:
            termostato.MudarAlvo(pb.Alvo(alvo=50), timeout=5)
        except grpc.RpcError as erro:
            if erro.code() != grpc.StatusCode.INVALID_ARGUMENT:
                raise
            print('Erro em MudarAlvo:', erro.details())


if __name__ == '__main__':
    try:
        main()
    except grpc.RpcError as erro:
        print('Falha na comunicação:', erro.code().name)
