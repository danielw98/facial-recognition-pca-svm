# Prezentare verbala - comisie (zero context)

Target ~10 min. Audienta nu a vazut proiectul si nu vrem sa predam algebra liniara. Math apare in slide-uri, deci vorbim despre ea, dar mereu impreuna cu o intuitie pe care orice om o intelege. Scop: la finalul fiecarui slide comisia sa stie EXACT ce s-a intamplat acolo si DE CE, nu de ce e teorema lui Spectral demonstrabila.

Convenții:
- "click" = next_slide() — nu se citește, doar marchează unde apasăm.
- Italic pentru englezisme: *eigenfaces*, *kernel trick*, *support vectors*.
- Pauze marcate cu "..." — lăsăm animatia sa curga.

---

## s01 - Cover (25s)

> "Bună ziua. Astăzi vă arătăm cum un computer învață să recunoască fețe. Folosim **două instrumente clasice din algebra liniară** - diagonalizarea unei matrice si descompunerea în valori singulare - împachetate într-un sistem care, dându-i o fotografie, vă spune cine este în ea."
>
> "Sunt Daniel, alături de Dan și Victor; coordonator: doamna conferențiar Petrescu-Niță."

Tranziție (click): "Începem cu problema."

---

## s01b - Partea I: Problema (10s)

> "Partea întâi - problema. Vrem ca dintr-o fotografie să iasă o identitate. Atât."

Tranziție (click): "Concret, asta înseamnă..."

---

## s02 - Pipeline de preprocesare (50s)

> "O imagine color, oricât de frumoasă, are prea multă informație inutilă pentru noi. **Trei pași simpli**, înainte de orice matematică:"
>
> *[click prin stage-uri]*
>
> "Întâi **grayscale** - tonuri de gri. Identitatea unui om nu depinde de culoarea cămășii lui. Apoi reducem rezoluția la **50 pe 37 pixeli** - aproximativ atât e nevoie ca un om să tot recunoască fața; mai mult înseamnă doar zgomot. Aplicăm **CLAHE** - un algoritm de normalizare a contrastului - astfel încât o fotografie făcută la soare și una făcută în umbră să arate comparabil."
>
> "Și pasul cheie - **vectorizarea**. Citim pixelii rând cu rând și obținem un șir lung de 1850 de numere - fiindcă 50 ori 37 fac 1850. **De aici încolo, o față este un singur punct într-un spațiu cu 1850 de dimensiuni.** Tot restul prezentării e despre ce facem cu acel punct."

Tranziție: "Ideea asta - de a trata o față ca pe un punct - nu e nouă."

---

## s03 - Context istoric: Turk & Pentland 1991 (20s)

> "1991, la MIT Media Lab. Turk și Pentland publică *Eigenfaces for Recognition* - primul sistem de recunoaștere facială care funcționează aproape în timp real. Ideea lor genială: **nu comparăm pixel cu pixel; găsim câteva direcții importante de variație și comparăm doar coordonatele acolo**."
>
> "Noi păstrăm exact această idee, dar înlocuim clasificatorul lor cu unul modern - un SVM cu kernel RBF. Veți vedea în partea a treia ce înseamnă."

Tranziție (click - Partea II): "Cum găsim acele direcții importante?"

---

## s04 - Partea II: Reducerea dimensionalității (10s)

> "Partea a doua - PCA. Adică: găsim **un spațiu mult mai mic în care fețele rămân distincte**."

Tranziție: "Mai întâi - datele cu care lucrăm."

---

## s05 - Dataset LFW (25s)

> "**Labeled Faces in the Wild** - poze reale, din presă, ale unor personalități publice. Am filtrat la cei care au cel puțin 70 de imagini, ca să avem suficiente exemple per persoană. Rezultă **6 persoane, 1217 imagini** - în mare lideri politici din anii 2000."
>
> "În dreapta - 20 de fețe random, ca să vedeți cât de variabil e setul: iluminare diferită, unghiuri diferite, expresii diferite. Nu e laborator, e lumea reală."

Tranziție: "Primul pas matematic - centrăm datele."

---

## s06 - Fața medie + matricea de covarianță (35s)

> "Adunăm toate cele 1217 fețe și împărțim la 1217 - obținem **fața medie**, μ. O scădem din fiecare imagine; rămânem doar cu *cât diferă fiecare față de medie*."
>
> "Apoi construim **matricea de covarianță C**. Formula e $C = \frac{1}{n}\tilde{X}\tilde{X}^\top$, dar intuiția contează mai mult decât simbolurile: C codifică **cum variază pixelii împreună, peste tot setul**. Doi pixeli care se aprind/sting la fel se 'știu' între ei; doi pixeli independenți, nu."
>
> "C e simetrică, e pozitiv semi-definită, deci - punctul crucial - este **diagonalizabilă într-o bază ortonormată**. Asta înseamnă, în limbaj uman: putem alege niște direcții perpendiculare pe care C devine simplă de descris."

Tranziție: "Aici intră în scenă diagonalizarea."

---

## s07 - Diagonalizare: $C v = \lambda v$ (40s)

> "Aici e teorema fundamentală pe care o folosim. **Un vector propriu** al unei matrice este o direcție specială - când matricea acționează asupra ei, **doar o întinde sau o contractă**, fără să o rotească. Cât de mult o întinde se numește **valoare proprie**, λ."
>
> "Pe ecran - exact asta. Vectorul $v_1$ e direcția cea mai întinsă, cu λ = 3. Vectorul $v_2$ e perpendicular pe el, mai puțin întinsă, λ = 2."
>
> "Scrierea matriceală: **C = Q Λ Qᵀ**. Q are pe coloane direcțiile alese, Λ ne spune cât de mult e întinsă fiecare. **Asta e tot ce facem: identificăm direcțiile speciale ale lui C și le ordonăm după cât de importante sunt**."

Tranziție: "În practică nu calculăm chiar C-ul integral."

---

## s07b - În practică: SVD pe X tilda (25s)

> "Din motive de eficiență, **calculăm direct SVD-ul matricei centrate $\tilde{X}$** - descompunerea în valori singulare. Matematic e echivalent: vectorii proprii ai lui C apar exact ca vectorii din SVD, iar valorile proprii ies din valorile singulare la pătrat."
>
> "Practic, e **mai stabil numeric** - nu mai construim niciodată o matrice de un milion de elemente."

Tranziție: "Dar de ce alegem tocmai vectorii proprii ca direcții?"

---

## s08 - PCA via Lagrange (35s)

> "Aici e justificarea PCA în două propoziții. **Problema:** găsim direcția unitară $w$ pe care, dacă proiectăm datele, **varianța e maximă** - vrem să nu pierdem informație."
>
> "Cu metoda multiplicatorilor lui Lagrange (gradientul lagrangianului egal cu zero) **iese exact ecuația $Cw = \lambda w$**. Cu alte cuvinte: **direcția optimă ESTE chiar un vector propriu al lui C**, iar varianța păstrată e chiar valoarea proprie."
>
> "Concluzie practică: ordonăm valorile proprii descrescător, luăm primele câteva. Asta e PCA."

Tranziție: "Cum arată aceste direcții când le redesenăm ca imagini?"

---

## s09 - Eigenfaces + reconstrucție (50s)

> "Fiecare vector propriu trăiește în $\mathbb{R}^{1850}$, deci îl putem rearanja 50 pe 37 și **îl putem privi ca pe o imagine**. Aceste imagini se numesc *eigenfaces*. Le vedeți jos: par niște fețe fantomatice, fiindcă fiecare codifică un tipar de variație - umbre, conturul nasului, poziția gurii."
>
> *[click - animație k=1 → 150]*
>
> "În stânga - reconstrucția unei fețe folosind doar primele k *eigenfaces*. La k=1 vedem doar fața medie. La k=50 deja recunoaștem persoana. **La k=150 reconstrucția prinde aproximativ 95% din varianța datelor** - destul pentru clasificare."
>
> "Practic, în loc să lucrăm cu 1850 de dimensiuni, **lucrăm cu 150**. E **mai puțin de 10% din original** și pierdem 5%. Asta e reducerea de dimensionalitate."

Tranziție: "În spațiul redus, cum decidem cine e cine?"

---

## s10 - Partea III: Clasificarea cu SVM (10s)

> "Partea a treia - **SVM**, Support Vector Machine. Găsim **separatorul optim între identități** în spațiul de 150 de dimensiuni."

---

## s11 - SVM: maximizarea marginii (50s)

> "Aici lucrăm în 2D pentru intuiție - dar ideea se extinde fără modificare în 150 de dimensiuni."
>
> "Două clase: puncte 'plus unu' și puncte 'minus unu'. Vrem o linie care le separă - dar **nu orice linie**, ci aceea care **lasă cea mai mare bandă posibilă** între ele. Mai multă bandă = mai multă siguranță când vine un punct nou."
>
> *[click - banda crește simetric]*
>
> "Lățimea acestei benzi - **marginea** - este $\frac{2}{\|w\|}$. Maximizăm marginea, deci **minimizăm $\frac{1}{2}\|w\|^2$**, sub constrângerea ca fiecare punct să fie de partea lui."
>
> "Punctele care **opresc banda** - cele care ating exact marginea - se numesc *support vectors*. Doar ele determină separatorul. Restul punctelor ar putea dispărea fără ca nimic să se schimbe."

Tranziție: "Dar dacă datele nu sunt separabile cu o linie?"

---

## s12 - Kernel trick (65s) [3D paraboloid]

> "Cazul clasic: o clasă în interior, alta pe inel. **Nicio linie dreaptă** din plan nu le poate separa."
>
> *[click - camera se rotește, paraboloidul apare]*
>
> "Soluția - **kernel trick**. Ridicăm fiecare punct într-un spațiu de dimensiune mai mare. Concret, $\varphi(x) = (x_1, x_2, \|x\|^2)$ - adăugăm o a treia coordonată egală cu distanța la pătrat de la origine. Punctele din interior - cu distanță mică - rămân jos; cele de pe inel - cu distanță mare - urcă sus."
>
> *[click - punctele se ridică pe paraboloid]*
>
> "Acum, în 3D, **un plan orizontal** le separă perfect. Intersecția acestui plan cu paraboloidul este un cerc. **Proiectăm cercul înapoi în plan - obținem exact granița de decizie circulară** pe care căutam la început."
>
> *[click - punctele coboară]*
>
> "Trucul propriu-zis: noi **nu calculăm niciodată ridicarea $\varphi$**. Folosim direct produsul scalar dintre două puncte ridicate, prin formula $K(x, x') = \exp(-\gamma \|x - x'\|^2)$ - **RBF kernel**. E echivalent cu o ridicare într-un spațiu **infinit-dimensional**, dar costul rămâne O(1)."

Tranziție: "Acum lipim toate piesele."

---

## s13 - Pipeline complet (30s)

> "**Cinci pași**, de la fotografie la nume:"
>
> *[arată cardurile pe rând]*
>
> "Imagine brută. Grayscale plus CLAHE. PCA cu 150 de componente - aici trecem din 1850 în 150 de dimensiuni. SVM cu kernel RBF - șase clasificatori one-vs-rest, fiindcă avem șase persoane. Și la final: identitatea cu scor maxim."
>
> "Două transformări critice: $x \to z$ prin PCA, $z \to \hat{y}$ prin kernel RBF."

Tranziție: "Cum se comportă în practică?"

---

## s14 - Rezultate: 87.3% (25s)

> "**87.3% acuratețe pe setul de test** - 244 de imagini pe care modelul **nu le-a văzut niciodată** în antrenare."
>
> *[click]*
>
> "Detalii: F1-score 0.869 ponderat, ceea ce înseamnă că performanța nu vine doar de la clasa majoritară. Precizie 0.879 - când modelul zice *este X*, are dreptate în 88% din cazuri."

Tranziție: "Și unde greșește?"

---

## s15 - Matricea de confuzie (35s)

> "**Matricea de confuzie** arată exact unde se duc erorile. Pe diagonală - predicții corecte; în afara diagonalei - confuzii."
>
> "**Bush**: 103 din 106 corecte, 97% recall - clasa cel mai bine prinsă. Și e și cea mai numeroasă în set. La extrema cealaltă - **Sharon, 62% recall din doar 16 exemple**."
>
> "Important - **erorile alunecă spre clasa majoritară**. Modelul tinde să zică *Bush* când nu e sigur. Diagnostic clar: nu metoda eșuează, **avem dezechilibru de date**. Class weight balanced compensează parțial, dar nu poate fabrica exemple lipsă."

Tranziție: "Aceeași imagine, în tabel."

---

## s16 - Performanță per clasă (25s)

> "Tabelul confirmă: **precizia e uniformă**, între 81 și 100% peste toate clasele. **Recall-ul urmărește mărimea clasei** - 97% la Bush cu 106 imagini, 62% la Sharon cu 16."
>
> "Modelul nu e părtinitor; **datasetul este**."

Tranziție (Concluzie): "Și aici încheiem."

---

## s17 - Concluzie + aplicații (50s)

> "Tot ce am făcut astăzi - diagonalizare, multiplicatori Lagrange, vectori proprii, kernel - **nu sunt exerciții pentru examen.** Învățăm aceste lucruri cu un motiv."
>
> *[click]*
>
> "Algebra liniară le formalizează abstract; aplicațiile lor sunt peste tot."
>
> *[click x5, pe măsură ce apar rândurile]*
>
> "Procesarea imaginilor - **JPEG-ul însuși comprimă** folosind o descompunere de tip SVD prin DCT."
>
> "Recomandări - **Netflix și Spotify** descompun matrice utilizator-conținut prin SVD."
>
> "Motoare de căutare - **PageRank-ul Google** e literal *vectorul propriu* al unei matrice de tranziție Markov pe graful linkurilor."
>
> "Mecanică cuantică - ecuația Schrödinger $H\psi = E\psi$ e literal **o problemă de valori proprii**."
>
> "Vibrații - **modurile proprii** ale unei structuri (pod, clădire) sunt vectorii proprii ai matricei de rigiditate."
>
> *[pauză 2-3 sec, click final]*
>
> "Everything is maths, basically."
>
> "**Mulțumim pentru atenție.**"

Cheie: pauză înainte de "Mulțumim" - lăsați publicul să respire.

---

## s18 - Referințe (5s sau silent)

> "(opțional, dacă întreabă: 18 referințe, surse primare - Turk & Pentland, Vapnik pentru SVM, Bishop pentru ML, scikit-learn docs pentru implementare.)"

---

## Buget cumulat

| Slide | Sec | Cumulat |
|-------|-----|---------|
| s01   | 25  | 0:25 |
| s01b  | 10  | 0:35 |
| s02   | 50  | 1:25 |
| s03   | 20  | 1:45 |
| s04   | 10  | 1:55 |
| s05   | 25  | 2:20 |
| s06   | 35  | 2:55 |
| s07   | 40  | 3:35 |
| s07b  | 25  | 4:00 |
| s08   | 35  | 4:35 |
| s09   | 50  | 5:25 |
| s10   | 10  | 5:35 |
| s11   | 50  | 6:25 |
| s12   | 65  | 7:30 |
| s13   | 30  | 8:00 |
| s14   | 25  | 8:25 |
| s15   | 35  | 9:00 |
| s16   | 25  | 9:25 |
| s17   | 50  | 10:15 |
| s18   | 5   | 10:20 |

**Total ~10:20** (buffer de tranziții și pauze incluse).

---

## Sfaturi pentru livrare

- **Animatii cu impact** (lasati-le sa curga, vorbiti minimal peste): s09 (k → 150), s11 (banda creste), s12 (lift pe paraboloid + intersectie).
- **Cuvinte cheie cu pauza inainte**: "diagonalizare", "vectori proprii", "kernel trick", "87.3%". Pauza scurta inainte = greutate.
- **Termeni tehnici** (covarianta, varianta, kernel, hiperplan): folosim-i, dar mereu **insotiti de o reformulare in cuvinte simple imediat dupa**. Comisia e formata din ingineri si matematicieni: vor recunoaste termenul, dar reformularea le confirma ca stim ce zicem.
- **Tranzitii naturale**: fiecare slide se termina cu o intrebare care e raspunsul slide-ului urmator. Asta tine atentia.
- Daca depasim **9:30** dupa s15, sarim s16 (e redundant cu s15, doar in tabel).
- **Q&A pregatit pentru**: *De ce 150 componente?* (95% varianta), *De ce SVM peste alt clasificator?* (margine maxima + soft margin pe date zgomotoase), *Ce face whitening-ul?* (rescaleaza componentele PCA - critic pentru ca RBF sa funcționeze).
