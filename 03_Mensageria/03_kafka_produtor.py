import random
import sys
import time

from confluent_kafka import Producer

from kafka_topico import SERVIDOR, TOPICO, criar_topico

# Kafka: o tópico é um registro gravado em disco. Ler não apaga a mensagem,
# então vários programas leem o mesmo tópico, cada um no seu ritmo, e dá para
# voltar ao começo. No RabbitMQ a mensagem some depois de entregue.

SENSORES = ['sala', 'banheiro', 'garagem', 'cozinha', 'varanda', 'jardim']


def confirmar(erro, mensagem):
    if erro:
        print('Erro ao enviar:', erro)
    else:
        print(f'{mensagem.key().decode("utf-8")}: {mensagem.value().decode("utf-8")} '
              f'-> partição {mensagem.partition()}, posição {mensagem.offset()}')


def main():
    quantidade = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    if not criar_topico():
        return
    produtor = Producer({'bootstrap.servers': SERVIDOR})

    for i in range(quantidade):
        # A chave define a partição: as leituras do mesmo sensor caem sempre na
        # mesma, e dentro de uma partição a ordem é garantida
        sensor = SENSORES[i % len(SENSORES)]
        valor = f'{random.uniform(20, 32):.1f}'
        produtor.produce(TOPICO, key=sensor, value=valor, callback=confirmar)
        produtor.poll(0)  # chama o confirmar das que já foram gravadas
        time.sleep(0.2)
    produtor.flush(10)  # espera as que faltam


if __name__ == '__main__':
    try:
        main()
    except ValueError:
        print('Uso: python 03_kafka_produtor.py [quantidade]')
    except KeyboardInterrupt:
        print('Produtor encerrado.')
