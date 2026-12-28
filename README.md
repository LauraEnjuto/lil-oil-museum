<p align="center">
  <a href="https://lauraenjuto.github.io/lil-oil-museum/"><img src="docs/img/banner.svg" alt="Lil Oil Museum" width="720" /></a>
</p>

<p align="center">
  <a href="https://lauraenjuto.github.io/lil-oil-museum/"><img src="https://img.shields.io/badge/Entrar_en_el_museo-%E2%86%92-c98a3a?style=for-the-badge&labelColor=b07b4a" alt="Entrar en el museo" /></a>
</p>

<p align="center">
  <b>Español</b> · <a href="README.en.md">English</a>
</p>

Un pequeño museo 3D con los óleos que he pintado a mano a lo largo de los años. Paseas por la sala, haces clic en un cuadro y **entras en él**: la pintura se separa en capas y sigue más allá del lienzo.

Se visita desde el navegador, en el ordenador o en el móvil: **[lauraenjuto.github.io/lil-oil-museum](https://lauraenjuto.github.io/lil-oil-museum/)**

<p align="center">
  <a href="https://lauraenjuto.github.io/lil-oil-museum/"><img src="docs/img/hero.webp" alt="Paseo por la sala, entrada en el Petirrojo ocre y vuelta a la pared" width="900" /></a>
</p>

## 🎨 Los cuadros

Son diez, y cada uno tiene su propio mundo por dentro. Lo que rodea al lienzo sale de la propia pintura, de sus pinceladas y sus colores.

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/ballerinas.webp" alt="Entrando en Bailarinas" width="100%" />
      <br /><b>Bailarinas</b> · 2016<br /><sub>Obra original de: Konstantin Razumov, <a href="https://www.invaluable.com/auction-lot/russian-art-razumov-konstantin-born-1974-is-mum-o-2007-c-enlhcdyo4s">«Is Mum out there?»</a></sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/robin-blue.webp" alt="Entrando en Petirrojo azul" width="100%" />
      <br /><b>Petirrojo azul</b> · 2026<br /><sub>Obra original de: <a href="https://www.etsy.com/shop/ArtFable">Nataly Derevyanko</a></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/the-kiss.webp" alt="Entrando en El beso" width="100%" />
      <br /><b>El beso</b> · 2014<br /><sub>Obra original de: Gustav Klimt</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/pink-roses.webp" alt="Entrando en Rosas" width="100%" />
      <br /><b>Rosas</b> · 2010<br /><sub>Obra original de: Lola Ades</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>Ver los otros seis cuadros</b></summary>

<br />

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/robin-pink.webp" alt="Entrando en Petirrojo rosa" width="100%" />
      <br /><b>Petirrojo rosa</b> · 2026<br /><sub>Obra original de: <a href="https://www.etsy.com/shop/ArtFable">Nataly Derevyanko</a></sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/robin-ochre.webp" alt="Entrando en Petirrojo ocre" width="100%" />
      <br /><b>Petirrojo ocre</b> · 2026<br /><sub>Obra original de: <a href="https://www.etsy.com/shop/ArtFable">Nataly Derevyanko</a></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/white-roses.webp" alt="Entrando en Rosas blancas" width="100%" />
      <br /><b>Rosas blancas</b> · 2010<br /><sub>Obra original de: Lola Ades</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/siesta.webp" alt="Entrando en Siesta entre flores" width="100%" />
      <br /><b>Siesta entre flores</b> · 2025<br /><sub>Obra original de: Konstantin Razumov</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/fruit.webp" alt="Entrando en Peras y manzanas" width="100%" />
      <br /><b>Peras y manzanas</b> · 2011
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/autumn.webp" alt="Entrando en Otoño en el arroyo" width="100%" />
      <br /><b>Otoño en el arroyo</b> · 2011
    </td>
  </tr>
</table>

</details>

## 🚶 La visita

La pared es un anillo: después del último cuadro vuelve a estar el primero. La sala cambia de color según el cuadro que tengas delante, y hay sonido ambiente si lo enciendes.

<p align="center">
  <img src="docs/img/walk.webp" alt="Paseo por la pared del museo, con las cartelas de cada cuadro" width="900" />
</p>

| Para… | Ratón o pantalla táctil | Teclado |
|---|---|---|
| Pasear por la sala | Arrastra o usa la rueda | <kbd>←</kbd> <kbd>→</kbd> |
| Ir al primero o al último | «Todos los cuadros» | <kbd>Inicio</kbd> <kbd>Fin</kbd> |
| Entrar en un cuadro | Haz clic en él | <kbd>Intro</kbd> |
| Mirar alrededor | Mueve el ratón o desliza el dedo | |
| Acercarte o alejarte por dentro | Rueda | |
| Volver a la sala | «Volver a la sala» | <kbd>Esc</kbd> |

Si tu dispositivo tiene activada la opción de reducir el movimiento, el museo la respeta.

## 🧠 Cómo funciona

Todo empieza con una foto de cada óleo. Unos scripts de Python la enderezan, igualan la luz y separan el cuadro en capas. Después, [three.js](https://threejs.org) coloca cada capa a su profundidad y la cámara atraviesa el marco.

```mermaid
flowchart LR
    photo["Foto del óleo"] --> flat["Lienzo recto y con luz neutra"]
    flat --> layers["Capas recortadas"]
    flat --> strokes["Alrededores hechos con la propia pintura"]
    layers --> world["Mundo en 3D"]
    strokes --> world
    world --> museum["El museo"]
```

| Carpeta | Contenido |
|---|---|
| `src/Experience/` | El museo: cámara, paseo, cartelas, sonido y mundos |
| `src/shaders/` | El relieve del óleo, la pared y los pétalos |
| `static/` | Los cuadros y las capas de cada mundo |
| `paintings/` | Las fotos originales y los lienzos ya corregidos |
| `tools/` | Los scripts que preparan los cuadros y sus mundos |

Los datos de cada cuadro están en [paintings.js](src/Experience/paintings.js), y lo que hay dentro, en [worlds.js](src/Experience/worlds.js).
