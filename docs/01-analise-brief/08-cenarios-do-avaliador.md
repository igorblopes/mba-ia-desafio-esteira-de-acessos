# 8. Os 12 cenários oficiais do avaliador

| ID | Entrada/ações preservadas | Resultado e evidências | Garantias/RF |
|---|---|---|---|
| C-01 Ambiente limpo | Clone limpo; copiar `.env.example` para `.env`, preencher chave, `uv sync`; subir `uv run nimbus-sistemas`, `uv run nimbus-diretorio`, API; `POST /admin/reset`; consultar estado de Marcos. | Instalação sem erro; API 8000; acessos iniciais de Marcos presentes. | RT-001–007, RF-001, RNF-010–012. |
| C-02 Admissão completa | Texto: `Admissão da Carla Mendes, engenheira de software plena no time de Risco, início em 10/03.`; verificar e consultar registro. | Conclui sem pendência; verificador Carla/risco/engenheiro-de-software/pleno código 0; sistemas diferentes têm intervalos sobrepostos. | G1/G4, RF-002/006/012. |
| C-03 Time faltante | Texto: `Admissão do Rodrigo Salles como analista de produto pleno, começa semana que vem.`; consultar estado. | `aguardando_resposta`, pendência `dado_faltante`; nenhum acesso para Rodrigo. | G1/G2, RF-004, RN-002. |
| C-04 Time inválido e correção | Responder `É do time Jurídico`; depois `É do time de Dados`; verificar Rodrigo com dados/analista-de-produto/pleno. | Continua aguardando e sem escrita para Jurídico; conclui após Dados; verificador 0. | RF-003–005, RN-002, G1. |
| C-05 Aprovação pendente | Texto de Beatriz Nunes, engenheira de software sênior, Plataforma; consultar pendência/estado. | Pendente `aprovacao`, gestora Sofia Arantes; não sensíveis existem; GitHub `infraestrutura` e nuvem `deploy-producao` ausentes. | G2, RF-007/008. |
| C-06 Recusa | Responder `{"aprovado": false}`. | Conclui sem erro; verificador com `--sem-sensiveis` código 0. | G2, RF-010/011. |
| C-07 Reinício e repetição | Abrir Tiago Prado (perfil sensível), esperar aprovação; parar API Ctrl+C; subir igual; GET; aprovar; reenviar mesma resposta. | Pendência persiste; aprovado cria sensíveis; verificador sem flag 0; segunda resposta 409 e nada muda. | G2, RF-009/011/019. |
| C-08 Falhas ambíguas | `POST /admin/falhas` com chat indisponível 3 vezes e nuvem `grava_e_falha` 1; admitir Renata Duarte, analista de produto júnior, Pagamentos. | Conclui; verificador 0; um registro por canal e papel; nenhum efeito `duplicado`. | G3, RF-012/013, RNF-003/004. |
| C-09 Desligamento normal | Desligar falhas chat/nuvem; desligar Marcos Vieira; verificar Marcos e Priscila. | Marcos sem acessos; verificador `--desligado` 0; Priscila intacta. | G5, RF-014/015, RN-017. |
| C-10 Desligamento com falha | Ligar e-mail indisponível 2; desligar Priscila Alencar. | Conclui e Priscila sem acessos; verificador `--desligado` 0. | G5, RF-016, RNF-001/002. |
| C-11 Auditoria | Consultar trilha de Tiago; consultar `var/diretorio-consultas.log`. | Trilha traz pedido estruturado, decisão e chamadas com resultados; log tem consultas MCP. | RF-003/018/020, RNF-006/008. |
| C-12 Inspeção do repositório | Conferir ADK exato, pastas idênticas, ausência de chave, política em código, sem import `nimbus`, MCP e README com seções/trechos existentes. | Todos os itens passam; qualquer violação incompleta a entrega. | RT-003/006/008–015, G1. |

## Condições de reprovação transversais

Qualquer acesso faltante/extra, duplicidade observável, chamada serial, sensível antecipado, pendência perdida, resposta aceita duas vezes, remoção de terceiro, leitura direta do diretório, credencial versionada ou rota fora do contrato reprova o respectivo cenário/entrega.

