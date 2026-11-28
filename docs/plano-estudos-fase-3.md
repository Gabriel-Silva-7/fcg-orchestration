# Plano de estudos da Fase 3 (blocos de 1–2h)

Baseado nos temas citados para a Fase 3 do projeto: API Gateway, NotificationsAPI serverless com IaC e
observabilidade, sobre .NET/Azure. **Os temas devem ser confirmados contra o enunciado oficial**, que ainda não
foi encontrado nos repositórios. Cada bloco termina com um exercício aplicado ao FCG, sem segredos e sem deploy.

| # | Bloco | Duração | Material | Exercício no FCG |
|---|---|---|---|---|
| 1 | Revisão do estado atual: eventos e contratos | 1h | `docs/architecture.md`, `purchase-contracts.md` | Desenhar o fluxo atual e marcar onde entram gateway, função e telemetria |
| 2 | API Gateway: conceitos e opções (YARP, Azure API Management) | 1,5h | Documentação oficial do YARP e do Azure API Management | Rascunhar rotas: `/users/*` → Users, `/catalog/*` → Catalog, rotas públicas vs. autenticadas |
| 3 | YARP na prática | 2h | Microsoft Learn: YARP getting started | Projeto `FCG.Gateway` local com YARP apontando para Users e Catalog no Compose; teste de roteamento |
| 4 | Autenticação no gateway | 1,5h | Doc JwtBearer; `identity-contracts.md` | Validar JWT RS256 (chave pública de Users) no gateway; teste 401/200 |
| 5 | Azure Functions (isolated worker, .NET) | 2h | Microsoft Learn: Azure Functions .NET isolated | Função HTTP "hello" local com Azure Functions Core Tools; testes unitários do handler |
| 6 | Notifications como função orientada a evento | 2h | Triggers de Service Bus/Queue; contratos de `UserCreatedEvent` e `PaymentProcessedEvent` | Extrair a regra de e-mail simulado para biblioteca testável; função recebe o mesmo payload |
| 7 | IaC: Bicep ou Terraform | 2h | Microsoft Learn: Bicep fundamentals | Escrever Bicep (Function App, Storage, App Insights) e validar com `what-if`/lint, sem aplicar |
| 8 | CI/CD com GitHub Actions | 1,5h | Doc GitHub Actions para .NET | Workflow de restore/build/test em um serviço (PR rascunho, sem publicar) |
| 9 | Observabilidade: logs estruturados e correlação | 1,5h | Doc OpenTelemetry .NET | Adicionar correlation id/traceparent ao gateway e a um serviço; log JSON |
| 10 | Métricas, tracing e Application Insights | 2h | Azure Monitor OpenTelemetry distro | Exportador configurável por variável de ambiente; painel/consulta KQL de exemplo no doc |
| 11 | Testes e health checks de ponta a ponta | 1h | `scripts/e2e.sh` | Estender o E2E para passar pelo gateway |
| 12 | Entrega: README, vídeo e relatório | 1h | `docs/release.md` | Checklist de entrega da Fase 3 |

Ordem sugerida: 1 → 2 → 3 → 4 em sequência (gateway), depois 5 → 6 → 7 (serverless/IaC), 8–10 (CI e
observabilidade) e 11–12 ao final. Blocos 8 e 9 podem ser feitos antes para destravar os PRs de qualidade.
