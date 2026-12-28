import random

import pika

FILA = 'tarefas'


def main():
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
    channel = connection.channel()
    channel.queue_declare(queue=FILA, durable=True)

    # Uma tarefa por vez: sem isso o RabbitMQ reparte tudo logo no começo,
    # e um trabalhador lento fica com tarefas paradas enquanto outro está livre
    channel.basic_qos(prefetch_count=1)
    print('Esperando tarefas (Ctrl+C para sair)')

    # inactivity_timeout: devolve vazio a cada 1 s para o Ctrl+C funcionar
    for method, properties, body in channel.consume(FILA, inactivity_timeout=1):
        if method is None:
            continue
        repetida = ' (devolvida por outro trabalhador)' if method.redelivered else ''
        print(f'Fazendo {body.decode("utf-8")}{repetida}')
        connection.sleep(random.uniform(1, 3))  # simula o trabalho

        # A tarefa só sai da fila depois do ack. Se este programa cair antes
        # disso, o RabbitMQ entrega a mesma tarefa a outro trabalhador.
        channel.basic_ack(method.delivery_tag)
        print('Pronto')


if __name__ == '__main__':
    try:
        main()
    except pika.exceptions.AMQPConnectionError:
        print('Sem conexão com o RabbitMQ.')
    except KeyboardInterrupt:
        print('Trabalhador encerrado.')
