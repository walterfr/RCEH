#!/usr/bin/env python3
"""Gera automaticamente _includes/nuvem-tags.html (estilo discreto, paleta Traçado)."""

from __future__ import annotations

import html
import re
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_EDICOES = RAIZ / "edicoes"
SAIDA_HTML = RAIZ / "_includes" / "nuvem-tags.html"

MIN_ARTIGOS = 3

TAGS_ESCOPO = [
    ("História do Ceará", 3),
    ("Nordeste", 2),
    ("Brasil e América", 1),
    ("História Urbana", 2),
    ("Espacialidades", 2),
    ("Historiografia", 3),
    ("Teoria da História", 2),
    ("História Oral", 2),
    ("Memória", 3),
    ("Patrimônio", 2),
    ("Ensino de História", 2),
    ("Humanidades Digitais", 1),
    ("Tempo Presente", 1),
    ("História Pública", 2),
]

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.S)


def extrair_frontmatter(texto: str) -> str:
    m = FRONTMATTER_RE.match(texto)
    return m.group(1) if m else ""


def eh_rascunho(fm: str) -> bool:
    return bool(re.search(r"(?m)^draft:\s*true\b", fm, re.I))


def extrair_lista_yaml(fm: str, chave: str) -> list[str]:
    m_inline = re.search(rf"(?m)^{chave}:\s*\[(.*?)\]\s*$", fm)
    if m_inline:
        itens = [i.strip().strip("\"'") for i in m_inline.group(1).split(",")]
        return [i for i in itens if i]

    m_bloco = re.search(rf"(?m)^{chave}:\s*\n((?:[ \t]+-[ \t]+.+\n?)+)", fm)
    if m_bloco:
        itens = []
        for linha in m_bloco.group(1).splitlines():
            item = re.sub(r"^[ \t]+-[ \t]+", "", linha).strip().strip("\"'")
            if item:
                itens.append(item)
        return itens

    return []


def coletar_tags_reais() -> tuple[list[tuple[str, int]], int]:
    contagem: Counter[str] = Counter()
    grafia: dict[str, str] = {}
    artigos_com_tags = 0

    if not DIR_EDICOES.exists():
        return [], 0

    for arq in sorted(DIR_EDICOES.rglob("*.qmd")):
        if arq.name.lower() == "index.qmd" or arq.name.lower().startswith("editorial"):
            continue
        conteudo = arq.read_text(encoding="utf-8", errors="replace")
        fm = extrair_frontmatter(conteudo)
        if not fm or eh_rascunho(fm):
            continue

        tags = extrair_lista_yaml(fm, "keywords") or extrair_lista_yaml(fm, "categories")
        if not tags:
            continue

        artigos_com_tags += 1
        vistas: set[str] = set()
        for t in tags:
            chave = t.casefold().strip()
            if not chave or chave in vistas:
                continue
            vistas.add(chave)
            contagem[chave] += 1
            grafia.setdefault(chave, t.strip())

    return [(grafia[k], v) for k, v in contagem.most_common(30)], artigos_com_tags


def classe_peso(freq: int, minimo: int, maximo: int) -> str:
    if maximo <= minimo:
        return "rceh-tag-md"
    razao = (freq - minimo) / (maximo - minimo)
    if razao >= 0.75:
        return "rceh-tag-lg"
    if razao >= 0.35:
        return "rceh-tag-md"
    return "rceh-tag-sm"


# Cores do kit Traçado com contraste AA sobre o papel (#F5F1E8):
# barro 5,8:1, nanquim 14,0:1, pedra 4,8:1. Distribuídas em rodízio,
# para que cada cor tenha a mesma quantidade de termos (diferença máxima de 1).
CORES = ["rceh-cor-barro", "rceh-cor-nanquim", "rceh-cor-pedra"]


def renderizar_html(tags: list[tuple[str, int]], modo_real: bool) -> str:
    freqs = [f for _, f in tags]
    min_f, max_f = min(freqs), max(freqs)
    titulo = "Palavras-chave" if modo_real else "Temas"

    itens_html = []
    for i, (termo, freq) in enumerate(tags):
        peso = classe_peso(freq, min_f, max_f)
        cor = CORES[i % len(CORES)]
        termo_esc = html.escape(termo)
        if modo_real:
            sufixo = "artigo" if freq == 1 else "artigos"
            dica = f' title="{freq} {sufixo}"'
            contagem_span = f'<span class="rceh-tag-count">{freq}</span>'
            href = "edicoes/v1-2026/"
        else:
            dica = ' title="Ver escopo da revista"'
            contagem_span = ""
            href = "sobre.html"
        itens_html.append(
            f'    <a class="rceh-tag {peso} {cor}" href="{href}"{dica}>{termo_esc}{contagem_span}</a>'
        )

    corpo_tags = "\n".join(itens_html)
    return f"""<section class="rceh-tags-box" aria-label="{titulo}">
  <p class="rceh-tags-titulo">{titulo}</p>
  <div class="rceh-tags-lista">
{corpo_tags}
  </div>
</section>
<style>
  .rceh-tags-box {{
    margin: 22px 0 18px 0;
    padding: 14px 0 4px 0;
    border-top: 1px solid #E3DACB;
    text-align: center;
  }}
  .rceh-tags-titulo {{
    margin: 0 0 10px 0;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #6E6A60;
  }}
  .rceh-tags-lista {{
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    align-items: center;
    gap: 5px 6px;
    max-width: 760px;
    margin: 0 auto;
  }}
  .rceh-tag {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 9px;
    border-radius: 999px;
    text-decoration: none;
    line-height: 1.35;
    border: 1px solid #E3DACB;
    background: transparent;
    color: #6E6A60;
    transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
  }}
  .rceh-tag-sm {{
    font-size: 0.76rem;
  }}
  .rceh-tag-md {{
    font-size: 0.80rem;
  }}
  .rceh-tag-lg {{
    font-size: 0.84rem;
    font-weight: 600;
  }}
  .rceh-cor-barro {{
    color: #9E3F24;
    border-color: #C9775A;
  }}
  .rceh-cor-nanquim {{
    color: #1E2421;
    border-color: #6E6A60;
  }}
  .rceh-cor-pedra {{
    color: #6E6A60;
    border-color: #E3DACB;
  }}
  .rceh-tag:hover, .rceh-tag:focus-visible {{
    background: #F5F1E8;
    color: #1E2421;
    border-color: #9E3F24;
  }}
  .rceh-tag-count {{
    font-size: 0.68rem;
    opacity: 0.7;
  }}
</style>
"""


def main() -> None:
    tags_reais, n_artigos = coletar_tags_reais()
    modo_real = n_artigos >= MIN_ARTIGOS and len(tags_reais) > 0
    tags = tags_reais if modo_real else TAGS_ESCOPO

    SAIDA_HTML.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_HTML.write_text(renderizar_html(tags, modo_real), encoding="utf-8")

    origem = f"{n_artigos} artigos publicados" if modo_real else f"escopo provisório ({n_artigos}/{MIN_ARTIGOS} artigos com tags)"
    print(f"OK: {SAIDA_HTML.relative_to(RAIZ)} atualizado ({len(tags)} tags, fonte: {origem}).")


if __name__ == "__main__":
    main()