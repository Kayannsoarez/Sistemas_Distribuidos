import random

import pika

# Publish/subscribe: cada assinante recebe a sua cópia da mensagem. Aqui a
# mensagem leva um tópico no formato <lugar>.<medida>, e o RabbitMQ entrega
# só a quem se interessou por ele.

EXCHANGE = 'casa'

LEITURAS = {
    'sala.temperatura': lambda: f'{random.uniform(22, 30):.1f} °C',
    'sala.luz': lambda: f'{random.randint(100, 800)} lux',
    'cozinha.temperatura': lambda: f'{random.uniform(24, 35):.1f} °C',
    'cozinha.fumaca': lambda: random.choice(['sem fumaça', 'FUMAÇA']),
}


def main():
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
    channel = connection.channel()
    channel.exchange_declare(exchange=EXCHANGE, exchange_type='topic')

    while True:
        for topico, ler in LEITURAS.items():
            valor = ler()
            # Se ninguém assina o tópico, a mensagem é descartada
            channel.basic_publish(exchange=EXCHANGE, routing_key=topico, body=valor.encode('utf-8'))
            print(f'{topico}: {valor}')
        connection.sleep(2)


if __name__ == '__main__':
    try:
        main()
    except pika.exceptions.AMQPConnectionError:
        print('Sem conexão com o RabbitMQ.')
    except KeyboardInterrupt:
        print('Publicador encerrado.')
