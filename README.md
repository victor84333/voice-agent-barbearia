# Agente de voz para barbearia

Um agente que atende por voz, consulta a agenda, marca e cancela horários. Fiz o projeto em torno da Barbearia Navalha, que é fictícia.

```
voz -> Retell AI -> túnel HTTPS -> FastAPI -> SQLite
```

A Retell cuida da conversa. As regras da agenda ficam no backend em Python, para não depender de o modelo acertar:

- funciona de terça a sábado, das 9h às 19h
- corte e barba levam 30 minutos; os dois juntos, 1 hora
- não aceita data passada nem dois clientes no mesmo horário
- só cancela com o código e o telefone do agendamento

## Como rodar

Precisa de Python 3.10+, uma conta na Retell AI e o cloudflared.

```bash
git clone https://github.com/SEU-USUARIO/agente-de-voz-barbearia.git
cd agente-de-voz-barbearia
python -m pip install -r requirements.txt
cp .env.example .env    # no Windows: copy .env.example .env
```

Troque a `API_KEY` no `.env` por uma senha longa e suba o servidor:

```bash
python -m uvicorn app.main:app --port 8000
```

Em outro terminal:

```bash
cloudflared tunnel --url http://localhost:8000
```

Na Retell, crie um Voice Agent com o texto de `agente/prompt.md` e cadastre as funções de `agente/funcoes.md`, usando o endereço do túnel. O teste pode ser feito pelo navegador, sem número de telefone.

## Testes

```bash
python -m pytest
```

## Estrutura

- `app/regras.py`: regras da agenda e banco
- `app/main.py`: rotas da API
- `tests/`: testes automatizados
- `agente/`: prompt e funções do agente

## Limitações

Considera um único barbeiro, não trata feriados e não está ligado a um número de telefone. A API é protegida por uma chave fixa, o que serve para demonstração, não para produção.
