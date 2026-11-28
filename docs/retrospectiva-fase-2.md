# Retrospectiva técnica da Fase 2 (insumo para a Fase 3)

Levantamento feito por leitura dos cinco repositórios em 2026-11-28 (orchestration `586b0d6`, notifications `6bb5509`,
users `6721a8f`, catalog `63a637e`, payments `b324446`). Nada foi executado: o ambiente do agente não tem SDK .NET.
O enunciado oficial da Fase 3 não está em nenhum repositório; o único enunciado referenciado é o da Fase 2
([requirements.md](requirements.md)).

## O que reaproveitar

- Quatro serviços independentes (Users, Catalog, Payments, Notifications), cada um com repo, solução, Dockerfile
  multi-stage com bases fixadas por digest, banco próprio e testes com Testcontainers (PostgreSQL/RabbitMQ reais).
- Mensageria MassTransit 8.5.11/RabbitMQ com outbox, deduplicação e contratos documentados (`purchase-contracts.md`,
  `identity-contracts.md`). `CorrelationId` já é propagado nas mensagens (UserId/OrderId).
- Health checks nos quatro serviços (`/health/live`, `/health/ready`, com `HealthTests`) e modo `--healthcheck`
  documentado em Notifications.
- Manifestos `k8s/` por serviço (Deployment, Service, ConfigMap, Secret) e agregação em `fcg-orchestration`
  (Kind, `deploy.py`, E2E `scripts/e2e.sh` em Compose e Kubernetes).
- Procedimentos de recuperação (`recovery.md`) e CLI `recover-notifications`.
- `NotificationsAPI` já isola a lógica de dispatcher/intenções do transporte: bom ponto de partida para um modelo
  orientado a eventos/serverless.

## Lacunas e dívidas

| # | Item | Evidência | Impacto na Fase 3 |
|---|---|---|---|
| 1 | Sem CI/CD: nenhum `.github/workflows` nos cinco repositórios | listagem dos repos | Fase 3 tipicamente pede pipeline; precisa de build + test + imagem |
| 2 | Sem API Gateway: clientes chamam Users e Catalog direto | `architecture.md` (Cliente → Users/Catalog) | Ponto único de entrada, roteamento e auth |
| 3 | Observabilidade só em logs de console; sem OpenTelemetry, métricas, tracing ou logs estruturados | `Directory.Packages.props` (sem OTel/Serilog); grep em `*.cs` | Requisito esperado de observabilidade |
| 4 | Health checks existem nos quatro serviços (Program.cs + HealthTests); falta métrica/tracing além deles | grep `MapHealthChecks`, `HealthTests.cs` | Reaproveitar como probes do gateway/Kubernetes |
| 5 | Notifications só escreve no console (e-mail simulado), acoplada a PostgreSQL/dispatcher próprio | README Notifications | Versão serverless exige canal de saída e estado diferentes |
| 6 | Sem IaC de nuvem: só Kind local | `k8s/`, `scripts/kubernetes` | Azure/IaC precisa ser criado do zero |
| 7 | Reprodução validada só em darwin-arm64/OrbStack | READMEs, "Limite de portabilidade" | Pipeline em Linux x64 pode quebrar bases/imagens arm64 |
| 8 | `SSH.NET` aparece nos `Directory.Packages.props`; uso não verificado (provável só em testes) | `Directory.Packages.props` | Verificar antes de manter/remover |
| 9 | Entrega da Fase 2 tem itens pendentes de ação humana (publicação, vídeo, relatório) | `release.md` | Não repetir: planejar entrega da Fase 3 com checklist |
| 10 | Falta de testes de contrato entre serviços no CI (só E2E manual no orchestration) | `scripts/e2e.sh` | Regressão ao introduzir gateway/serverless |

## Riscos para a Fase 3

- Mudar Notifications para serverless não pode quebrar o contrato de eventos já consumido (`UserCreatedEvent`,
  `PaymentProcessedEvent`); manter os contratos e testar com os mesmos payloads.
- Gateway com autenticação deve respeitar JWT RS256, 15 min e tolerância zero definidos em Users.
- Segredos: manifestos usam valores DEMO; Fase 3 não pode copiar isso para nuvem (usar secret store).

## Próximos passos sugeridos (sem segredos, sem deploy)

1. PR por repo com workflow de CI (restore `--locked-mode`, build, test) em arquivo novo, sem publicar imagens.
2. Adicionar logs estruturados e `traceparent`/correlation id nos quatro serviços (OpenTelemetry), exportador configurável.
3. Quando o enunciado chegar: mapa requisito → serviço/arquivo e plano de implementação.
