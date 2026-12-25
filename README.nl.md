# De stelling over de autonomiegrens

[English](README.md) · [Français](README.fr.md) · **Nederlands** · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** · GEMTEX, ENSAIT, Université de Lille  
[Human-Centered Learning Mechanics](https://arxiv.org/abs/2605.22940) · [HCLM-software](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE)

Een zelfrijdende auto wacht bij een onoverzichtelijk kruispunt. Om de weg verderop te zien moet de auto misschien naar een kwetsbaardere positie rijden. Hoeveel verbetert dat zicht de beslissing en wie rekent het risico van die verplaatsing mee?

![Een gebouw ontneemt het zicht op kruisend verkeer. In de tweede simulatie neemt het zicht na verplaatsing toe van 10 tot 39 meter.](figures/sight.png)

*Een van vier gesimuleerde zichtlijnen. Bruin geeft het eerste zicht aan, groen het tweede. De afstanden gelden alleen voor dit meetkundige voorbeeld.*

## Waarom dit voor AI van belang is

Een agent die zelf kiest wat hij waarneemt, kan de verdeling van zijn waarnemingen veranderen. Een waarnemingsmodel dat goed is gekalibreerd op een representatieve testset kan de fout op gevallen die een tweede meting krijgen toch verkeerd inschatten. Dit geldt voor zelfrijdende voertuigen, inspectierobots en leersystemen die zelf experimenten kiezen.

Leg bij een systeem dat metingen kan aanvragen vast wanneer het handelt, extra informatie vraagt of wacht. Tel de kosten van de meting ook mee als de agent daarna afziet van de actie. Een logboek met alleen voltooide manoeuvres verliest deze informatie.

Een model dat waarnemingen van verschillende hoeken samenvoegt, schat de kosten voor beide gesimuleerde kruispunten op 0.0500. De gekozen waarnemingen kosten in werkelijkheid 0.00951 en 0.12554. De schatting is een factor 5.26 te hoog of een factor 2.51 te laag. De eenheid is de kostprijs van één onterechte beslissing om te handelen. In dit statische model komen geen botsingen voor.

## Wat garandeert een grens aan de gemiddelde fout?

Neem een eindige verzameling eerste signalen. Zonder conflict is de kans op een gunstig antwoord in elke groep ten minste a. Voor een onterecht vrijsignaal kennen we alleen bovengrens u voor de gemiddelde kans. De vectoren d en j geven per eerste signaal de kansen om meteen te handelen of een extra meting te doen. P en Q zijn de verdelingen in beide toestanden. Het volgende lineaire programma geeft het optimum in het slechtste geval.

    maximaliseer P·d + a P·j
    onder        Q·d + k Q·j + u max(j) ≤ eta
                 P·j ≤ b0, Q·j ≤ b1
                 d ≥ 0, j ≥ 0, d + j ≤ 1

De maximumterm kan de kosten van een specifiek beleid overschatten. Het optimum blijft exact doordat de regelaar de aanvraagkansen kan begrenzen en het overschot kan vervangen door gerandomiseerde directe beslissingen. Randomisatie moet zijn toegestaan en de waarneming mag de doeltoestand niet veranderen. De [onafhankelijke controle](robust.py) doorloopt de hoekpunten van het kanaal in kleine voorbeelden en laat na de meting alle keuzes open. Bij 104 problemen bleef het grootste verschil tussen beide optima onder 3 × 10⁻¹⁴.

## Afhankelijkheid tussen de waarnemingen

Houd het geschatte beleid vast. Evalueer het op de oorspronkelijke paren en daarna met de tweede meting gepermuteerd binnen elke toestand. Het product van beide empirische marginale verdelingen levert het exacte gemiddelde over alle permutaties.

![Kosten voor gepaarde chemische profielen en afbeeldingen van handgeschreven cijfers bij twee meetlimieten.](figures/observations.png)

Bij een kostenlimiet van 0.05 kost de gepoolde regel voor chemische profielen 0.0509 na permutatie en 0.1066 op de waargenomen paren. Voor cijfers zijn de kosten 0.0491 en 0.0447. Cirkels geven gemiddelden weer en de staven het bereik over 20 herhaalde indelingen in vijf delen. De gegevens zijn gemeten. Volgorde, maskering en budgetten zijn experimentele keuzes. Geen van beide taken meet echte verkeersveiligheid.

## Industriële AI en de bevoegdheid om te inspecteren

| Systeem | Informatie die pas na een actie beschikbaar is | Te registreren |
| --- | --- | --- |
| Mobiele magazijnrobot | Zicht op een door een stelling afgeschermd gangpad | Elke betreding van de risicozone, ook bij afgebroken bewegingen |
| Robotinspectiecel | Zicht op een verborgen oppervlak na opnieuw vastpakken | Schade of uitlijnfouten tijdens de inspectie |
| Conditiebewaking | Trillingspatroon bij diagnostische belasting | Hoe vaak die belasting wordt toegepast op een machine met bestaande slijtage |

Dit zijn mogelijke toepassingen. De kruispuntproef simuleert het zicht op de weg. Gebruikers moeten bepalen welke toestand bescherming vraagt, welke acties zijn toegestaan en welke onafhankelijke referentiemetingen gelden. Waar fysieke veiligheid ervan afhangt, blijft een afzonderlijke harde bewegingsvergrendeling vereist.

## De autonomiegrens bij een binaire extra meting

R(s) is de grootste kans op handelen zonder conflict als de kans op handelen bij conflict hoogstens s is. De kansen op een gunstige tweede waarneming zonder en met conflict zijn a en c. Bij conflict geldt een toeslag k voor de meting. Bij meetruimte t in toestand 1 is de kansmassa van direct handelen op de relevante grens x = eta − (c + k)t.

    V = max over toegestane t van R(x) + a × min{ b0, R(x+t) − R(x) }

De formule geldt als a > c + k en de foutkansen van de tweede waarneming per toestand constant zijn. Bij a ≤ c + k is het optimum R(eta). Hangt de kwaliteit af van het eerste signaal, gebruik dan het conditionele lineaire programma in [frontier.py](frontier.py). De [kruispuntproef](intersection.py) laat het belang hiervan zien.

![Eerste ROC-curven en gebieden voor direct handelen, meten en wachten.](figures/prefix.png)

*De helling van de ROC-curve geeft de winst aan kansmassa zonder conflict per extra eenheid kansmassa met conflict. Een perfecte meting kan handelen in het middelste interval rechtvaardigen.*

## Sensoren kunnen twee keer van plaats wisselen

Beide instrumenten hebben een totalevariatieafstand van 0.40. Bij een limiet van 0.05 voor onterecht handelen en 0.50 voor meten zonder conflict presteert A bij een meting met ruis alleen beter dan B als de meetlimiet bij conflict tussen 19/128 en 19/72 ligt. Wie alleen 0.10 en 0.30 vergelijkt, mist dit interval.

![Twee wisselingen van voorkeursinstrument bij perfecte en onvolmaakte extra waarnemingen.](figures/crossings.png)

*Het gearceerde interval is gunstig voor A. Bij ruis zijn de kansen op een gunstig signaal 0.9 en 0.1.*

![Verschil in haalbare nuttige acties bij beide voorwaardelijke meetbudgetten in drie proeven.](figures/regions.png)

*Beide limieten variëren in elk paneel. De stippellijn markeert de vorige doorsnede. De toegestane blootstelling kan bepalen welk instrument de voorkeur krijgt.*

Toets bij [representatieleren](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE) modelupdates op de werkpunten waarvoor het systeem toestemming heeft. De [audit met labels](audit.py) vergelijkt empirische frequenties met gelijktijdige betrouwbaarheidsmarges. Bij kleine steekproeven kunnen die marges veel nuttige beslissingen kosten.

## Vergelijkingen met recent onderzoek

[Hua et al.](https://arxiv.org/abs/2507.15886) combineren bewakings- en interventiekosten. Bij één optionele controle volgt hun genormaliseerde populatievoorwaarde als beide conditionele limieten één zijn. Bij kosten van 0.02 en een totale limiet van 0.05 wint A (0.6375 tegen 0.5961). Met meetlimieten van 0.50 en 0.30 wint B (0.5552 tegen 0.5400).

[Rava en Gang](https://arxiv.org/abs/2610.04233) optimaliseren twee drempels voor de aannemelijkheidsverhouding met een onbeslist gebied. Als een test met ruis die gevallen afhandelt, bedragen de kosten bij selectieve fout r en onbesliste fractie j in de conflicttoestand (1−j)r + (c+k)j.

[Calibrate-Then-Delegate](https://arxiv.org/abs/2604.14251) inspireert een doorverwijsscore op basis van de kansverandering voor de juiste klasse. [Bingham](https://arxiv.org/abs/2610.21919) bestudeert informatiewinst en meetkosten. We beoordelen deze populatierangschikkingen en die op basis van onzekerheid in 200 gepaarde simulaties onder vier instellingen. Elke rangschikking krijgt de beste toegestane drempel, randomisatie op de grens en een optimale directe beslissing. De exacte oplossing met twee drempels gebruikt dezelfde verdelingen en kosten.

![Nuttige acties bij rangschikken op waarde of prijs, één vrij gekozen fractionele grens en het exacte optimum.](figures/comparison.png)

De stippellijn toont het gemiddelde zonder extra meting. Bij 5% conflicten en een symmetrisch kanaal verkleint centreren rond de prijs van direct handelen de gemiddelde afstand tot het optimum met 85.8%. Waarde, onzekerheid en informatie geven dezelfde volgorde. Eén fractioneel eindpunt levert 0.5920 op. Twee geven 0.6095, gelijk aan het onbeperkte lineaire programma. De [volledige tabel](comparison_summary.csv) vergelijkt beslissingen bij bekende verdelingen. Training en kalibratie van de aangehaalde modellen vallen hierbuiten.

## Audit van een geschat sensormodel

[Gezamenlijke kalibratie](joint_audit.py) combineert een gelijktijdige betrouwbaarheidsband voor scoredrempels met exacte binomiale grenzen voor een homogene binaire meting. Direct handelen blijft mogelijk. Met 10,000 scores en 1,000 kalibratiemetingen per toestand, kosteloos meten en een nominaal niveau van 95% overschreed de plug-inmethode een populatiegrens in 238 van 500 Gaussische audits. De gezamenlijke methode deed dit in nul van 500, met een gemiddelde kans op nuttig handelen van 0.5064. In 21 audits miste minstens één roosterinterval zijn populatiewaarde. Representatieve steekproeven en een juist gespecificeerd kanaal zijn vereist.

## Resultaten reproduceren

Voer dit hier uit in een beschrijfbare kopie met Python 3.12. Voor de figuren moet ook de bovenliggende map beschrijfbaar zijn.

    python -m pip install -r requirements.txt
    python verify.py
    python audit.py
    python intersection.py
    python figures.py
    python compare.py
    python robust.py
    python joint_audit.py
    python paired.py
    python observations.py
    python -m unittest -v

De scripts schrijven zes pdf’s in de bovenliggende map en zes png’s in figures/. Er zijn geen gegevensdownloads nodig. De twee empirische voorbeelden gebruiken scikit-learn. De overige simuleren gegevens. De latente labels liggen vast, de zichtlijnen zijn statisch en de meetfouten hypothetisch. Het model bepaalt niet of een voertuig op een echte weg mag bewegen. Budgetten en afstanden geven geen rijregels.

## Gegevensbronnen

- S. Aeberhard and M. Forina (1992), [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. Het script deelt het totale fenolgehalte in klassen in en past een drempel toe op flavonoïden in 178 profielen.
- E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. Het script splitst 1,797 cijferafbeeldingen in linker- en rechterhelften en traint classificatiemodellen voor even en oneven.
- Beide bronnen gebruiken [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). De repository bevat afgeleide samenvattingen en scikit-learn levert de waarnemingen.

## Code en resultaten

- robust.py lost het probleem met een gepoolde grens op, controleert alle hoekpunten en schrijft robust.csv.
- joint_audit.py schrijft joint_audit.csv voor beide tarieven en vier kalibratieopzetten.
- paired.py maakt paired.csv en digits.csv. observations.py tekent gemiddelden, bereiken en permutatiegemiddelden per toestand.

- compare.py maakt comparison_summary.csv en ranking.csv voor gepaarde proeven met zes uitkomsten. Samenvattingen en grafieken zijn meegeleverd. Gedetailleerde logboeken worden lokaal aangemaakt.
- frontier.py optimaliseert prefixen van aannemelijkheidsverhoudingen en bevat een afzonderlijk ijl HiGHS-model en een gevectoriseerde scalaire zoekmethode voor grafieken en continue proeven. solve levert de waarde en massa voor directe actie in toestand 1 en voor meting in toestand 1. lp geeft nuttige actie, meetmassa in toestand 0 en 1 en onterechte actie vóór de toeslag.
- verify.py maakt results.csv, gaussian.csv, comparison.csv en timing.csv opnieuw. Het vergelijkt 900 optima in drie families en controleert grensgevallen, singuliere verdelingen en beide omkeringen. De sensortabel bevat zeven budgetparen. Lokale tijden variëren. run.txt bevat de numerieke controles.
- audit.py maakt audit.csv en vergelijkt twee beleidsregels in 500 herhalingen per steekproefgrootte met dezelfde gelabelde gegevens en vooraf gekozen roosterpunten. Na de drempelkeuze toetst het de haalbaarheid met de bekende verdelingen. audit.txt bevat samenvattingen.
- intersection.py maakt intersection.csv en sight.pdf. De eerste waarneming heeft in beide opstellingen dezelfde verdeling. De tweede hangt van de hoek af, waardoor de gepoolde fout na selectie verkeerde kosten kan geven. I en II staan voor verschillende populaties en zeggen niets over de latente verkeerstoestand.
- figures.py maakt prefix.pdf, crossings.pdf en regions.pdf. De kleurenschaal stopt bij ±0.12. In comparison.csv betekenen 0, 1 en 2 een perfecte meting, een meting met ruis en een meting met ruis en toeslag. Een gunstig signaal geeft in alle scripts aan dat er geen conflict is.
