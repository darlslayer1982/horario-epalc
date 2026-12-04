#!/usr/bin/env python3
"""Valida horario.json antes de publicar. Uso: python3 tools/validar.py horario.json

Formato: turmas[TURMA]["semanas"]["AAAA-MM-DD (segunda)"] = [ {dia, inicio, fim, disciplina, modulo?}, ... ]
"""
import json, sys, datetime as dt

HORAS = {("09:00","10:00"),("10:15","11:15"),("11:15","12:15"),("13:10","14:10"),("14:10","15:10"),("15:10","16:10")}
erros, avisos = [], []
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "horario.json", encoding="utf-8"))
disc = d.get("disciplinas", {})
feriados = d.get("feriados", {})
for k, v in disc.items():
    if not v.get("nome") or not v.get("abrev"): erros.append(f"disciplina {k}: falta nome/abrev")
    if not isinstance(v.get("cor"), int) or not 1 <= v["cor"] <= 10: erros.append(f"disciplina {k}: cor tem de ser 1..10")
try: dt.datetime.fromisoformat(d["atualizado"])
except Exception: erros.append("campo 'atualizado' inválido")
if not d.get("turmas"): erros.append("sem turmas")
for t, td in d.get("turmas", {}).items():
    if not td.get("semanas"): erros.append(f"{t}: sem semanas"); continue
    for semana, aulas in td["semanas"].items():
        seg = dt.date.fromisoformat(semana)
        if seg.weekday() != 0: erros.append(f"{t} {semana}: a chave da semana tem de ser uma segunda-feira")
        dias = {(seg + dt.timedelta(i)).isoformat() for i in range(5)}
        vistos, por_dia = set(), {}
        for a in aulas:
            tag = f"{t} {a.get('dia')} {a.get('inicio')}"
            if a.get("dia") not in dias: erros.append(f"{tag}: dia fora da semana {semana}")
            if (a.get("inicio"), a.get("fim")) not in HORAS: erros.append(f"{tag}: horas fora da grelha")
            if a.get("disciplina") not in disc: erros.append(f"{tag}: disciplina '{a.get('disciplina')}' não definida")
            if (a.get("dia"), a.get("inicio")) in vistos: erros.append(f"{tag}: aula repetida")
            vistos.add((a.get("dia"), a.get("inicio")))
            por_dia[a.get("dia")] = por_dia.get(a.get("dia"), 0) + 1
        uteis = [x for x in dias if x not in feriados]
        if len(aulas) < 3 * len(uteis): erros.append(f"{t} {semana}: só {len(aulas)} aulas")
        for dia in sorted(dias):
            if por_dia.get(dia, 0) == 0 and dia not in feriados: avisos.append(f"{t}: {dia} sem aulas e sem feriado registado")
if erros:
    print("ERROS:"); [print(" -", e) for e in erros]; sys.exit(1)
for a in avisos: print("AVISO:", a)
for t, td in d["turmas"].items():
    print(f"OK {t}: " + ", ".join(f"{s} ({len(a)} aulas)" for s, a in sorted(td["semanas"].items())))
