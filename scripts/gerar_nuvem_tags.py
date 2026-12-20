#!/usr/bin/env python3
"""Gera automaticamente _includes/nuvem-tags.html para a RCEH na paleta Traçado.

- Enquanto houver menos de MIN_ARTIGOS artigos com keywords/categories em edicoes/,
  exibe as linhas temáticas provisórias do escopo (linkando para sobre.html).
- Ao atingir MIN_ARTIGOS, troca automaticamente para as palavras-chave reais dos
  artigos publicados, com peso visual proporcional à frequência.

Sem dependências externas (apenas biblioteca padrão do Python 3).
"""

from __future__ import annotations

import html
import re
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_EDICOES = RAIZ / "edicoes"
SAIDA_HTML = RAIZ / "_includes" / "nuvem-tags.html"

MIN_ARTIGOS = 3

# Fallback provisório: 9 linhas temáticas oficiais da RCEH (sobre.qmd)
TAGS_ESCOPO = [
    ("História do Ceará e do Nordeste", 3),
    ("História do Brasil e América", 2),
    ("História Urbana e Espacialidades", 2),
    ("Historiografia e Teoria da História", 3),
    ("História Social, Cultural, Política e Econômica", 2),
    ("História Oral, Memória e Patrimônio Cultural", 3),
    ("Ensino de História e Humanidades Digitais", 2),
    ("História do Tempo Presente", 1),
    ("História Pública e Usos do Passado", 2),
]

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.S)


def extrair_frontmatter(texto: str) -> str:
    m = FRONTMATTER_RE.match(texto)
    return m.group(1) if m else ""


def eh_rascunho(fm: str) -> bool:
    return bool(re.search(r"(?m)^draft:\s*true\b", fm, re.I))


def extrair_lista_yaml(fm: str, chave: str) -> list[str]:
    # Formato inline: keywords: [a, b, "c"]
    m_inline = re.search(rf"(?m)^{chave}:\s*\[(.*?)\]\s*$", fm)
    if m_inline:
        bruto = m_inline.group(1)
        itens = [i.strip().strip("\"'") for i in bruto.split(",")]
        return [i for i in itens if i]

    # Formato em bloco:
    # keywords:
    #   - a
    #   - b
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
        if arq.name.lower() == "index.qmd":
            continue
        conteudo = arq.read_text(encoding="utf-8", errors="replace")
        fm = extrair_frontmatter(conteudo)
        if not fm or eh_rascunho(fm):
            continue

        tags = extrair_lista_yaml(fm, "keywords") or extrair_lista_yaml(fm, "categories")
        if not tags:
            continue

        artigos_com_tags += 1
        vistas_no_artigo: set[str] = set()
        for t in tags:
            chave = t.casefold().strip()
            if not chave or chave in vistas_no_artigo:
                continue
            vistas_no_artigo.add(chave)
            contagem[chave] += 1
            grafia.setdefault(chave, t.strip())

    resultado = [(grafia[k], v) for k, v in contagem.most_common(30)]
    return resultado, artigos_com_tags


def classe_peso(freq: int, minimo: int, maximo: int) -> str:
    if maximo <= minimo:
        return "rceh-tag-md"
    razao = (freq - minimo) / (maximo - minimo)
    if razao >= 0.75:
        return "rceh-tag-lg"
    if razao >= 0.35:
        return "rceh-tag-md"
    return "rceh-tag-sm"


def renderizar_html(tags: list[tuple[str, int]], modo_real: bool) -> str:
    freqs = [f for _, f in tags]
    min_f, max_f = min(freqs), max(freqs)
    titulo = "Palavras-chave" if modo_real else "Temas e Linhas do Escopo"
    sub = (
        ""
        if modo_real
        else '  <p class="rceh-tags-nota">Seleção provisória do escopo até a entrada dos primeiros artigos do Volume 1.</p>\n'
    )

    itens_html = []
    for termo, freq in tags:
        peso = classe_peso(freq, min_f, max_f)
        termo_esc = html.escape(termo)
        if modo_real:
            sufixo = "artigo" if freq == 1 else "artigos"
            dica = f' title="{freq} {sufixo}"'
            contagem_span = f'<span class="rceh-tag-count">{freq}</span>'
            href = "edicoes/"
        else:
            dica = ' title="Ver escopo da revista"'
            contagem_span = ""
            href = "sobre.html"
        itens_html.append(
            f'    <a class="rceh-tag {peso}" href="{href}"{dica}>{termo_esc}{contagem_span}</a>'
        )

    corpo_tags = "\n".join(itens_html)
    return f"""<section class="rceh-tags-box" aria-label="{titulo}">
  <p class="rceh-tags-titulo">{titulo}</p>
{sub}  <div class="rceh-tags-lista">
{corpo_tags}
  </div>
</section>
<style>
  .rceh-tags-box {{
    margin-top: 28px;
    padding: 18px 20px;
    background: #FFFDF8;
    border: 1px solid #E3DACB;
    border-radius: 10px;
    text-align: center;
  }}
  .rceh-tags-titulo {{
    margin: 0 0 8px 0;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: #6E6A60;
  }}
  .rceh-tags-nota {{
    margin: 0 0 12px 0;
    font-size: 0.82rem;
    color: #6E6A60;
  }}
  .rceh-tags-lista {{
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    align-items: center;
    gap: 8px 10px;
  }}
  .rceh-tag {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 999px;
    text-decoration: none;
    line-height: 1.25;
    border: 1px solid #E3DACB;
    transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
  }}
  .rceh-tag-sm {{
    font-size: 0.84rem;
    background: #F5F1E8;
    color: #1E2421;
  }}
  .rceh-tag-md {{
    font-size: 0.92rem;
    font-weight: 500;
    background: #F5F1E8;
    color: #1E2421;
    border-color: #C9775A;
  }}
  .rceh-tag-lg {{
    font-size: 1.0rem;
    font-weight: 600;
    background: #9E3F24;
    color: #FFFDF8;
    border-color: #9E3F24;
  }}
  .rceh-tag:hover, .rceh-tag:focus-visible {{
    background: #1E2421;
    color: #FFFDF8;
    border-color: #1E2421;
  }}
  .rceh-tag-count {{
    font-size: 0.74rem;
    opacity: 0.8;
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