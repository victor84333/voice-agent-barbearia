# Funções para cadastrar na Retell

Em todas: método **POST**, **Payload: args only** ligado e o header
`X-API-Key` com o mesmo valor do seu `.env`.

## consultar_horarios — URL: `https://SEU-TUNEL/horarios`
Descrição: Consulta os horários livres de um dia.
```json
{"type":"object","properties":{
 "servico":{"type":"string","enum":["corte","barba","corte_e_barba"]},
 "data":{"type":"string","description":"Data no formato AAAA-MM-DD"}},
 "required":["servico","data"]}
```

## criar_agendamento — URL: `https://SEU-TUNEL/agendar`
Descrição: Cria o agendamento. Use só depois da confirmação do cliente.
```json
{"type":"object","properties":{
 "servico":{"type":"string","enum":["corte","barba","corte_e_barba"]},
 "data":{"type":"string","description":"AAAA-MM-DD"},
 "hora":{"type":"string","description":"HH:MM, 24 horas"},
 "nome":{"type":"string","description":"Nome do cliente"},
 "telefone":{"type":"string","description":"Telefone com DDD, só números"}},
 "required":["servico","data","hora","nome","telefone"]}
```

## cancelar_agendamento — URL: `https://SEU-TUNEL/cancelar`
Descrição: Cancela um agendamento após a confirmação do cliente.
```json
{"type":"object","properties":{
 "codigo":{"type":"string","description":"Código de 6 dígitos"},
 "telefone":{"type":"string","description":"Telefone com DDD"}},
 "required":["codigo","telefone"]}
```
