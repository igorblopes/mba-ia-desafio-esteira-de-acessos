# Evidências sanitizadas

- `experimentos/resiliencia/validar_resiliencia.py`: chat `criado`, quatro tentativas, um registro; nuvem `ja_existente`, um POST, uma atribuição.
- Prova complementar de quatro escritas lentas: quatro sistemas iniciados em `11:40:15.899–11:40:15.900` e finalizados em `11:40:16.844`.
- `experimentos/adk/poc_07_paralelismo.py`: ramos com início sobreposto.
- `experimentos/adk/poc_08_juncao.py`: fan-in com dois ramos completos.
- `experimentos/adk/poc_16_falhas_retentativas.py`: três tentativas e sucesso.

Não foram versionados bancos, credenciais ou dumps completos do simulador. As falhas foram desativadas ao final da prova contra o serviço.
