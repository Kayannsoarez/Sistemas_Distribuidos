from flask import Flask, jsonify, request

from termostato import Termostato

# API REST: em vez de funções, existem recursos com um endereço, e o verbo do
# HTTP diz o que fazer: GET lê, POST cria, PUT altera e DELETE apaga.
# O código de status diz o que aconteceu: 200, 201, 400, 404...

PORT = 6103

app = Flask(__name__)
app.json.ensure_ascii = False  # mantém os acentos no JSON
termostatos = {'sala': Termostato()}


@app.get('/termostatos')
def listar():
    return jsonify({nome: t.ler() for nome, t in list(termostatos.items())})


@app.post('/termostatos')
def criar():
    dados = request.get_json(silent=True)
    nome = dados.get('nome') if isinstance(dados, dict) else None
    if not isinstance(nome, str) or not nome:
        return jsonify(erro='informe o nome'), 400
    if nome in termostatos:
        return jsonify(erro='já existe'), 409
    termostatos[nome] = Termostato()
    return jsonify(termostatos[nome].ler()), 201


@app.get('/termostatos/<nome>')
def ler(nome):
    if nome not in termostatos:
        return jsonify(erro='não encontrado'), 404
    return jsonify(termostatos[nome].ler())


@app.put('/termostatos/<nome>/alvo')
def mudar_alvo(nome):
    if nome not in termostatos:
        return jsonify(erro='não encontrado'), 404
    dados = request.get_json(silent=True)
    try:
        return jsonify(termostatos[nome].mudar_alvo(dados.get('alvo') if isinstance(dados, dict) else None))
    except ValueError as erro:
        return jsonify(erro=str(erro)), 400


@app.delete('/termostatos/<nome>')
def apagar(nome):
    if termostatos.pop(nome, None) is None:
        return jsonify(erro='não encontrado'), 404
    return '', 204


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=PORT)
