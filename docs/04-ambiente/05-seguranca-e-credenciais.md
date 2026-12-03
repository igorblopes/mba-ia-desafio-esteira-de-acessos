# 5. Segurança e credenciais

- GitHub API confirmou repositório público; nenhum segredo foi exibido.
- Não existe `.env` no checkout; `.env` e `.env.*` são ignorados, com exceção de `.env.example`.
- `GOOGLE_API_KEY` ficou vazio no exemplo e não aparece em código ou documentação.
- `var/`, logs, bancos locais, `.venv/` e caches são ignorados.
- A auditoria deve usar `git ls-files`, `git check-ignore` e busca sanitizada; não basta confiar no ignore para histórico antigo.

Para obter a chave, o desenvolvedor deve criar/consultar uma chave no Google AI Studio e preenchê-la somente no `.env` local. Se uma chave for descoberta no histórico, deve ser revogada/rotacionada antes de publicar; nenhuma reescrita histórica foi executada.

