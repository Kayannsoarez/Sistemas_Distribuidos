# Sistemas Distribuídos

Códigos em Python feitos para estudo da disciplina de Sistemas Distribuídos.

| Pasta | Conteúdo |
|---|---|
| [01_Sockets_P2P](01_Sockets_P2P) | UDP, TCP, broadcast, multicast e comunicação entre nós sem servidor |
| [05_Trabalhos](05_Trabalhos) | Calculadora UDP, chat TCP, ambiente inteligente e Home Assistant |

## 01 - Sockets e P2P

| Arquivo | O que mostra |
|---|---|
| `01_udp_servidor.py`, `01_udp_cliente.py` | O servidor perde 40% dos pacotes de propósito, e o cliente reenvia até 5 vezes |
| `02_tcp_servidor.py`, `02_tcp_cliente.py` | Uma thread para cada cliente, todos usando a mesma agenda |
| `03_broadcast_emissor.py`, `03_broadcast_receptor.py` | Um envio chega a todas as máquinas da rede local |
| `04_multicast_emissor.py`, `04_multicast_receptor.py` | Um envio chega só a quem entrou no grupo |
| `05_peer_discovery.py` | Os nós se encontram sozinhos e percebem quando um deles sai ou cai |
| `06_peer_connection.py` | Conversa direta entre os nós; quem conhece um nó acaba conectado a todos |

| Forma de envio | Quem recebe | Tem conexão? | Garante entrega e ordem? |
|---|---|---|---|
| UDP | um destino | não | não |
| TCP | um destino | sim | sim, enquanto a conexão durar |
| Broadcast | todos da rede local | não | não |
| Multicast | quem entrou no grupo | não | não |

Os quatro primeiros são executados em pares: um terminal para o servidor (ou receptor) e outro para o cliente (ou emissor). O receptor do multicast recebe os grupos que vai ouvir:

```
python 04_multicast_receptor.py clima
python 04_multicast_receptor.py clima esportes
```

No P2P todos os nós rodam o mesmo programa, um em cada terminal:

```
python 05_peer_discovery.py ana
python 05_peer_discovery.py bia
```

```
python 06_peer_connection.py ana 7001
python 06_peer_connection.py bia 7002 127.0.0.1:7001
python 06_peer_connection.py caio 7003 127.0.0.1:7002
```

No último exemplo, encerre a `ana` com Ctrl+C: `bia` e `caio` continuam conversando.

## 05 - Trabalhos

### Calculadora UDP

O cliente envia a conta e o servidor devolve o resultado. Cada mensagem é um JSON em um único pacote UDP.

| Mensagem | Formato |
|---|---|
| Request | `{"id": 1, "n1": "7.5", "n2": "2", "op": "/"}` |
| Response | `{"id": 1, "resultado": 3.75}` |
| Response com erro | `{"id": 1, "resultado": "Erro: divisão por zero"}` |

`op` pode ser `+`, `-`, `*` ou `/`. O `id` liga a resposta ao pedido: como o UDP não garante entrega nem ordem, uma resposta atrasada é ignorada.

```
python calculadora_servidor.py
python calculadora_cliente.py
```

### Chat TCP

O servidor recebe a mensagem de cada cliente e repassa para todos. Cada mensagem é um texto em UTF-8 terminado em `\n`, porque o TCP não separa uma mensagem da outra.

| Cliente envia | Servidor responde |
|---|---|
| (ao conectar) | `NICK`, pedindo o apelido |
| `<apelido>` | `CONECTADO`, `NICK_INVALIDO: ...` ou `LOTADO: ...` |
| `<texto>` | `<apelido>: <texto>` para todos |
| `/USUARIOS` | `Usuários conectados: ...` só para quem pediu |
| `/NICK <novo>` | `<antigo> mudou o apelido para <novo>` para todos, ou `ERRO: ...` |
| `/SAIR` | `<apelido> saiu do chat.` para os demais |

O comando `/ENTRAR` é digitado no cliente, que pede o IP, a porta (1819) e o apelido.

```
python chat_servidor.py
python chat_cliente.py
```

### Ambiente Inteligente

O Gateway encontra os equipamentos da rede e os controla pela linha de comando. Cada equipamento é um processo: lâmpada, ar-condicionado e sensor de temperatura.

1. Ao iniciar, o Gateway envia uma `Descoberta` ao grupo multicast `224.1.1.1:5007`.
2. Cada equipamento responde com uma `Identificacao`. Ele também se identifica ao ligar, para o caso de o Gateway já estar rodando.
3. O Gateway abre uma conexão TCP com o IP e a porta informados. Por ela passam os comandos e os status.

As mensagens estão em [smart_obj.proto](05_Trabalhos/Ambiente_Inteligente/smart_obj.proto):

| Mensagem | Sentido | Campos |
|---|---|---|
| `Descoberta` | Gateway → grupo (UDP) | nenhum |
| `Identificacao` | equipamento → grupo (UDP) | nome, tipo, IP, porta |
| `Comando` | Gateway → equipamento (TCP) | ação, valor |
| `Status` | equipamento → Gateway (TCP) | dados, se é resposta a um comando, erro |

No TCP, cada mensagem leva 4 bytes na frente com o seu tamanho. O sensor envia uma leitura a cada 5 segundos; os outros enviam o status a cada 10 segundos e sempre que recebem um comando.

```
pip install -r requirements.txt
python gateway.py
python smart_lamp.py
python smart_ar.py
python sensor_temperatura.py
```

Comandos do Gateway: `/LISTAR`, `/LIGAR <id>`, `/DESLIGAR <id>`, `/TEMPERATURA <id> <valor>`, `/DESCOBRIR` e `/SAIR`.

### Home Assistant

Os sensores publicam as leituras no RabbitMQ, o Home Assistant assina as filas e aciona os atuadores por gRPC. O usuário acompanha e controla tudo por uma página web.

| Sensor | Exchange no RabbitMQ | Intervalo | Atuador relacionado | Porta gRPC |
|---|---|---|---|---|
| Luminosidade | `luz_log` | 5 s | Lâmpada | 50051 |
| Temperatura | `temp_log` | 3 s | Ventilador | 50052 |
| Campainha | `camp_log` | 3 s | Portão | 50053 |

Os sensores são simulados e reagem aos atuadores: com a lâmpada acesa a luminosidade sobe, e com o ventilador ligado a temperatura cai aos poucos, de 26 °C até perto de 20 °C. Para isso, o Home Assistant publica o estado dos atuadores na exchange `atuador_log`. A campainha toca sozinha a cada 18 segundos, sem depender do portão.

| Comunicação | Formato |
|---|---|
| Sensor → Home Assistant | `SmartObject` (id, nome, tipo e dado), em [smart_obj.proto](05_Trabalhos/Home_Assistant/smart_obj.proto) |
| Home Assistant → sensores | o mesmo `SmartObject`, com o nome do atuador e o estado (0 ou 1) |
| Home Assistant → atuador | métodos como `ligarLampada()` e `desligarLampada()`, que recebem e devolvem um status (0 ou 1) |
| Página → Home Assistant | `GET /values` devolve um JSON com todos os valores; `POST /lampada`, `/ventilador` ou `/portao` com `0` ou `1` |

```
docker run --rm -p 5672:5672 rabbitmq:3-alpine
pip install -r requirements.txt
python home_assistant.py
python sensor_luz.py
python sensor_temperatura.py
python sensor_campainha.py
python smart_lamp_server.py
python smart_ventilador_server.py
python smart_portao_server.py
```

A página fica em `http://localhost:8080`. Os atuadores rodam simulados; para usar o Arduino, grave os códigos da pasta `arduino` e informe a porta serial, por exemplo `python smart_lamp_server.py /dev/ttyUSB0`.

## Como executar

É preciso ter Python 3.8 ou mais novo. Os comandos são executados dentro da pasta de cada exemplo ou trabalho, com um terminal para cada programa.

## Autor

Kayann Soares
