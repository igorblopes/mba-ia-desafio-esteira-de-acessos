# Auditoria e serialização

EventoAuditoria possui pedido, horário, sequência, etapa, tipo e detalhe; sistema, operação, tentativa e resultado são opcionais conforme o evento. A sequência fornece ordenação estável quando horários empatam.

Os modelos Pydantic usam model_dump_json e model_validate_json, preservando enums, IDs, opcionais, decisões e ambiguidade. Nenhum objeto executável é serializado. Persistência definitiva e plugins permanecem fora do escopo.
