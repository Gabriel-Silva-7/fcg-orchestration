# Roteiro de demo da Fase 2 (5–8 min)

Pré-requisito: `docs/compose.md` (preparo e `docker compose up --build`) já executado; stack no ar.

| Tempo | O que mostrar | Como |
|---|---|---|
| 0:00–0:45 | Arquitetura: 4 serviços, PostgreSQL por serviço, RabbitMQ | `docs/architecture.md` |
| 0:45–1:30 | Stack saudável | `docker --context orbstack compose ps -a`; `/health/live` e `/health/ready` de cada app |
| 1:30–3:00 | Jornada: cadastro, compra aprovada (44,93) e rejeitada (600,00 acima de 500) | `scripts/e2e.sh --target compose --env-file .local/demo/demo.env --output .local/demo/e2e-first.json` |
| 3:00–4:00 | E-mail simulado de boas-vindas e de compra | `docker compose logs --no-color notifications` |
| 4:00–5:30 | Observabilidade: log JSON com `CorrelationId`/`TraceId` (PRs #3 dos 4 serviços, rascunho) | enviar `traceparent` ao Catalog e achar o mesmo `TraceId` no log |
| 5:30–6:30 | Qualidade: CI (restore locked, build, test) nos PRs #2 e #3 | aba Actions dos 4 repositórios |
| 6:30–8:00 | Próximos passos da Fase 3: gateway YARP, Notifications serverless com Bicep | `plano-api-gateway.md`, `plano-notifications-serverless.md` |

Observações: os PRs #3 de observabilidade ainda estão em rascunho; para mostrá-los ao vivo, usar o checkout da
branch `agentes/calouro/observabilidade` em cada serviço. Não mostrar o conteúdo de `.local/demo/demo.env`.
