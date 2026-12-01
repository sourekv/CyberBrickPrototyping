# Jak zadávat úpravy desky

Česky | [English](CHANGE_REQUESTS_EN.md)

Postup, se kterým stačí méně kol úprav.

1. **Konečný stav, ne první krok.** Napiš, co musí platit na konci: co musí zůstat plné (díry, okraj lůžka), co musí být volné (vývody pod deskou), kudy vedou kabely a co není potřeba.
2. **Co víš o součástkách.** Údaje, které nejsou v CAD modelech, například že konektory vypínače jsou nahoře nebo že baterie nepotřebuje kanál.
3. **Kresba do snímku.** Přidej míru nebo pevný bod („stěna až k díře vlevo nahoře“) a napiš, co se smí posunout a co je pevné.
4. **U opravy co je špatně a jak to má být**, ne jen „špatně“.
   U rohů napiš, jestli jde o roh díry (vyříznutého tvaru, „vnitřní roh“) nebo roh materiálu, který vystupuje („vnější roh“), a jaký poloměr („stejný jako vevnitř“).
5. **Víc nezávislých připomínek v jedné zprávě.** Pak stačí spustit Fusion jednou.
6. **Nejdřív náhled.** Obrázky v `previews/` (`pozice_sloupky.png`, `rozlozeni.png`, `zaobleni_luzek.png`, `luzko_baterie.png`) jsou hned; Fusion spustit až na tvar, který sedí.
7. **Snímek s rámečkem.** Zakroužkované místo a jedna věta („tyhle stěny vynechat“) stačí; napiš i důvod („nic nevede mimo ovladač“), podle něj se upraví i podobná místa jinde.
8. **Z Fusion poslat:**
   - řádek s verzí ze závěrečného okna,
   - snímek shora a jeden šikmý,
   - při chybě celý text chyby, hlavně poslední řádek.
9. **Ke každému snímku aspoň jedna věta.** „Tohle je špatně“, nebo „takhle to má být“. Snímek bez textu se dá vyložit obojím způsobem.
10. **Neurčité slovo spojit s plochou a cílem.** „Zarovnané“, „souvislé“, „průchozí“ znamená víc věcí. Ve Fusion vyber plochu nebo hranu (zbarví se modře), pošli snímek a napiš o kolik nebo kam: „modrou plošku o 1,6 mm výš“, „až k horní ploše desky“, „až k sousední stěně“.
11. **Celý cíl najednou.** Když se mění tvar ve více krocích, napiš na začátku všechno, co má platit, například: „kabel pod moduly, bloky souvislé až nahoru, všechny rohy 3 mm, žádné schody ani špičky“. Postupně přidávané požadavky mění předchozí a stejná místa se předělávají několikrát.

## Slovník

| Slovo | Význam |
|---|---|
| pozice | univerzální místo pro joystick, tlačítko, kolébku nebo vysílač |
| lůžko | mělká kapsa pro desku plošného spoje, baterii nebo vypínač |
| zkušební díly | samostatná tělesa `Zkusebni_dil_...` vedle desky, jedno na každou použitou součást, na zkoušku děr, vůlí a pásku |
| pásek | suchý zip přes baterii, otvory vedle lůžka a drážka zespodu |
| dutina | prostor pod deskou plošného spoje pro vývody |
| díra | místo pro šroub M2,5 v bloku s dírami |
| kanál | celá mezera mezi pozicemi vyříznutá pro kabely, nad mřížkou a pod ní kanál podél krajní řady |
| otevřená dutina | dutina pozice, která ústí nahoru nebo dolů přímo do kanálu |
| blok s dírami | plný materiál vlevo a vpravo od dutiny, nese desku plošného spoje a šrouby |
| vnitřní roh | roh vyříznutého tvaru (lůžka, kanálu), zaoblení BedRound |
| vnější roh | vystupující roh materiálu (bloku mezi kanály), zaoblení stejné jako vnitřní |
| slepý konec | kus kanálu, který nikam nevede (nic nevede mimo ovladač) |
| vypínač | napájení, XA007 |
| kolébka (přepínač) | třípolohový přepínač XA010 |

## Šablona

```
Cíl: (jak to má vypadat nakonec)
Musí platit: (min. stěna, co plné, co volné)
Součástky: (kde jsou konektory, kudy kabely)
Nepotřebuji: (co vynechat)
Smí se měnit: (co je pevné a co ne)
Podklad: (snímek s kresbou, odkaz na vzor, např. MalcTheOracle)
Kontrola: náhled / rovnou Fusion
```
