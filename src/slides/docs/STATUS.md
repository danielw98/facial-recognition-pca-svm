# Slides - status fix-uri

Fix-uri aplicate per slide: pyright (cast Bunch + tuple-uri), SceneSlide, sys.path, data_home=DATA_HOME.

| Slide | Pyright | SceneSlide | sys.path | data_home | Deploy | Font swap |
|-------|---------|------------|----------|-----------|--------|-----------|
| s01   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] shrink autori AUTHORS-6, SMALL-8 |
| s02   | [x]     | [x]        | [x]      | [x]       | [x]    | [x] OK |
| s03   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] attribution SMALL-6, comment BODY-10 |
| s04   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s05   | [x]     | [x]        | [x]      | [x]       | [x]    | [x] captions SMALL-6 |
| s06   | [x]     | [x]        | [x]      | N/A       | [-]    | [x] cap2 SMALL-6 |
| s07   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s07b  | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s08   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] caption SUBTITLE-12 |
| s09   | [x]     | [x]        | [x]      | [x]       | [-]    | [x] OK |
| s10   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s11   | [x]     | [x]        | [x]      | N/A       | [-]    | [x] OK |
| s12   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s13   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s14   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s15   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] bullets BODY-8 |
| s16   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s17   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] authors SMALL-8 |
| s18   | [x]     | [x]        | [x]      | N/A       | [x]    | [x] OK |
| s19   | [x]     | [x]        | [x]      | N/A       | [ ]    | [x] new slide |

---

## Note per slide
### s06 - Fata medie | `S06FataMedie`
![alt text](image-2.png) ---> x_i randat latex, 50x37, sa fie frumos.
![alt text](image-3.png) ---> overelap
![alt text](image-4.png) ---> overlap si parca scrisul sare in sus, nu e pe aceeasi linie gen orizontala
![alt text](image-5.png) ---> nu am pus 1/n in fata la x * xT, nu am completat xT. am putea lasa si definitiile matematice simetrica, pozitiv semidefinita, si ortodiagonalizabila,mai ales ca asta facem slide-ul urmator

### s09 - Eigenfaces | `S09Eigenfaces`
~~overlap~~ FIX: msg final la y=-3.05 se intersecta cu axa scree (y=-3.20) si cu bar-urile primelor componente (top ~y=-2.78). Solutie: FadeOut(scree_ax + bars_grp + scree_label + var_pct_grp + cum_line) simultan cu FadeIn(msg).
~~itereaza prea lent~~ FIX: `_step_runtime` cut ~40%: 0.65→0.40 (k≤8), 0.40→0.22 (k≤32), 0.18→0.10 (k≤120), 0.10→0.06 (k>120). Wait-uri milestones reduse 0.30→0.15 si la mai putine k-uri (1, 8, 32, 100). Total: ~33s -> ~20s.
TODO: erori VSCode manim extension - need user to share error message.

slide-ul cu svm are probleme vezi 
### s12 - Kernel | `S12Kernel` - REWRITE done
v3: trecere completa la BasicThreeDSlide cu paraboloid `z = x^2 + y^2`.
Camera roteste top-down -> oblique 65deg -> back top-down.
Forward phi + inverse phi^-1 loopuit x2 cu sageti screen-fixed `\varphi` /
`\varphi^{-1}`. Plan separator orizontal apare la `z = R^2 = 0.7225`.
Kernel formula RBF + nota apar fixed-in-frame la final.

### s15 - Confuzie | `S15Confuzie`
de adaugat conform todo din s15.md + last frame

### s17 - Concluzie | `S17Concluzie` - aligned done
Apps grid refactor: 4-col strict (icon | name | math | note) cu col_widths
calculate per max, col_gap=0.40, row_gap=0.30. Math adaugat pentru toate
randurile (SVD trunchiat pe row 1, K v = λ M v pe row 5) - aliniere stricta
pe coloane garantata. `_app_cells()` returneaza lista de 4 mobjects;
pozitionarea grid manuala in construct_content.
