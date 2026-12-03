# 21. Garantias e rastreabilidade

| Garantia | Componente/mecanismo | Invariante | Evidência futura | Passo |
|---|---|---|---|---|
| G1 | motor de política + plano imutável | cada acesso pertence ao snapshot da política | verificador, revisão sem LLM | 6/7 |
| G2 | pendência persistida + consumo transacional | sensível só após aprovação; não sensível antes da pendência | cenários 5–7, 409, restart | 6/7 |
| G3 | operation_id, locks, adapters e reconciliação | uma operação lógica por recurso | registro sem duplicados/estado | 7/8 |
| G4 | fan-out assíncrono + join | quatro ramos sobrepostos e todos concluídos | timestamps | 7 |
| G5 | descoberta ampla + remoção por alvo + confirmação | pessoa sem acessos; terceiros intactos | verificador e estados | 7/8 |

Rastreabilidade resumida: RF-001–005 → API/agente/MCP/N0–N4 (C-02–04); RF-006–013 → política/admissão/resiliência (C-02, 05–08); RF-014–016 → desligamento (C-09–10); RF-017–020 → API/persistência/auditoria (C-07, 11). RNF-001–016 são atendidos transversalmente por SQLite, adapters, auditoria e testes de timestamp. RT-001–016 são tratados em stack, segurança, estrutura e preservação do repositório.

Nenhuma garantia está comprovada: esta é a alocação arquitetural que deverá ser implementada e validada.

