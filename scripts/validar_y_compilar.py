"""Validador de esquema y compilador CLI para plantillas CRETA+R."""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANTILLAS_DIR = os.path.join(ROOT, "plantillas")
SCHEMA_PATH = os.path.join(ROOT, "schema", "agente.schema.json")
DIST_PATH = os.path.join(ROOT, "dist", "CRETA_R_Pack_Completo.txt")
BUILDER_PATH = os.path.join(ROOT, "builder.html")

SECTIONS_MD = [
    "[C - CONTEXTO]",
    "[R - ROL]",
    "[E - EJEMPLOS]",
    "[T - TAREA]",
    "[A - AJUSTAR LÍMITES]",
    "[+R - REFINAR]",
]


def load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def validate_agent_json(data, schema, filename):
    for key in schema["required"]:
        assert key in data, f"{filename}: falta el campo requerido '{key}'"
    if schema.get("additionalProperties") is False:
        extra = set(data.keys()) - set(schema["properties"].keys())
        assert not extra, f"{filename}: campos inesperados {sorted(extra)}"
    for key, rules in schema["properties"].items():
        val = data[key]
        t = rules.get("type")
        if t == "string":
            assert isinstance(val, str), f"{filename}: '{key}' debe ser string"
            if "minLength" in rules:
                assert len(val.strip()) >= rules["minLength"], f"{filename}: '{key}' muy corto"
            if "pattern" in rules:
                assert re.match(rules["pattern"], val), f"{filename}: '{key}' no cumple patrón {rules['pattern']}"
        elif t == "boolean":
            assert isinstance(val, bool), f"{filename}: '{key}' debe ser booleano"
        elif t == "array":
            assert isinstance(val, list) and len(val) >= rules.get("minItems", 0), f"{filename}: '{key}' inválido"


def compile_prompt_text(ag):
    return (
        f"=== {ag['titulo']} ({ag['slug']} v{ag['version']}) ===\n"
        f"[C - CONTEXTO]\n{ag['C']}\n\n"
        f"[R - ROL]\n{ag['R']}\n\n"
        f"[E - EJEMPLOS]\n{ag['E']}\n\n"
        f"[T - TAREA]\n{ag['T']}\n\n"
        f"[A - AJUSTAR LÍMITES]\n{ag['A']}\n\n"
        f"[+R - REFINAR]\n{ag['R_plus']}\n"
    )


def extract_builder_agents():
    with open(BUILDER_PATH, encoding="utf-8") as f:
        html = f.read()
    m = re.search(r"const AGENTS = (\[.*?\]);\s*\n", html, re.S)
    assert m is not None, "builder.html: no se encontró la declaración 'const AGENTS = [...];'"
    return json.loads(m.group(1)), html, m


def sync_builder(agents):
    _, html, m = extract_builder_agents()
    payload = json.dumps(agents, ensure_ascii=False)
    updated = html[: m.start()] + f"const AGENTS = {payload};\n" + html[m.end() :]
    with open(BUILDER_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(updated)


def validate_all(check_builder=True):
    schema = load_schema()
    json_files = sorted(glob.glob(os.path.join(PLANTILLAS_DIR, "*.json")))
    md_files = sorted(glob.glob(os.path.join(PLANTILLAS_DIR, "*.md")))
    json_stems = [os.path.splitext(os.path.basename(p))[0] for p in json_files]
    md_stems = [os.path.splitext(os.path.basename(p))[0] for p in md_files]
    assert json_stems == md_stems, f"Paridad .json/.md rota: {set(json_stems) ^ set(md_stems)}"
    assert len(json_files) >= 5, f"Se esperaban >= 5 plantillas, hay {len(json_files)}"

    agents = []
    for jp, mp in zip(json_files, md_files):
        bn = os.path.basename(jp)
        with open(jp, encoding="utf-8") as f:
            data = json.load(f)
        validate_agent_json(data, schema, bn)
        assert data["slug"] == os.path.splitext(bn)[0], f"{bn}: slug no coincide con el nombre de archivo"

        with open(mp, encoding="utf-8") as f:
            md_txt = f.read()
        for sec in SECTIONS_MD:
            assert sec in md_txt, f"{os.path.basename(mp)}: falta bloque {sec}"
        for letter_key in ["C", "R", "E", "T", "A", "R_plus"]:
            assert data[letter_key] in md_txt, f"{os.path.basename(mp)}: contenido desincronizado en {letter_key}"
        agents.append(data)

    if check_builder and os.path.exists(BUILDER_PATH):
        builder_agents, _, _ = extract_builder_agents()
        assert builder_agents == agents, "builder.html está desincronizado respecto a plantillas/*.json (ejecuta --sync-builder)"
    return agents


def main():
    parser = argparse.ArgumentParser(description="Valida y compila plantillas CRETA+R")
    parser.add_argument("--check", action="store_true", help="Valida esquema JSON, paridad Markdown y builder.html")
    parser.add_argument("--sync-builder", action="store_true", help="Actualiza const AGENTS en builder.html desde plantillas/*.json")
    parser.add_argument("--build-pack", action="store_true", help="Genera dist/CRETA_R_Pack_Completo.txt")
    parser.add_argument("--export", metavar="SLUG", help="Imprime el prompt limpio de un agente por slug")
    args = parser.parse_args()

    agents = validate_all(check_builder=not args.sync_builder)

    if args.sync_builder:
        sync_builder(agents)
        print(f"Sincronizado: {BUILDER_PATH} ({len(agents)} agentes)")

    if args.export:
        match = [a for a in agents if a["slug"] == args.export]
        if not match:
            print(f"ERROR: slug '{args.export}' no encontrado.", file=sys.stderr)
            return 1
        print(compile_prompt_text(match[0]))
        return 0

    if args.build_pack:
        os.makedirs(os.path.dirname(DIST_PATH), exist_ok=True)
        with open(DIST_PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write("PACK COMPLETO DE AGENTES CRETA+R — DIDACTICA CON VIVEZA CRIOLLA\n")
            f.write("Autor: Luis Alfredo Andia Valverde | https://andialuis.com\n\n")
            for ag in agents:
                f.write(compile_prompt_text(ag) + "\n" + ("-" * 72) + "\n\n")
        print(f"Compilado: {DIST_PATH} ({len(agents)} agentes)")

    print(f"OK: {len(agents)} agentes CRETA+R validados (JSON Schema + paridad Markdown + builder.html).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
