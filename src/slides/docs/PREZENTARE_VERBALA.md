# Prezentare verbala - slide by slide

Target total: ~12 min. Speaker notes in romana, persoana 1 plural ("am", "folosim"). Fiecare slide are timpul aproximativ + ce spunem + tranzitia.

---

## s01 - Cover (25s)

> "Bună ziua. Vă prezentăm un proiect de recunoaștere facială, în care arătăm cum două instrumente clasice de algebră liniară - **diagonalizarea matricei de covarianță** și **descompunerea în valori singulare** - rezolvă în practică o problemă reală. Eu sunt Daniel, alături de Dan și Victor; coordonator este doamna conferențiar Petrescu-Niță. Sub-titlul spune totul: aplicații ale diagonalizării și ale SVD-ului."

Cheie: lansează cele două instrumente de algebră (le vom relua pe parcurs).
Tranziție (click): "Hai să începem cu problema."

---

## s01b - Partea I: Problema (15s)

> "Partea întâi: problema. Înainte de orice algebră, ce vrem matematic? Pornim de la o fotografie și vrem ca la final să avem o identitate."

Tranziție: "Concret, asta înseamnă..."

---

## s02 - Pipeline de preprocesare (60s)

> "O fotografie color o aducem la formatul minim de care avem nevoie. Întâi grayscale, pentru că pentru recunoaștere identitatea nu depinde de culoare. Apoi reducem rezoluția la 50 pe 37 - exact rezoluția standard din *Labeled Faces in the Wild*. Aplicăm **CLAHE** ca să normalizăm contrastul: imagini cu iluminare diferită devin comparabile."
>
> *[click prin stage-uri]*
>
> "Și pasul critic, ultimul - vectorizăm. Citim pixelii rând cu rând, în ordine row-major, și obținem un vector x în $\mathbb{R}^{1850}$, fiindcă 50 ori 37 fac 1850. **De aici încolo o față e un singur punct într-un spațiu de 1850 de dimensiuni.** Tot restul prezentării e despre ce facem cu acel punct."

Math callout: 50 × 37 = 1850, $x \in \mathbb{R}^{1850}$.
Tranziție: "Cum a apărut ideea asta?"

---

## s03 - Context istoric: Turk & Pentland 1991 (30s)

> "1991, MIT Media Lab. Turk și Pentland publică *Eigenfaces for Recognition*: primul sistem de recunoaștere facială care funcționează aproape în timp real. Ideea lor centrală a fost că nu trebuie să comparăm pixel cu pixel - putem proiecta fețele pe câteva direcții de variație și să comparăm doar coordonatele acolo."
>
> "Noi păstrăm aceeași idee - eigenfaces - dar înlocuim clasificatorul lor cu un **SVM cu kernel RBF**, mai modern și mai robust la diferențele dintre clase."

Tranziție (Partea II): "Cum găsim aceste direcții?"

---

## s04 - Partea II: Reducerea dimensionalității (15s)

> "Partea a doua: PCA. Ideea cheie e că fețele reale, deși trăiesc nominal într-un spațiu de 1850 de dimensiuni, în realitate formează o suprafață mult mai mică acolo. PCA găsește această suprafață."

Tranziție: "Mai întâi datele."

---

## s05 - Dataset LFW (35s)

> "Folosim Labeled Faces in the Wild, filtrat la persoane cu cel puțin 70 de imagini. Rezultă 6 persoane, 1217 imagini, în general lideri politici din anii 2000. Iluminarea și unghiurile variabile sunt importante - nu e un dataset de studio, ci fotografii reale din presa."
>
> "În dreapta vedeți 20 de fețe random din set - ca să aveți o senzație despre variabilitate."

Tranziție: "Primul pas algebric: centrăm datele."

---

## s06 - Centrarea datelor + matricea de covarianță (50s)

> "Construim matricea X cu fețele pe coloane: 1850 pe 1217. Scădem media μ - o singură imagine, *fața medie* - din fiecare coloană. Obținem X tilda."
>
> "Acum matricea de covarianță. **Definiția:** C egal cu un pe n înmulțit cu X tilda ori X tilda transpus. C are dimensiunea 1850 pe 1850."
>
> "Trei proprietăți critice ale lui C, pe care le folosim imediat: este **simetrică**, este **pozitiv semi-definită**, deci este **ortogonal diagonalizabilă**. Adică putem găsi o bază ortonormată în care C devine diagonală."

Math callout: $C = \frac{1}{n} \tilde{X} \tilde{X}^\top$, simetrică + PSD ⇒ ortogonal diagonalizabilă.
Tranziție: "Și aici intră diagonalizarea."

---

## s07 - Diagonalizarea: $C v = \lambda v$ (50s)

> "Spectral theorem: pentru o matrice simetrică, există o bază ortonormată de **vectori proprii** v1, v2... în care C devine diagonală. Aici vedeți intuiția: când C apucă un vector propriu v, doar îl **întinde** cu factorul λ. Direcția nu se schimbă, doar lungimea."
>
> "Pe ecran: v1 e direcția cu λ = 3 - direcția cea mai întinsă. v2 e perpendiculară, cu λ = 2 - mai puțin întinsă."
>
> "Scrierea matriceală: **C = Q Λ Q transpus**, unde Q are vectorii proprii pe coloane și Λ are valorile proprii pe diagonală."

Math callout: $C v_i = \lambda_i v_i$, $C = Q \Lambda Q^\top$.
Tranziție: "De ce alegem tocmai vectorii proprii ca direcții?"

---

## s08 - PCA via Lagrange (60s)

> "Pe scurt, aceasta e justificarea matematică a PCA-ului. **Problema:** găsește direcția unitară w care maximizează varianța proiecției datelor. Formal, maximizăm $w^\top C w$ cu constrângerea $\|w\| = 1$."
>
> "**Tehnica:** multiplicatori Lagrange. Scriem L de w cu λ egal cu $w^\top C w$ minus λ paranteze $w^\top w - 1$. Punem gradientul zero, obținem **C w = λ w**. Adică - direcția optimă **este chiar un vector propriu al matricei de covarianță**, iar varianța proiecției pe acea direcție este chiar valoarea proprie."
>
> "Deci ordonăm valorile proprii descrescător; primul vector propriu e direcția de cea mai mare varianță, al doilea e a doua, și așa mai departe. Asta e PCA."

Math: $\max w^\top C w$ s.t. $\|w\|=1$ → $C w = \lambda w$.
Tranziție: "Cum arată acești vectori proprii când îi punem înapoi la formatul de imagine?"

---

## s09 - Eigenfaces + reconstrucție (50s)

> "Iei un vector propriu al lui C, care e un vector din $\mathbb{R}^{1850}$, îl rearanjezi 50 pe 37, și obții o imagine. Aceste imagini se numesc **eigenfaces**. Vedeți primii vectori în partea de jos: par fețe fantomatice cu trăsături mixte."
>
> *[animație k crește 1 → 150]*
>
> "În stânga avem reconstrucția cu primele k eigenfaces, în dreapta originalul. La k = 1 e doar fața medie. La k = 50 deja recunoaștem persoana. **La k = 150 reconstrucția prinde aproximativ 95% din varianță**, suficient pentru clasificare."
>
> "În loc de 1850 de dimensiuni, folosim 150. Asta e reducerea."

Math: 150 / 1850 = 8% din dimensiuni, ~95% varianță.
Tranziție: "Acum, în spațiul redus, cum decidem cine e cine?"

---

## s10 - Partea III: Clasificarea cu SVM (15s)

> "Partea a treia: SVM, *Support Vector Machine*. Vrem să găsim hiperplanul care separă cel mai bine identitățile în spațiul nostru de 150 de dimensiuni."

---

## s11 - SVM: maximizarea marginii (55s)

> "Aici lucrăm în 2D pentru intuiție. Două clase de puncte: plus unu și minus unu. Vrem să găsim o linie care le separă - dar nu orice linie, ci aceea care lasă **cea mai mare bandă de siguranță** între clase."
>
> *[animație: hiperplan + banda crește simetric]*
>
> "Lățimea acelei bande - **marginea** - este 2 împărțit la norma lui w. Maximizarea marginii e echivalentă cu **minimizarea $\frac{1}{2}\|w\|^2$** sub constrângerile ca toate punctele de plus unu să fie de partea bună și toate cele de minus unu la fel."
>
> "Punctele care 'opresc' banda - cele care ating exact marginea - se numesc **vectori suport**. Doar ele determină hiperplanul; restul ar putea dispărea fără să schimbe nimic."

Math: $\min \frac{1}{2}\|w\|^2$ s.t. $y_i(w^\top x_i + b) \geq 1$.
Tranziție: "Dar dacă datele nu sunt separabile liniar?"

---

## s12 - Kernel trick (60s) [3D paraboloid]

> "Iată problema clasică: o clasă în interior, alta pe inel exterior. **Nicio dreaptă** nu le separă în plan."
>
> *[click → camera roteste, paraboloid apare]*
>
> "Soluția: **ridicăm** punctele într-un spațiu de dimensiune mai mare. Aplicăm $\varphi(x) = (x_1, x_2, \|x\|^2)$ - adăugăm o a treia coordonată, distanța la pătrat. Punctele din interiorul cercului ajung jos, cele de pe inel ajung sus."
>
> *[click → puncte se ridică pe paraboloid]*
>
> "În spațiul de trăsături, un **plan orizontal** separă perfect cele două clase. Și **inversa există**: $\varphi^{-1}$ ne aduce înapoi în plan."
>
> *[click → punctele coboară și se ridică din nou]*
>
> "Trucul - *kernel trick* - este că noi **nu calculăm $\varphi$ niciodată explicit**. Folosim direct produsul scalar $K(x, x') = \langle \varphi(x), \varphi(x') \rangle = \exp(-\gamma \|x - x'\|^2)$. Acesta e **RBF kernel-ul** pe care îl folosim noi - corespunde implicit unui spațiu de trăsături **infinit dimensional**."

Math: $\varphi$, $\varphi^{-1}$, $K(x,x') = e^{-\gamma\|x-x'\|^2}$.
Tranziție: "Cum se leagă toate piesele?"

---

## s13 - Pipeline complet (35s)

> "Cinci pași, de la imagine la identitate:"
>
> *[arată carduri]*
>
> 1. **Imagine brută** - 50 pe 37 pixeli.
> 2. **Grayscale plus CLAHE** - normalizare contrast.
> 3. **PCA cu 150 de componente** - proiectăm pe eigenfaces. $x \to z$ în spațiul redus.
> 4. **SVM cu kernel RBF** - șase clasificatori one-vs-rest, fiindcă avem șase persoane.
> 5. **Identitate** - clasa cu scor maxim.
>
> "Două transformări critice: $x \to z$ prin PCA, $z \to \hat{y}$ prin kernel RBF."

Tranziție: "Acum, performanța."

---

## s14 - Rezultate: 87.3% (25s)

> "**87.3% acuratețe** pe setul de test - 244 de imagini pe care modelul nu le-a văzut niciodată în training."
>
> *[click]*
>
> "Pe deasupra acurateței globale: **F1 = 0.869** mediu ponderat, deci performanța este echilibrată, nu doar efect al clasei majoritare. **Precizie = 0.879**, adică atunci când modelul spune *este X*, are dreptate în 88% din cazuri."

Tranziție: "Dar unde greșește?"

---

## s15 - Matricea de confuzie (40s)

> "Matricea de confuzie ne arată exact tipologia erorilor. **George W. Bush, 103 din 106 corecte**: 97% recall - clasa cea mai bine prinsă, și totodată cea mai mare ca dimensiune. La extrema cealaltă, **Sharon: doar 62% recall din 16 exemple**."
>
> "Important: **erorile alunecă spre clasa majoritară**. Asta e diagnostic clar - nu metoda eșuează, ci avem dezechilibru de date. *Class weight balanced* compensează parțial, dar nu poate înlocui exemple lipsă."

Tranziție: "În detaliu, pe fiecare persoană:"

---

## s16 - Performanță per clasă (30s)

> "Tabelul confirmă același pattern. Precizia este uniformă peste clase - între 81% și 100%. Recall-ul urmărește numărul de exemple - 97% la Bush cu 106 imagini, 62% la Sharon cu 16. **Modelul nu e părtinitor, datasetul este**."
>
> "Media ponderată: 87.9% precizie, 87.3% recall, F1 = 0.869."

Tranziție (Concluzie): "Și aici închidem."

---

## s17 - Concluzie + aplicații (50s)

> "Tot ce am făcut astăzi - diagonalizare, Lagrange, valori proprii, kernel - **nu sunt doar exerciții pentru examenul de algebră liniară.** Învățăm aceste lucruri cu un motiv."
>
> *[click]*
>
> "Le aplicăm teoretic pe $x$, $y$, pe matrici simbolice - dar aplicațiile lor practice sunt în foarte multe domenii. **Cinci exemple, pe scurt:**"
>
> *[click x5]*
>
> 1. **Procesarea imaginilor** - JPEG-ul însuși folosește o descompunere în valori singulare implicit, prin DCT.
> 2. **Recomandări** - Netflix și Spotify folosesc SVD pe matrice utilizator-conținut.
> 3. **Motoare de căutare** - PageRank-ul Google e *vectorul propriu* al lanțului Markov de pe graful linkurilor.
> 4. **Mecanică cuantică** - ecuația Schrödinger, $H\psi = E\psi$, e literalmente o problemă de valori proprii.
> 5. **Vibrații și sisteme dinamice** - modurile proprii ale unei structuri sunt vectorii proprii ai matricei de rigiditate.
>
> *[click final]*
>
> "Everything is maths, basically. Mulțumim pentru atenție."

Cheie final: pauză înainte de "Mulțumim" - lăsați să respire 2-3 secunde.

---

## Buget cumulat (aprox.)

| Slide  | Sec | Cumulat |
|--------|-----|---------|
| s01    | 25  | 0:25    |
| s01b   | 15  | 0:40    |
| s02    | 60  | 1:40    |
| s03    | 30  | 2:10    |
| s04    | 15  | 2:25    |
| s05    | 35  | 3:00    |
| s06    | 50  | 3:50    |
| s07    | 50  | 4:40    |
| s08    | 60  | 5:40    |
| s09    | 50  | 6:30    |
| s10    | 15  | 6:45    |
| s11    | 55  | 7:40    |
| s12    | 60  | 8:40    |
| s13    | 35  | 9:15    |
| s14    | 25  | 9:40    |
| s15    | 40  | 10:20   |
| s16    | 30  | 10:50   |
| s17    | 50  | 11:40   |

**Total: ~11:40 + buffer tranziții ~20s = 12:00 min.**

## Sfaturi finale

- Animațiile s09 (eigenfaces k → 150), s11 (banda creste), s12 (paraboloid + lift) sunt **golden moments** - lăsați-le să curgă fără să vorbiți peste, sau spuneți **prepoziții scurte**.
- La transițiile divider (s01b, s04, s10), spuneți doar partea de pe slide; *click* trece la urmatorul.
- Tehnica scenei: **deschideți cu o întrebare, închideți cu un răspuns** la fiecare slide (lăsați aplauzele pe slide-ul 17).
- Daca timpul vă presează: tăiați s05 la 25s, s16 la 20s. Niciodată nu tăiați s12.
- Daca aveți Q&A: pregătiți răspunsuri pentru *De ce 150 componente?* (95% varianță), *De ce SVM peste KNN?* (margine + soft margin pe date zgomotoase), *Ce face whitening?* (rescalează componentele PCA - critic pentru RBF).
