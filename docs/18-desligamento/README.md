# Passo 18 — Desligamento e revogação completa

Status: **parcialmente concluído**.

Foi implementado o serviço determinístico de desligamento, o catálogo derivado
da política, a descoberta nos quatro sistemas, a revogação com o executor
resiliente, a reconciliação de remoções ambíguas e a verificação final de
ausência. Também foi criado o grafo ADK com quatro ramos e junção.

Os cenários oficiais de Marcos Vieira e Priscila Alencar foram executados contra
MCP e simuladores. A integração ao grafo principal da aplicação e os endpoints
oficiais permanecem para o Passo 19 e etapas seguintes.
