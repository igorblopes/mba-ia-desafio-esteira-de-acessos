# Ambiente

- Branch: `main`.
- Commit-base: `04228dd`.
- Python: 3.12.15.
- Google ADK: 2.2.0, fixado em `uv.lock`.
- Persistência: SQLite da aplicação e `SqliteSessionService` do ADK.
- Simuladores Nimbus: não foram reiniciados durante a prova cross-process.
- `GOOGLE_API_KEY` não estava presente no ambiente do processo (`length=0`).

O `.env.example` local foi preservado fora das alterações desta etapa.
