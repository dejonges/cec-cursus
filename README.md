# Chemical Engineering Computing – cursus

Cursus Chemical Engineering Computing – Process simulation with Aspen Plus (KU Leuven, Groep T). **De LaTeX in deze map is de enige bron**, voor het boek (PDF) én voor de website (Quarto). Opgezet zoals de cursus Fysicochemie.

De inhoud is op 30 november 2026 omgezet uit Notion (theorie en oplossingen van L1–L4, herhalingssessie, overzicht van de blocks en de pagina over toegang tot Aspen Plus). Vanaf nu wordt de LaTeX aangepast, niet meer Notion.

## Werken in Overleaf

- Eenmalig: **New Project → Import from GitHub → cec-cursus**.
- Je schrijft in Overleaf (`main.tex` + één `.tex` per les).
- **Menu → GitHub → Push to GitHub**: je wijzigingen gaan naar GitHub; de workflow maakt de PDF en de site opnieuw.
- **Menu → GitHub → Pull from GitHub**: haalt binnen wat Claude heeft bijgewerkt.
- De mappen `site/` en `.github/` heb je in Overleaf niet nodig; laat ze gewoon staan.

## Bestanden

| Bestand | Inhoud |
|---|---|
| `main.tex` | preamble, kaders, titelpagina, volgorde van de hoofdstukken |
| `Preface.tex` | voorwoord, leeswijzer, referenties |
| `Lesson1.tex` … `Lesson4.tex` | theorie per les; achteraan `\input{Solutions_Lx}` |
| `Solutions_L1.tex` … `Solutions_L4.tex` | oefeningen met hun oplossing |
| `Review.tex`, `Solutions_Review.tex` | herhalingssessie (hoofdstuk R) |
| `Blocks.tex`, `Access.tex` | bijlagen A en B |
| `Exam/` | examenvragen (los document, **niet** in het boek of op de site); apart compileren, met `\solutionsfalse` zonder modeloplossing |
| `Afbeeldingen/` | figuren: `.pdf` voor het boek, `.svg` (of `.png`) voor de site |

## Kaders

| Omgeving | Betekenis |
|---|---|
| `objectives` | "In this lesson" bovenaan elke les |
| `example}{titel (bron)` | uitgewerkt voorbeeld, genummerd per les (Example 1.1, ...) |
| `workedexample}{titel` | voorbeeld zonder nummer |
| `procedure}{titel` | stappenplan in Aspen Plus (blauw) |
| `tip` | belangrijk inzicht of praktische tip (geel) |
| `caution` | valkuil of aanname (rood, "Watch out") |
| `summary` | samenvatting achteraan de les |

## Oefeningen en oplossingen

```latex
\begin{exercise}[Titel]
Opgave ...
\end{exercise}
\begin{solution}
Resultaat en aanpak in Aspen Plus ...
\end{solution}
```

In het boek staan de oplossingen in een kader onder de oefening. Met `\solutionsfalse` in `main.tex` krijg je een boek zonder oplossingen. Op de site staat de oplossing dichtgeklapt onder de oefening. Figuren in de oplossingen krijgen automatisch de nummering S1.1, S1.2, ...

## Figuren

```latex
\begin{figure}[H]
\centering
\includegraphics[width=0.85\linewidth]{Afbeeldingen/figure-1-1}
\caption{...}
\label{fig:1.1}
\end{figure}
```

Zonder extensie: LaTeX neemt `figure-1-1.pdf` (of `.png`), de site `figure-1-1.svg` (of `.png`). Een figuur die nog niet bestaat geeft een kader "Figure in preparation". De Python-scripts waarmee de figuren getekend zijn, staan in de projectmap `cursusstructuur/figuren/`.

## Website en PDF

Bij elke wijziging op `main` maakt GitHub (`.github/workflows/publiceer.yml`) het boek (`main.pdf`), zet de hoofdstukken om naar Quarto (`site/tools/tex2qmd.py`) en bouwt de site. Site en PDF staan als downloadbaar artefact **cursus** bij elke run (tabblad Actions).

Online publiceren gebeurt op GitHub Pages (*Settings → Pages → Source*: **GitHub Actions**). Omdat de repository private is, vraagt dat GitHub Pro; de site zelf is wel publiek.

`site/tools/notion2tex.py` is het script van de eenmalige omzetting uit Notion (enkel ter info).
