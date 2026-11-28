# Revisão do sprint extra: k8s, Dockerfiles, health, contratos e OpenTelemetry

Revisão por leitura dos repositórios (nada foi executado: a VPS do agente não tem SDK .NET nem Docker).
Conclusão: os itens de k8s, Dockerfile, health e contratos **já estavam atendidos** na Fase 2; o que falta é
pequeno e listado ao final.

## Manifests k8s (`k8s/deployment.yaml` de catalog, users, payments, notifications)

Conferidos em catalog e notifications; users e payments têm a mesma contagem de probes/resources.

| Item | Estado |
|---|---|
| startup/liveness (`/health/live`) e readiness (`/health/ready`) | presentes |
| `resources` requests/limits (100m/128Mi → 500m/384Mi) | presentes |
| `runAsNonRoot`, UID 1654, `seccompProfile: RuntimeDefault`, `drop: [ALL]`, sem escalada | presentes |
| `automountServiceAccountToken: false` | presente |
| Rolling update `maxUnavailable: 0` | presente |
| Secrets por env | `secret.yaml` só tem placeholders `${...}`, renderizados pela orquestração; nenhum valor real |
| Chave pública JWT | montada de Secret, somente leitura (`defaultMode: 292`) |

Pontos de atenção (não alterados):

- `imagePullPolicy: Never` serve ao cluster Kind local; trocar por `IfNotPresent` ao usar registry (Fase 3).
- Falta `readOnlyRootFilesystem: true` (exigiria `emptyDir` em `/tmp`); melhoria opcional.
- Falta `PodDisruptionBudget`/`NetworkPolicy`; fora do escopo da Fase 2.
- Notifications não monta chave JWT (correto: não valida tokens).

## Dockerfiles

Catalog: multi-stage (sdk → aspnet), imagens fixadas por digest, `restore --locked-mode`, `UseAppHost=false`,
`USER app`, `HEALTHCHECK` via `--healthcheck`. Já atende "não-root e multi-stage enxuto". Os demais usam o mesmo
padrão de `k8s` (UID 1654); não foram lidos linha a linha nesta revisão.

## Health/readiness e smoke do compose

As quatro apps expõem `/health/live` e `/health/ready` (`docs/compose.md`, seção "Saúde"), com `HealthTests`
em cada repositório. O smoke do compose já existe: `scripts/e2e.sh --target compose --env-file
.local/demo/demo.env` (jornada completa) e `python3 -m unittest discover -s tests/compose -v`. Um smoke
mais curto (só health dos 4 hosts) seria redundante; não criei.

## Testes de contrato (OrderPlaced / PaymentProcessed)

Já existe `PurchaseContracts/PurchaseContractTests.cs` em catalog, payments e notifications, mais
`docs/purchase-contracts.md` e cópias dos contratos em `tests/rabbitmq/Probes/Contracts` (com `ORIGIN.json`).
Não adicionei testes novos para evitar duplicar o que existe sem poder compilar.

## OpenTelemetry (SDK + exporter)

Não feito. O restore usa `--locked-mode` e precisa de `packages.lock.json` regenerado com o SDK .NET
(`dotnet restore --force-evaluate`), o que não é possível na VPS. Caminho: rodar localmente no Mac, em cada
serviço, adicionar `OpenTelemetry.Extensions.Hosting`, `OpenTelemetry.Instrumentation.AspNetCore` e
`OpenTelemetry.Exporter.OpenTelemetryProtocol` em `Directory.Packages.props`, regenerar os lock files e
commitar; o CI valida. Exporter configurável por `OTEL_EXPORTER_OTLP_ENDPOINT`, desligado se vazio.
