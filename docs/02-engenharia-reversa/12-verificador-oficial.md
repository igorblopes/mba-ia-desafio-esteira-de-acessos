# 12. Verificador oficial

Implementação: `nimbus/verificar.py`. O comando usa `argparse`, consulta `GET /admin/estado` via `httpx` e carrega política/diretório localmente para fins de verificação. A solução não deve importar ou reutilizar esse código.

## Argumentos

- `--pessoa`: obrigatório, e-mail.
- `--time`, `--cargo`, `--nivel`: obrigatórios juntos salvo `--desligado`; validados contra diretório.
- `--sem-sensiveis`: remove da expectativa recursos listados em `politica.sensiveis`.
- `--desligado`: expectativa vazia; incompatível com os três parâmetros de perfil e `--sem-sensiveis`.
- `--url`: opcional, padrão `NIMBUS_SISTEMAS_URL` ou `http://localhost:8100`.

`acessos_esperados` converte a política em tuplas `(sistema,recurso)`. `acessos_encontrados` transforma o consolidado em contagens; chat e nuvem preservam multiplicidade. O processo compara faltantes, sobrantes e duplicados.

## Códigos de saída

- 0: conforme, sem faltantes, extras ou duplicados.
- 1: divergência em qualquer uma dessas categorias.
- 2: argumentos inválidos ou sistemas indisponíveis.

O verificador comprova estado final e duplicidade consolidada, mas não comprova sozinho paralelismo, ausência de duplicidade transitória, uso de MCP, aprovação correta ou preservação temporal da trilha; essas garantias exigem registro, log, código e API da solução.

