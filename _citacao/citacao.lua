-- RCEH · caixa "Como citar"
-- Entra sozinha em toda página que tenha `citation` com `container-title` no
-- cabeçalho YAML. Lê autoria, título, data, volume, páginas e DOI da própria
-- página; os formatos saem dos estilos CSL da pasta `estilos`. Põe também no
-- cabeçalho as etiquetas que o Google Acadêmico lê.

local ESTILOS = {
  { "abnt", "ABNT" }, { "acm", "ACM" }, { "acs", "ACS" }, { "ama", "AMA" },
  { "apa", "APA" }, { "chicago", "Chicago" }, { "harvard", "Harvard" },
  { "ieee", "IEEE" }, { "mla", "MLA" }, { "turabian", "Turabian" },
  -- Vancouver (NLM) usa a data em inglês abreviado, ano primeiro: 2026 Nov 22
  { "vancouver", "Vancouver", "en-US" },
}
local LOCAL_PADRAO = "Fortaleza"
local MESES = { "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec" }

local IDIOMAS = { pt = "brazilian", es = "spanish", en = "english", fr = "french" }

local texto = pandoc.utils.stringify
local pasta = pandoc.path.directory(PANDOC_SCRIPT_FILE)

local function tem(v) return v ~= nil and texto(v) ~= "" end
local function s(v) if tem(v) then return texto(v) end end

local function e_lista(v)
  return pandoc.utils.type(v) == "List"
end

local function autores(meta)
  local lista = {}
  local fonte = meta.authors or meta.author -- o Quarto move os dados completos para `authors`
  if fonte == nil then return lista end
  if not e_lista(fonte) then fonte = { fonte } end
  for _, a in ipairs(fonte) do
    local nome = a
    if pandoc.utils.type(a) == "table" then nome = a.name end
    if pandoc.utils.type(nome) == "table" and nome.family then
      lista[#lista + 1] = { given = s(nome.given), family = texto(nome.family) }
    else
      -- Sem given/family o último nome vira sobrenome, o que erra em nomes como "Souza Filho".
      local cheio = s(nome) or ""
      quarto.log.warning("Citação: informe given e family para o autor \"" .. cheio .. "\".")
      local dado, familia = cheio:match("^(.*)%s+(%S+)$")
      lista[#lista + 1] = { given = dado, family = familia or cheio }
    end
  end
  return lista
end

-- O Quarto copia `date` para citation.issued antes dos filtros.
local function data_iso(c)
  local v = c.issued
  if pandoc.utils.type(v) == "table" then v = v["iso-8601"] or v.raw end
  return (s(v) or ""):match("^(%d%d%d%d)%-(%d%d)%-(%d%d)")
end

local function sem_acento(t)
  local mapa = { ["á"]="a",["à"]="a",["â"]="a",["ã"]="a",["ä"]="a",["é"]="e",["ê"]="e",["è"]="e",["ë"]="e",
    ["í"]="i",["î"]="i",["ï"]="i",["ó"]="o",["ô"]="o",["õ"]="o",["ö"]="o",["ò"]="o",["ú"]="u",["û"]="u",["ü"]="u",["ç"]="c",["ñ"]="n" }
  t = pandoc.text.lower(t):gsub("[\195][\128-\191]", mapa)
  return (t:gsub("[^a-z0-9]", ""))
end

local function escapa_bib(t) return (t:gsub("[&%%$#_]", "\\%0")) end
local function escapa_html(t)
  return (t:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

local function gera_ris(d)
  local l = { "TY  - JOUR" }
  local function poe(tag, v) if v and v ~= "" then l[#l + 1] = tag .. "  - " .. v end end
  for _, a in ipairs(d.autores) do poe("AU", a.family .. (a.given and (", " .. a.given) or "")) end
  poe("TI", d.titulo); poe("T2", d.revista)
  poe("VL", d.volume); poe("IS", d.numero); poe("SP", d.pi); poe("EP", d.pf)
  poe("PY", d.ano); poe("DA", d.ano .. "/" .. d.mes .. "/" .. d.dia)
  poe("CY", d.lugar); poe("SN", d.issn); poe("DO", d.doi); poe("UR", d.url); poe("LA", d.lingua)
  for _, k in ipairs(d.palavras) do poe("KW", k) end
  poe("AB", d.resumo)
  l[#l + 1] = "ER  - "
  return table.concat(l, "\r\n") .. "\r\n"
end

local function gera_bib(d)
  local nomes = {}
  for _, a in ipairs(d.autores) do nomes[#nomes + 1] = escapa_bib(a.family .. (a.given and (", " .. a.given) or "")) end
  local chave = sem_acento(d.autores[1] and d.autores[1].family or "rceh") .. d.ano
  local l = { "@article{" .. chave .. "," }
  local function poe(campo, v, cru)
    if v and v ~= "" then l[#l + 1] = "  " .. campo .. " = {" .. (cru and v or escapa_bib(v)) .. "}," end
  end
  poe("author", table.concat(nomes, " and "), true)
  poe("title", d.titulo); poe("journal", d.revista)
  poe("volume", d.volume); poe("number", d.numero)
  if d.pi then poe("pages", d.pi .. (d.pf and ("--" .. d.pf) or "")) end
  poe("year", d.ano)
  l[#l + 1] = "  month = " .. MESES[tonumber(d.mes)] .. ","
  poe("address", d.lugar); poe("issn", d.issn)
  poe("doi", d.doi, true); poe("url", d.url, true)
  poe("language", d.lingua)
  -- sem langid, programas tratam o título como inglês e baixam as maiúsculas
  poe("langid", IDIOMAS[d.lingua:sub(1, 2)])
  poe("keywords", table.concat(d.palavras, ", ")); poe("abstract", d.resumo)
  l[#l + 1] = "}"
  return table.concat(l, "\n") .. "\n"
end

-- Etiquetas citation_* lidas pelo Google Acadêmico e pelo Zotero, nas regras de
-- https://scholar.google.com/intl/en/scholar/inclusion.html
local function etiquetas(d)
  local l = {}
  local function poe(nome, v)
    if v and v ~= "" then
      l[#l + 1] = '<meta name="citation_' .. nome .. '" content="' .. escapa_html(v) .. '">'
    end
  end
  poe("title", d.titulo)
  for _, a in ipairs(d.autores) do poe("author", a.family .. (a.given and (", " .. a.given) or "")) end
  poe("publication_date", d.ano .. "/" .. d.mes .. "/" .. d.dia)
  poe("journal_title", d.revista)
  poe("volume", d.volume); poe("issue", d.numero)
  poe("firstpage", d.pi); poe("lastpage", d.pf)
  poe("issn", d.issn); poe("doi", d.doi); poe("language", d.lingua)
  poe("keywords", table.concat(d.palavras, "; "))
  poe("abstract_html_url", d.url); poe("fulltext_html_url", d.url)
  -- O Google só aceita o PDF que está na mesma pasta da página; o do Zenodo fica de fora.
  local dir = d.url and d.url:match("^(.*/)")
  if d.pdf and dir and d.pdf:sub(1, #dir) == dir then poe("pdf_url", d.pdf) end
  return table.concat(l, "\n")
end

local function referencia(d, estilo, lang)
  local ref = {
    id = "x", type = "article-journal", title = d.titulo_md, author = d.autores,
    ["container-title"] = d.revista, volume = d.volume, issue = d.numero, page = d.paginas,
    issued = d.ano .. "-" .. d.mes .. "-" .. d.dia,
    DOI = d.doi, URL = d.url, ISSN = d.issn, language = d.lingua,
  }
  if estilo == "abnt" then ref["publisher-place"] = d.lugar end
  local doc = pandoc.Pandoc({}, pandoc.Meta({
    references = { ref }, lang = lang or "pt-BR", ["link-citations"] = false,
    csl = pandoc.path.join({ pasta, "estilos", estilo .. ".csl" }),
    nocite = pandoc.Inlines({ pandoc.Cite({}, { pandoc.Citation("x", "NormalCitation") }) }),
  }))
  doc = pandoc.utils.citeproc(doc)
  local inlines
  doc:walk({
    Div = function(div)
      if div.classes:includes("csl-entry") then
        inlines = pandoc.utils.blocks_to_inlines(div.content)
      end
    end,
  })
  -- o número da lista ([1], 1.) pertence à lista de quem cita
  inlines = inlines:walk({
    Span = function(sp)
      if sp.classes:includes("csl-left-margin") then return {} end
      if sp.classes:includes("csl-right-inline") then return sp.content end
    end,
  })
  local html = pandoc.write(pandoc.Pandoc({ pandoc.Plain(inlines) }), "html", { wrap_text = "none" })
  return (html:gsub("%s+$", ""))
end

local function grava(nome, conteudo)
  local rel = pandoc.path.make_relative(pandoc.path.directory(quarto.doc.input_file), quarto.project.directory)
  local destino = pandoc.path.join({ quarto.project.output_directory, rel })
  pandoc.system.make_directory(destino, true)
  local f = assert(io.open(pandoc.path.join({ destino, nome }), "wb"))
  f:write(conteudo)
  f:close()
end

function Pandoc(doc)
  local c = doc.meta.citation
  if not quarto.doc.is_format("html") or pandoc.utils.type(c) ~= "table" or not tem(c["container-title"]) then
    return nil
  end
  local ano, mes, dia = data_iso(c)
  if not ano then
    quarto.log.warning("Citação: a página precisa de `date` no formato AAAA-MM-DD; caixa \"Como citar\" não gerada.")
    return nil
  end

  local paginas = s(c.page)
  local pi, pf = s(c["page-first"]), s(c["page-last"])
  if paginas and not pi then
    pi = paginas:match("^%s*(%w+)")
    pf = paginas:match("[-–]+%s*(%w+)%s*$")
  elseif pi and not paginas then
    paginas = pi .. (pf and ("-" .. pf) or "")
  end
  local palavras = {}
  if e_lista(doc.meta.keywords) then
    for _, k in ipairs(doc.meta.keywords) do palavras[#palavras + 1] = texto(k) end
  end
  local titulo_md = pandoc.Inlines(doc.meta.title)
  if tem(doc.meta.subtitle) then
    titulo_md:extend({ pandoc.Str(":"), pandoc.Space() })
    titulo_md:extend(pandoc.Inlines(doc.meta.subtitle))
  end
  local lingua = s(doc.meta.lang) or "pt"
  if lingua == "pt" then lingua = "pt-BR" end

  local d = {
    autores = autores(doc.meta), titulo_md = titulo_md, titulo = texto(titulo_md),
    revista = texto(c["container-title"]), volume = s(c.volume), numero = s(c.issue),
    paginas = paginas, pi = pi, pf = pf, ano = ano, mes = mes, dia = dia,
    doi = s(c.doi), url = s(c.url), issn = s(c.issn),
    pdf = s(c["pdf-url"]),
    lugar = s(c["publisher-place"]) or LOCAL_PADRAO, lingua = lingua,
    palavras = palavras, resumo = s(doc.meta.abstract),
  }

  local base = pandoc.path.split_extension(pandoc.path.filename(quarto.doc.input_file))
  grava(base .. ".ris", gera_ris(d))
  grava(base .. ".bib", gera_bib(d))

  quarto.doc.include_text("in-header", etiquetas(d))

  local modelos, botoes, abnt = {}, {}, nil
  for i, e in ipairs(ESTILOS) do
    local ref = referencia(d, e[1], e[3])
    if e[1] == "abnt" then
      ref = ref:gsub("(p%. %w+)–(%w+)", "%1-%2") -- a ABNT usa hífen no intervalo de páginas
      ref = ref .. '<span class="rceh-citar-acesso" hidden></span>'
      abnt = ref
    end
    modelos[i] = '<template data-formato="' .. e[1] .. '">' .. ref .. "</template>"
    botoes[i] = '<li><button type="button" data-formato="' .. e[1] .. '" aria-pressed="'
      .. (i == 1 and "true" or "false") .. '">' .. e[2] .. "</button></li>"
  end

  local html = table.concat({
    '<div class="rceh-citar">',
    '<div class="rceh-citar-ref" aria-live="polite" aria-atomic="true">',
    '<p class="rceh-citar-nome">ABNT</p>',
    '<p class="rceh-citar-texto">' .. abnt .. "</p>",
    "</div>",
    table.concat(modelos, "\n"),
    '<details class="rceh-citar-formatos">',
    "<summary>Formatos de citação</summary>",
    '<ul class="rceh-citar-lista">' .. table.concat(botoes) .. "</ul>",
    '<p class="rceh-citar-baixar">Baixar citação</p>',
    '<ul class="rceh-citar-arquivos">',
    '<li><a href="' .. escapa_html(base) .. '.ris" download>Endnote/Zotero/Mendeley (RIS)</a></li>',
    '<li><a href="' .. escapa_html(base) .. '.bib" download>BibTeX</a></li>',
    "</ul>",
    "</details>",
    "</div>",
  }, "\n")

  quarto.doc.add_html_dependency({
    name = "rceh-citacao", version = "1.0.0",
    scripts = { { path = "citacao.js", afterBody = true } },
  })
  doc.blocks:insert(pandoc.Header(2, "Como citar", pandoc.Attr("como-citar")))
  doc.blocks:insert(pandoc.RawBlock("html", html))
  return doc
end
