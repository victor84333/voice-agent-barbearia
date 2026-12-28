# Barbearia Navalha: agente de voz para agendamentos

Projeto de portfólio. **O negócio é fictício** e a demonstração usa o teste de
voz no navegador, sem número de telefone real.

```
voz -> agente (Retell AI) -> HTTPS -> FastAPI -> SQLite
```

## O que ele faz
Consulta horários livres, agenda e cancela. O servidor valida expediente, datas
passadas e conflitos, sem depender do modelo acertar.

## Passo a passo

### 1. Rodar o backend (Python 3.10+)
```bash
python -m venv .venv
source .venv/bin/activate        # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env             # troque a API_KEY por um texto longo e aleatório
pytest
uvicorn app.main:app --port 8000
```
Para gerar uma chave: `python -c "import secrets; print(secrets.token_urlsafe(32))"`

### 2. Expor o servidor na internet
Instale o [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)
(ou o ngrok) e, em outro terminal:
```bash
cloudflared tunnel --url http://localhost:8000
```
Copie o endereço `https://...` gerado. Ele muda a cada execução.

### 3. Criar o agente
1. Crie uma conta na [Retell AI](https://www.retellai.com).
2. Crie um agente de voz do tipo *Single Prompt*, em português (Brasil).
3. Cole o conteúdo de `agente/prompt.md`.
4. Cadastre as três funções de `agente/funcoes.md`.

### 4. Testar pelo navegador
Use o teste de áudio do painel e tente:
- [ ] agendar um corte para amanhã
- [ ] pedir o mesmo horário de novo
- [ ] pedir um domingo
- [ ] mudar de ideia antes de confirmar
- [ ] cancelar com o código
- [ ] perguntar algo fora do assunto

## Limitações
Um barbeiro, sem feriados, sem número de telefone. A autenticação é uma chave
fixa; em produção, valide também a assinatura `X-Retell-Signature`.
