"""Valida estruturalmente os templates de NetworkPolicy (sem cluster)."""
import re
import sys

import yaml

APPS = {"users", "catalog", "payments", "notifications"}


def main(path):
    text = re.sub(r"\$\{(\w+)\}", r"x-\1", open(path).read())
    docs = [d for d in yaml.safe_load_all(text) if d]
    errors = []
    names = set()
    for d in docs:
        if d.get("kind") != "NetworkPolicy" or d.get("apiVersion") != "networking.k8s.io/v1":
            errors.append("documento que não é NetworkPolicy v1")
            continue
        name = d["metadata"]["name"]
        names.add(name)
        spec = d["spec"]
        if spec.get("policyTypes") != ["Ingress"]:
            errors.append(name + ": só Ingress é esperado")
        for rule in spec.get("ingress", []):
            for port in rule.get("ports", []):
                if not isinstance(port["port"], int):
                    errors.append(name + ": porta deve ser numérica")
            if not rule.get("from"):
                errors.append(name + ": regra sem origem abre para todos")
    if "default-deny-ingress" not in names:
        errors.append("falta default-deny-ingress")
    for e in errors:
        print("ERRO:", e)
    print(len(docs), "policies;", "OK" if not errors else "FALHOU")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
