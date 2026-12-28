import sys

import pika

EXCHANGE = 'casa'


def main():
    # No padrão, * vale por uma palavra e # por qualquer quantidade
    padroes = sys.argv[1:]
    if not padroes:
        print('Uso: python 02_topicos_assinante.py "sala.*" | "*.temperatura" | "#"')
        return

    connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
    channel = connection.channel()
    channel.exchange_declare(exchange=EXCHANGE, exchange_type='topic')

    # Cada assinante tem a sua fila, apagada quando ele sai. Dividir a mesma
    # fila faria cada mensagem ir só para um deles, como na fila de tarefas.
    fila = channel.queue_declare(queue='', exclusive=True).method.queue
    for padrao in padroes:
        channel.queue_bind(exchange=EXCHANGE, queue=fila, routing_key=padrao)
    print('Assinando:', ', '.join(padroes))

    # inactivity_timeout: devolve vazio a cada 1 s para o Ctrl+C funcionar
    for method, properties, body in channel.consume(fila, auto_ack=True, inactivity_timeout=1):
        if method is not None:
            print(f'{method.routing_key}: {body.decode("utf-8")}')


if __name__ == '__main__':
    try:
        main()
    except pika.exceptions.AMQPConnectionError:
        print('Sem conexão com o RabbitMQ.')
    except KeyboardInterrupt:
        print('Assinante encerrado.')
