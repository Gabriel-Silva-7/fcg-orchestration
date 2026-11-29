# NetworkPolicy (rascunho, não aplicado pelo render)

`network-policies.yaml` define default-deny de ingress no namespace e libera só o necessário:

| Destino | Origem permitida | Porta |
|---|---|---|
| postgres | users, catalog, payments, notifications | 5432 |
| rabbitmq | users, catalog, payments, notifications | 5672 |
| rabbitmq | Job rabbitmq-bootstrap | 15672 |
| APIs | diagnostic (e `gateway`, futuro) | 8080 |

Decisões:

- Só ingress; sem egress, para não quebrar DNS nem saída.
- Users e Catalog não se chamam por HTTP (compartilham a chave pública JWT), por isso não há regra API→API.
- Não entrou em `render.py` porque os helpers conferem hashes dos templates e as provas `verify-*` foram feitas sem policy. Integrar exige nova rodada no Kind.
- O Kind padrão pode não aplicar NetworkPolicy; para testar de verdade use um CNI que aplique (ex.: kindnet recente ou Calico).

Validação local (sem cluster): `python3 -I scripts/kubernetes/check-policies.py k8s/policies/network-policies.yaml`.
